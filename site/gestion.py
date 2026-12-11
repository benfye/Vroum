#!/usr/bin/env python3
"""Génère le tableau de bord de gestion : site/gestion.html (suivi des voitures, comptes, associés).

    python3 site/gestion.py              taux GBP du jour (BCE)
    python3 site/gestion.py --hors-ligne taux de la configuration, sans réseau

La page est publique mais ne contient aucune donnée de gestion : le suivi et les comptes sont saisis dans le
navigateur de chacun et y restent (localStorage, export et import par fichier). Seules les annonces déjà
publiées par la page « Meilleures offres » y sont jointes, pour suivre une voiture en un geste avec son estimation.
Calculs de gestion : site/gestion.js (testés par tests/gestion_test.js). Chiffrage des annonces : vroum_lib.
"""
import argparse
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
sys.path.insert(0, ICI)

import build  # noqa: E402
from vroum_lib import offres  # noqa: E402
from vroum_lib.config import charger_config, charger_fiches, maj_taux_bce  # noqa: E402

CHAMPS = ("id", "titre", "modele", "pays", "url", "prix_eur", "cout", "revente", "travaux", "marge")


def offres_jointes(annonces, fiches, conf):
    """Annonces chiffrées, réduites aux champs utiles au suivi, triées par bénéfice avant travaux."""
    chiffrees, _ = build.construire(annonces, fiches, conf)
    return [{k: o[k] for k in CHAMPS} for o in chiffrees]


def lire(nom):
    with open(os.path.join(ICI, nom), encoding="utf-8") as f:
        return f.read()


def rendre(jointes, maj):
    valeurs = {"OFFRES": json.dumps(jointes, ensure_ascii=False).replace("</", "<\\/"), "LOGIQUE": lire("gestion.js"), "UI": lire("gestion_ui.js"),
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
    jointes = offres_jointes(annonces, charger_fiches(), conf)
    with open(os.path.join(ICI, "gestion.html"), "w", encoding="utf-8") as f:
        f.write(rendre(jointes, build.date_releve(annonces)))
    print(f"gestion.html : {len(jointes)} annonces jointes, plafond {offres.PLAFOND_EUR} €")
    return jointes


if __name__ == "__main__":
    main()
