#!/usr/bin/env python3
"""Génère le site « Meilleures offres » : site/data.json et site/index.html.

    python3 site/build.py              taux GBP du jour (BCE), comme `vroum.py`
    python3 site/build.py --hors-ligne taux de la configuration, sans réseau

Aucun chiffre n'est défini ici : tout vient de vroum_lib (configuration, fiches data/modeles.json,
calcul du coût rendu). Voir vroum_lib/offres.py pour les règles propres au site.
"""
import argparse
import base64
import glob
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))

from vroum_lib import accueil, offres, preferences  # noqa: E402
from vroum_lib.config import charger_config, charger_fiches, maj_taux_bce  # noqa: E402


def charger_annonces(dossier=ICI):
    """Annonces du relevé courant, plus celles du relevé précédent (V2) absentes du relevé courant.

    Une ligne illisible ne bloque pas la génération : elle devient une annonce marquée `_invalide`,
    que `offres.evaluer` écarte avec sa raison.
    """
    annonces = []
    with open(os.path.join(dossier, "listings.jsonl"), encoding="utf-8") as f:
        for numero, ligne in enumerate(f, start=1):
            if not ligne.strip():
                continue
            try:
                a = json.loads(ligne)
            except ValueError as err:
                a = {"titre": f"listings.jsonl ligne {numero}", "_invalide": f"JSON illisible ({err})"}
            if not isinstance(a, dict):
                a = {"titre": f"listings.jsonl ligne {numero}", "_invalide": "attendu un objet JSON par ligne"}
            annonces.append(a)
    identifiant = lambda url: str(url or "").rstrip("/").split("/")[-1]
    # Relevé automatique du jour (audit, point 4) : site/releves/*.jsonl, écrit par
    # « vroum.py quotidien --site » dans le workflow « Publier le site », jamais versionné.
    vus_url = {a.get("url") for a in annonces}
    for chemin in sorted(glob.glob(os.path.join(dossier, "releves", "*.jsonl"))):
        with open(chemin, encoding="utf-8") as f:
            for numero, ligne in enumerate(f, start=1):
                if not ligne.strip():
                    continue
                try:
                    a = json.loads(ligne)
                except ValueError as err:
                    a = {"titre": f"{os.path.basename(chemin)} ligne {numero}", "_invalide": f"JSON illisible ({err})"}
                if isinstance(a, dict) and a.get("url") in vus_url:
                    continue  # déjà dans listings.jsonl
                annonces.append(a if isinstance(a, dict) else {"titre": f"{os.path.basename(chemin)} ligne {numero}", "_invalide": "attendu un objet JSON par ligne"})
                vus_url.add(a.get("url") if isinstance(a, dict) else None)
    vus = {identifiant(a.get("url")) for a in annonces}
    chemin_v2 = os.path.join(dossier, "data_v2.json")
    if not os.path.exists(chemin_v2):
        return annonces
    try:
        with open(chemin_v2, encoding="utf-8") as f:
            v2 = json.load(f)
    except ValueError as err:
        return annonces + [{"titre": "data_v2.json", "_invalide": f"JSON illisible ({err})"}]
    if not isinstance(v2, list):
        return annonces + [{"titre": "data_v2.json", "_invalide": "attendu une liste d'annonces"}]
    for d in v2:
        if not isinstance(d, dict):
            continue
        cid = identifiant(d.get("url"))
        if not cid or cid in vus or d.get("annee") is None:
            continue
        spec = ("RHD" if d.get("volant") == "droite" else "LHD") + (f" · {d['km']} km" if d.get("km") else "")
        annonces.append(dict(id=cid, url=d["url"], titre=d.get("titre"), spec=spec, prix=d.get("prix"), devise=d.get("devise"),
                             lieu=d.get("lieu", ""), pays=d.get("pays"), annee=d["annee"]))
        vus.add(cid)
    return annonces


def date_releve(annonces):
    """Date du relevé le plus récent (champ `releve` des annonces), en clair ; None si aucune date valide."""
    dates = []
    for a in annonces:
        try:
            offres.date_fr(a["releve"])
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
        dates.append(a["releve"])
    return offres.date_fr(max(dates)) if dates else None


def photo(ident, dossier=ICI):
    if not re.fullmatch(r"[\w-]+", ident):  # l'identifiant vient des données : pas de chemin dedans
        return None
    p = os.path.join(dossier, "photos", ident + ".jpg")
    if not os.path.exists(p):
        return None
    with open(p, "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def lire_menu():
    """Script du menu repliable, commun aux pages (site/menu.js)."""
    with open(os.path.join(ICI, "menu.js"), encoding="utf-8") as f:
        return f.read()


def construire(annonces, fiches, conf):
    budget = preferences.de_conf(conf)["budget_max_eur"]  # plafond du site : budget des préférences de fye
    """Renvoie (offres triées par bénéfice, annonces écartées avec leur raison).

    Aucune annonce ne peut faire échouer la génération : une erreur imprévue écarte l'annonce
    et sa raison nomme l'erreur, pour qu'on la corrige.
    """
    out, ecartees, vus = [], [], set()
    for a in annonces:
        titre = str(a.get("titre") or "?") if isinstance(a, dict) else "?"
        try:
            o = offres.evaluer(a, fiches, conf)
        except offres.AnnonceEcartee as err:
            ecartees.append((titre, str(err)))
            continue
        except Exception as err:  # dernier filet : le site se génère quand même
            ecartees.append((titre, f"erreur imprévue ({type(err).__name__} : {err})"))
            continue
        if o["id"] in vus:
            ecartees.append((titre, f"doublon de l'annonce {o['id']}"))
            continue
        vus.add(o["id"])
        if o["prix_eur"] <= budget:
            o["photo"] = photo(o["id"])
            out.append(o)
    out.sort(key=lambda o: -o["marge"])
    marquer_vedette(out, conf["profil_cible"])
    return out, ecartees


def marquer_vedette(out, profil):
    """Une seule « meilleure offre » sur tout le site : celle de vroum_lib.accueil.meilleure_offre (profil_cible),
    la même que l'accueil de Gestion. Champ vedette sur l'offre retenue ; vedette_passe dit si elle passe le profil."""
    for o in out:
        o.pop("vedette", None)
        o.pop("vedette_passe", None)
    m = accueil.meilleure_offre(out, profil)
    if m:
        m["offre"]["vedette"] = True
        m["offre"]["vedette_passe"] = m["passe"]
    return m


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="chemin de config.json")
    p.add_argument("--hors-ligne", action="store_true", help="ne pas demander le taux GBP du jour à la BCE")
    args = p.parse_args(argv)
    conf = charger_config(args.config)
    if not args.hors_ligne:
        conf = maj_taux_bce(conf)
    annonces = charger_annonces()
    out, ecartees = construire(annonces, charger_fiches(conf), conf)
    with open(os.path.join(ICI, "data.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    for o in out:
        print(f"{o['marge']:>7} {o['prix_eur']:>6} {o['revente']:>6} {o['modele']:15} {o['titre'][:38]:38} {o['pays']} {'P' if o['photo'] else '-'}")
    plafond = f"{preferences.de_conf(conf)['budget_max_eur']:,}".replace(",", " ")
    taux = f"{conf['taux_change']['GBP']:g}".replace(".", ",")
    print(f"{len(out)} annonces sous {plafond} € · 1 £ = {taux} €")
    trop_cheres = len(annonces) - len(out) - len(ecartees)
    if trop_cheres:
        print(f"{trop_cheres} annonces au-dessus de {plafond} € non montrées")
    for titre, raison in ecartees:
        print(f"ÉCARTÉE : {titre} : {raison}", file=sys.stderr)
    with open(os.path.join(ICI, "page.html"), encoding="utf-8") as f:
        page = f.read()
    page = (page.replace("__DATA__", json.dumps(out, ensure_ascii=False).replace("<", "\\u003c"))
            .replace("__MAJ__", date_releve(annonces) or "date non renseignée")
            .replace("__PLAFOND__", plafond).replace("__TAUX__", taux)
            .replace("__MENU__", lire_menu()))
    with open(os.path.join(ICI, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    return out, ecartees


if __name__ == "__main__":
    main()
