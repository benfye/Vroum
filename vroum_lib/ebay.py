"""Collecte via l'API officielle eBay Browse (eBay France, Royaume-Uni, Espagne).

Clés gratuites : https://developer.ebay.com (compte développeur, « Production keyset »).
"""
import base64
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from . import preferences
from .db import enregistrer
from .importers import garder, normaliser_annonce

API = "https://api.ebay.com"
PAYS = {m: p for p, m in preferences.MARCHE_EBAY.items()}
DEVISE = {m: ("GBP" if p == "GB" else "EUR") for m, p in PAYS.items()}


class ErreurEbay(Exception):
    pass


def _requete(url, headers, data=None):
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise ErreurEbay(f"HTTP {e.code} sur {url.split('?')[0]} : {e.read().decode()[:300]}")
    except (OSError, ValueError) as e:  # réseau coupé, délai dépassé, réponse qui n'est pas du JSON
        raise ErreurEbay(f"{type(e).__name__} sur {url.split('?')[0]} : {e}")


def jeton(conf):
    e = conf["ebay"]
    if not e.get("client_id") or not e.get("client_secret"):
        raise ErreurEbay("Clés eBay absentes : remplis ebay.client_id et ebay.client_secret dans config.json")
    auth = base64.b64encode(f"{e['client_id']}:{e['client_secret']}".encode()).decode()
    data = urllib.parse.urlencode({"grant_type": "client_credentials",
                                   "scope": "https://api.ebay.com/oauth/api_scope"}).encode()
    rep = _requete(API + "/identity/v1/oauth2/token",
                   {"Authorization": "Basic " + auth, "Content-Type": "application/x-www-form-urlencoded"}, data)
    return rep["access_token"]


def requete_modele(fiche):
    """Mots-clés eBay à partir du nom de la fiche (marque + modèle principal)."""
    if fiche.get("recherche"):
        return fiche["recherche"]
    return re.sub(r"\(.*?\)", "", fiche["nom"]).split("/")[0].strip()


def filtre_prix(marche, conf):
    """Fourchette de prix eBay dans la devise du marché : du seuil « voiture entière » au budget des préférences."""
    taux = conf["taux_change"].get(DEVISE[marche], 1)
    bas = round(conf["prix_min_eur"] / taux)
    haut = round(preferences.de_conf(conf)["budget_max_eur"] / taux)
    return f"price:[{bas}..{haut}],priceCurrency:{DEVISE[marche]}"


def rechercher(tok, marche, q, conf, limite=100):
    # sort=newlyListed : les annonces récentes d'abord ; sans tri, eBay classe par « Best Match » et une
    # nouvelle annonce peut rester hors des `limite` premiers résultats (doc Browse API lue le 10/12/2026).
    params = {"q": q, "limit": str(min(200, limite)), "sort": "newlyListed",
              "filter": f"{filtre_prix(marche, conf)},itemLocationCountry:{PAYS[marche]},buyingOptions:{{FIXED_PRICE|AUCTION|BEST_OFFER|CLASSIFIED_AD}}"}
    cat = conf["ebay"].get("category_ids", {}).get(marche)
    if cat:
        params["category_ids"] = cat
    url = API + "/buy/browse/v1/item_summary/search?" + urllib.parse.urlencode(params)
    rep = _requete(url, {"Authorization": "Bearer " + tok, "X-EBAY-C-MARKETPLACE-ID": marche})
    return rep.get("itemSummaries", [])


def detail(tok, marche, item_id):
    url = API + "/buy/browse/v1/item/" + urllib.parse.quote(item_id, safe="")
    return _requete(url, {"Authorization": "Bearer " + tok, "X-EBAY-C-MARKETPLACE-ID": marche})


def _aspects(det):
    out = {}
    for asp in det.get("localizedAspects", []) or []:
        out[asp.get("name", "").lower()] = asp.get("value")
    return out


def collecter(con, fiches, conf, modeles=None, log=print):
    tok = jeton(conf)
    prefs = preferences.de_conf(conf)
    stats = {"vues": 0, "gardees": 0, "nouvelles": 0, "baisses": 0, "erreurs": 0, "hors_preferences": 0}
    details_restants = conf["ebay"]["details_max_par_lancement"]
    connues = {r[0] for r in con.execute("SELECT url FROM annonces WHERE source='ebay'")}
    deja_vues = set()  # une même annonce ressort sur plusieurs marchés eBay (même numéro, adresse différente)
    stats["doublons"] = 0
    stats["satures"] = []  # (modèle, pays) dont la recherche a rempli la limite : la liste vue n'est pas complète
    for fiche in fiches:
        if fiche["id"] == "autre":
            continue
        if modeles and fiche["id"] not in modeles:
            continue
        if prefs["modeles"] and fiche["id"] not in prefs["modeles"]:
            continue
        q = requete_modele(fiche)
        for marche in preferences.marches_ebay(prefs):
            try:
                items = rechercher(tok, marche, q, conf, conf["ebay"]["max_par_recherche"])
            except ErreurEbay as e:
                log(f"  ! {marche} « {q} » : {e}")
                stats["erreurs"] += 1
                continue
            if len(items) >= min(200, conf["ebay"]["max_par_recherche"]):
                stats["satures"].append((fiche["id"], PAYS[marche]))
            for it in items:
                stats["vues"] += 1
                numero = it.get("legacyItemId") or it.get("itemId")
                if numero and numero in deja_vues:
                    stats["doublons"] += 1
                    continue
                deja_vues.add(numero)
                url = it.get("itemWebUrl", "").split("?")[0]
                brut = {"url": url, "source": "ebay", "source_id": it.get("itemId"), "pays": PAYS[marche],
                        "titre": it.get("title"), "prix": (it.get("price") or {}).get("value"),
                        "devise": (it.get("price") or {}).get("currency"),
                        "image_url": (it.get("image") or {}).get("imageUrl"),
                        "localisation": ", ".join(filter(None, [(it.get("itemLocation") or {}).get("city"), (it.get("itemLocation") or {}).get("country")])),
                        "vendeur": (it.get("seller") or {}).get("username"),
                        "vendeur_type": (it.get("seller") or {}).get("sellerAccountType"),
                        "vendeur_note": float((it.get("seller") or {}).get("feedbackPercentage") or 0) or None,
                        "photos": 1 + len(it.get("additionalImages") or [])}
                a = normaliser_annonce(brut, fiches, conf)
                ok, _ = garder(a, conf)
                if not ok or a["modele_id"] != fiche["id"]:
                    continue
                if preferences.ecarts(a, prefs):
                    stats["hors_preferences"] += 1
                    continue
                if url not in connues and details_restants > 0:
                    try:
                        det = detail(tok, marche, it["itemId"])
                        details_restants -= 1
                        asp = _aspects(det)
                        desc = re.sub(r"<[^>]+>", " ", det.get("description") or det.get("shortDescription") or "")
                        brut["description"] = " ".join(f"{k}: {v}" for k, v in asp.items()) + "\n" + desc[:6000]
                        brut["photos"] = 1 + len(det.get("additionalImages") or [])
                        time.sleep(0.2)
                        a = normaliser_annonce(brut, fiches, conf)
                    except ErreurEbay as e:
                        log(f"  ! détail {it.get('itemId')} : {e}")
                    if preferences.ecarts(a, prefs):  # kilométrage ou année lus dans le détail
                        stats["hors_preferences"] += 1
                        continue
                _, etat = enregistrer(con, a)
                stats["gardees"] += 1
                stats["nouvelles"] += etat == "nouvelle"
                stats["baisses"] += etat == "baisse"
            log(f"  {marche:8} {q:35} {len(items):4} résultats")
    return stats
