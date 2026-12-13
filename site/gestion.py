#!/usr/bin/env python3
"""Génère le tableau de bord de gestion : site/gestion.html (suivi des voitures, comptes, associés).

    python3 site/gestion.py              taux GBP du jour (BCE)
    python3 site/gestion.py --hors-ligne taux de la configuration, sans réseau

La page est publique mais ne contient aucune donnée de gestion : le suivi et les comptes sont saisis dans le
navigateur de chacun et y restent (localStorage, export et import par fichier). Seules les annonces déjà
publiées par la page « Meilleures offres » y sont jointes, pour suivre une voiture en un geste avec son estimation.
Calculs de gestion : site/gestion.js (testés par tests/gestion_test.js). Chiffrage des annonces : vroum_lib.
Papiers et démarches par voiture : data/papiers.json (contrôlé par vroum_lib.papiers), trié dans la page.
"""
import argparse
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
sys.path.insert(0, ICI)

import acheteurs  # noqa: E402
import build  # noqa: E402
from vroum_lib import accueil, papiers, preferences  # noqa: E402
from vroum_lib.config import charger_config, charger_fiches, maj_taux_bce  # noqa: E402

CHAMPS = ("id", "titre", "modele", "pays", "url", "prix_eur", "cout", "revente", "travaux", "marge", "annee")


CHAMPS_VEDETTE = CHAMPS + ("km", "net", "risque", "phrase", "photo", "source")


def offres_jointes(annonces, fiches, conf):
    """Annonces chiffrées, réduites aux champs utiles au suivi, triées par bénéfice avant travaux."""
    return [{k: o.get(k) for k in CHAMPS} for o in build.construire(annonces, fiches, conf)[0]]


def donnees_accueil(chiffrees, demandes, conf):
    """Haut du tableau de bord (CLAUDE.md, issue #55) : meilleure offre selon profil_cible, acheteur le plus
    compatible, prix par modèle. Les calculs sont dans vroum_lib.accueil ; ici on ne garde que l'affichable."""
    m = accueil.meilleure_offre(chiffrees, conf["profil_cible"])
    if m:
        m = dict(m, offre={k: m["offre"].get(k) for k in CHAMPS_VEDETTE})
    paires = [(d, c) for d in demandes for c in acheteurs.correspondances(d, chiffrees, conf["taux_change"])]
    a = accueil.meilleur_acheteur(paires)
    if a:
        d, c = a["demande"], a["correspondance"]
        a = {"demande": {k: d.get(k) for k in ("titre", "cherche", "source", "url", "pays", "date", "detail")},
             "budget": acheteurs._budget_txt(d), "nb_demandes": len(demandes),
             "voiture": {k: c.get(k) for k in ("id", "titre", "pays", "cout", "annee", "url", "ecart", "dans_budget",
                                               "tient_avec_travaux", "sur_place", "travaux")}}
    return {"profil": conf["profil_cible"], "meilleure": m, "acheteur": a, "modeles": accueil.prix_par_modele(chiffrees)}


def lire(nom):
    with open(os.path.join(ICI, nom), encoding="utf-8") as f:
        return f.read()


def _json(x):
    return json.dumps(x, ensure_ascii=False).replace("</", "<\\/")


def donnees_papiers(conf=None):
    """Assistant papiers (issue #59) : data/papiers.json contrôlé, plus le statut par défaut (réglage statut_acheteur)."""
    d = papiers.charger()
    defauts = papiers.controler(d)
    if defauts:
        raise ValueError("data/papiers.json : " + " ; ".join(defauts))
    return dict(d, statut_defaut=(conf or {}).get("statut_acheteur") or "particulier")


def rendre(jointes, maj, haut=None, guide=None):
    valeurs = {"OFFRES": _json(jointes), "ACCUEIL": _json(haut or {}), "PAPIERS": _json(guide or donnees_papiers()), "THEME": lire("theme.css"), "LOGIQUE": lire("gestion.js"), "UI": lire("gestion_ui.js") + "\n" + lire("menu.js"), "RELIEF": lire("relief.js") + "\n" + lire("mouvement.js"),
               "N": str(len(jointes)), "MAJ": maj or "date non renseignée"}
    return re.sub(r"__([A-Z]+)__", lambda m: valeurs.get(m.group(1), m.group(0)), lire("gestion_page.html"))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="chemin de config.json")
    p.add_argument("--hors-ligne", action="store_true", help="ne pas demander le taux GBP du jour à la BCE")
    args = p.parse_args(argv)
    conf = charger_config(args.config)
    if not args.hors_ligne:
        conf = maj_taux_bce(conf)
    annonces = build.charger_annonces()
    chiffrees = build.construire(annonces, charger_fiches(), conf)[0]
    jointes = [{k: o.get(k) for k in CHAMPS} for o in chiffrees]
    demandes = acheteurs.recentes(acheteurs.cibles(acheteurs.preparer(acheteurs.charger(os.path.join(ICI, "acheteurs.jsonl")), conf["taux_change"])[0]))  # France, Belgique au plus (comme l'onglet Acheteurs)
    with open(os.path.join(ICI, "gestion.html"), "w", encoding="utf-8") as f:
        f.write(rendre(jointes, build.date_releve(annonces), donnees_accueil(chiffrees, demandes, conf), donnees_papiers(conf)))
    print(f"gestion.html : {len(jointes)} annonces jointes, plafond {preferences.de_conf(conf)['budget_max_eur']} €")
    return jointes


if __name__ == "__main__":
    main()
