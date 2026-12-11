"""Collecte via l'API de recherche publique de Classic Driver (issue #124).

Source autorisée : API « public, read-only, anonymous (no auth) » décrite par le site lui-même pour les agents et
les développeurs (https://www.classicdriver.com/llms.txt, lu le 11/12/2026). Conditions de cette page, respectées ici :
- « real-time retrieval » qui ramène l'utilisateur vers l'annonce : chaque annonce garde son adresse Classic Driver ;
  pas d'extraction en masse : une recherche par pays retenu, bornée par les préférences (années, budget), quelques
  pages au plus ;
- moins d'une requête par seconde (pause de `pause_s` entre deux appels) ;
- les photos ne sont pas reprises (pas d'image_url) : on ne republie rien tel quel ;
- aucun contact vendeur par l'API.

Le modèle est reconnu dans le titre par nos fiches (data/modeles.json) : pas besoin des identifiants de marque du site.
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

from . import preferences
from .db import enregistrer
from .extract import MILES_KM
from .importers import garder, normaliser_annonce

API = "https://www.classicdriver.com/en/api"
SITE = "https://www.classicdriver.com/en/"
NIT = 50  # taille de page maximale de l'API


class ErreurClassicDriver(Exception):
    pass


class BlocageCloudflare(ErreurClassicDriver):
    """Défi anti-robot de Cloudflare (en-tête cf-mitigated) : l'adresse du serveur est refusée, pas la requête.
    Insister sur les autres pays ne sert à rien et peut valoir un blocage plus long (llms.txt, « Rate-limit »)."""


def _requete(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "vroum (usage personnel)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        if (e.headers or {}).get("cf-mitigated"):
            raise BlocageCloudflare(f"HTTP {e.code}, défi anti-robot Cloudflare sur {url.split('?')[0]}")
        raise ErreurClassicDriver(f"HTTP {e.code} sur {url.split('?')[0]}")
    except (OSError, ValueError) as e:
        raise ErreurClassicDriver(f"{type(e).__name__} sur {url.split('?')[0]} : {e}")


def parametres(pays, prefs, conf, offset=0):
    """Recherche d'un pays : années et budget des préférences, plus récentes d'abord."""
    p = {"location": pays, "year_min": prefs["annee_min"], "year_max": prefs["annee_max"],
         "price_min": conf["prix_min_eur"], "price_max": prefs["budget_max_eur"],
         "sort": "ds_created", "sort_order": "desc", "nit": NIT, "offset": offset}
    if prefs["km_max"] is not None:
        p["mileage_max"] = prefs["km_max"]
    return p


def vers_brut(it):
    """Résultat de /search/cars -> annonce brute pour normaliser_annonce ; None si pas de prix fixe exploitable.

    Une estimation d'enchère (« range ») ou un prix sur demande (« P.O.R. ») n'est pas un prix d'achat : écarté."""
    prix = next((x for x in it.get("price") or [] if x.get("type") == "fixed" and x.get("amount")), None)
    if not prix or not it.get("alias") or it.get("sold"):
        return None
    km = it.get("mileage") or {}
    q = km.get("quantity")
    brut = {"url": SITE + it["alias"].lstrip("/"), "source": "classicdriver", "source_id": str(it.get("nid")),
            "pays": it.get("country"), "titre": it.get("title"), "prix": prix["amount"], "devise": prix.get("currency"),
            "annee": it.get("manufactured_year"),
            "vendeur_type": {"Dealer": "pro", "Private": "particulier", "Auction House": "enchères"}.get(it.get("seller_type"))}
    if q:
        brut["km"] = round(q * MILES_KM) if km.get("unit") == "mile" else q
        brut["km_unite"] = "miles" if km.get("unit") == "mile" else "km"
    return brut


def _rechercher(conf, stats, log):
    """Annonces brutes à prix fixe des pays retenus, page par page, en respectant la pause et l'arrêt au défi Cloudflare."""
    cd = conf.get("classicdriver") or {}
    prefs = preferences.de_conf(conf)
    pause = cd.get("pause_s", 1.1)
    premier = True
    for pays in prefs["pays"]:
        if stats["blocage"]:
            break
        for page in range(cd.get("pages_max", 4)):
            if not premier:
                time.sleep(pause)
            premier = False
            url = API + "/search/cars?" + urllib.parse.urlencode(parametres(pays, prefs, conf, page * NIT))
            try:
                rep = _requete(url)
            except ErreurClassicDriver as e:
                log(f"  ! Classic Driver {pays} : {e}")
                stats["erreurs"] += 1
                if isinstance(e, BlocageCloudflare):
                    stats["blocage"] = str(e)
                break
            items = rep.get("items") or []
            for it in items:
                stats["vues"] += 1
                brut = vers_brut(it)
                if not brut:
                    stats["sans_prix"] += 1
                elif brut["devise"] not in conf["taux_change"]:
                    stats["devise_inconnue"] += 1
                else:
                    yield brut
            log(f"  Classic Driver {pays} page {page + 1} : {len(items)} résultats")
            if len(items) < NIT or (page + 1) * NIT >= (rep.get("count") or 0):
                break


def _stats():
    return {"vues": 0, "gardees": 0, "nouvelles": 0, "baisses": 0, "erreurs": 0, "sans_prix": 0,
            "devise_inconnue": 0, "hors_modeles": 0, "hors_preferences": 0, "blocage": None}


def _retenue(brut, fiches, conf, prefs, stats):
    a = normaliser_annonce(brut, fiches, conf)
    if not garder(a, conf)[0]:
        stats["hors_modeles"] += 1
        return None
    if preferences.ecarts(a, prefs):
        stats["hors_preferences"] += 1
        return None
    return a


def collecter(con, fiches, conf, log=print):
    stats, prefs = _stats(), preferences.de_conf(conf)
    for brut in _rechercher(conf, stats, log):
        a = _retenue(brut, fiches, conf, prefs, stats)
        if a is None:
            continue
        _, etat = enregistrer(con, a)
        stats["gardees"] += 1
        stats["nouvelles"] += etat == "nouvelle"
        stats["baisses"] += etat == "baisse"
    con.commit()
    return stats


COLONNES_CSV = ("url", "titre", "prix", "devise", "pays", "annee", "km", "km_unite", "vendeur_type", "source", "source_id")


def exporter_csv(chemin, fiches, conf, log=print):
    """Même recherche que la passe, écrite en relevé CSV (data/releves/) au lieu de la base.

    Sert à lancer la recherche depuis un poste que Cloudflare laisse passer (PC de fye, docs/collecte-pc.md) :
    la passe du matin importe ensuite ce fichier comme tout relevé. Seules les annonces de nos modèles et préférences
    sont écrites."""
    import csv
    stats, prefs = _stats(), preferences.de_conf(conf)
    lignes = []
    for brut in _rechercher(conf, stats, log):
        if _retenue(brut, fiches, conf, prefs, stats) is not None:
            lignes.append(brut)
    stats["gardees"] = len(lignes)
    if lignes:
        os.makedirs(os.path.dirname(os.path.abspath(chemin)), exist_ok=True)
        with open(chemin, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLONNES_CSV, extrasaction="ignore")
            w.writeheader()
            w.writerows(lignes)
    return stats
