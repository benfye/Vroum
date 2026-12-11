#!/usr/bin/env python3
"""Génère le site « Meilleures offres » : site/data.json et site/index.html.

    python3 site/build.py              taux GBP du jour (BCE), comme `vroum.py`
    python3 site/build.py --hors-ligne taux de la configuration, sans réseau

Aucun chiffre n'est défini ici : tout vient de vroum_lib (configuration, fiches data/modeles.json,
calcul du coût rendu). Voir vroum_lib/offres.py pour les règles propres au site.
"""
import argparse
import base64
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))

from vroum_lib import offres  # noqa: E402
from vroum_lib.config import charger_config, charger_fiches, maj_taux_bce  # noqa: E402


def charger_annonces(dossier=ICI):
    """Annonces du relevé courant, plus celles du relevé précédent (V2) absentes du relevé courant."""
    with open(os.path.join(dossier, "listings.jsonl"), encoding="utf-8") as f:
        L = [json.loads(ligne) for ligne in f if ligne.strip()]
    vus = {a["url"].rstrip("/").split("/")[-1] for a in L}
    with open(os.path.join(dossier, "data_v2.json"), encoding="utf-8") as f:
        v2 = json.load(f)
    for d in v2:
        cid = d["url"].rstrip("/").split("/")[-1]
        if cid in vus or d["annee"] is None:
            continue
        spec = ("RHD" if d["volant"] == "droite" else "LHD") + (f" · {d['km']} km" if d.get("km") else "")
        L.append(dict(id=cid, url=d["url"], titre=d["titre"], spec=spec, prix=d["prix"], devise=d["devise"],
                      lieu=d.get("lieu", ""), pays=d["pays"], annee=d["annee"]))
        vus.add(cid)
    return L


def date_releve(annonces):
    """Date du relevé le plus récent (champ `releve` des annonces), en clair ; None si aucune n'est datée."""
    dates = [a["releve"] for a in annonces if a.get("releve")]
    return offres.date_fr(max(dates)) if dates else None


def photo(ident, dossier=ICI):
    p = os.path.join(dossier, "photos", ident + ".jpg")
    if not os.path.exists(p):
        return None
    with open(p, "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def construire(annonces, fiches, conf):
    """Renvoie (offres triées par bénéfice, annonces écartées avec leur raison)."""
    out, ecartees = [], []
    for a in annonces:
        try:
            o = offres.evaluer(a, fiches, conf)
        except offres.AnnonceEcartee as err:
            ecartees.append((a.get("titre", "?"), str(err)))
            continue
        if o["prix_eur"] <= offres.PLAFOND_EUR:
            o["photo"] = photo(a["id"])
            out.append(o)
    out.sort(key=lambda o: -o["marge"])
    return out, ecartees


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
    plafond = f"{offres.PLAFOND_EUR:,}".replace(",", " ")
    taux = f"{conf['taux_change']['GBP']:g}".replace(".", ",")
    print(f"{len(out)} annonces sous {plafond} € · 1 £ = {taux} €")
    for titre, raison in ecartees:
        print(f"ÉCARTÉE : {titre} : {raison}", file=sys.stderr)
    with open(os.path.join(ICI, "page.html"), encoding="utf-8") as f:
        page = f.read()
    page = (page.replace("__DATA__", json.dumps(out, ensure_ascii=False).replace("</", "<\\/"))
            .replace("__MAJ__", date_releve(annonces) or "date non renseignée")
            .replace("__PLAFOND__", plafond).replace("__TAUX__", taux))
    with open(os.path.join(ICI, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    return out, ecartees


if __name__ == "__main__":
    main()
