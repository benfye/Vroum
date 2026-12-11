#!/usr/bin/env python3
"""Compare deux data.json du site et écrit le message des nouvelles voitures intéressantes (vide s'il n'y en a pas).

    python3 scripts/nouvelles_offres.py AVANT.json APRES.json [--mention @login]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vroum_lib import nouveautes  # noqa: E402


def lire(chemin):
    try:
        with open(chemin, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, list) else []
    except (OSError, ValueError):
        return []


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("avant"), p.add_argument("apres"), p.add_argument("--mention", default="")
    a = p.parse_args()
    print(nouveautes.message(nouveautes.nouvelles(lire(a.avant), lire(a.apres)), a.mention), end="")
