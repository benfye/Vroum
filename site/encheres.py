#!/usr/bin/env python3
"""Génère l'onglet « Enchères » : site/encheres.html (issue #180).

    python3 site/encheres.py              taux GBP du jour (BCE)
    python3 site/encheres.py --hors-ligne taux de la configuration, sans réseau

Lots des ventes aux enchères à venir (site/encheres.jsonl, relevés à la main : les maisons n'ont ni API ni flux).
Chiffrage par vroum_lib/encheres.py (le même que les annonces, prime acheteur comprise). Aucun chiffre défini ici.
"""
import argparse
import json
import os
import re
import sys
from datetime import date

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
sys.path.insert(0, ICI)

from tableau import e, eur, lien, montant, nombre, signe  # noqa: E402
from vroum_lib import encheres, offres, preferences  # noqa: E402
from vroum_lib.config import charger_config, charger_fiches, maj_taux_bce  # noqa: E402

JOURS = ("lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim.")
MOIS = ("janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc.")


def charger_lots(dossier=ICI):
    """Lots de site/encheres.jsonl ; une ligne illisible devient un lot marqué `_invalide`, écarté avec sa raison."""
    chemin = os.path.join(dossier, "encheres.jsonl")
    if not os.path.exists(chemin):
        return []
    lots = []
    with open(chemin, encoding="utf-8") as f:
        for numero, ligne in enumerate(f, start=1):
            if not ligne.strip():
                continue
            try:
                a = json.loads(ligne)
            except ValueError as err:
                a = {"titre": f"encheres.jsonl ligne {numero}", "_invalide": f"JSON illisible ({err})"}
            lots.append(a if isinstance(a, dict) else {"titre": f"encheres.jsonl ligne {numero}", "_invalide": "attendu un objet JSON par ligne"})
    return lots


def jour_fr(iso, fin=None):
    d = date.fromisoformat(iso)
    t = f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month - 1]} {d.year}"
    if fin and fin != iso:
        f = date.fromisoformat(fin)
        t = f"{JOURS[d.weekday()]} {d.day} et {JOURS[f.weekday()]} {f.day} {MOIS[f.month - 1]} {f.year}"
    return t


def dans(jours):
    return "aujourd'hui" if jours <= 0 else "demain" if jours == 1 else f"dans {jours} jours"


def carte(o):
    d = o["devise"]
    est = o["estimation"]
    if o["enchere"]:
        prix_t, prix_l = montant(o["enchere"], d), "Enchère en cours"
    elif est:
        prix_t, prix_l = f"{nombre(est[0])} – {montant(est[1], d)}", "Estimation"
    else:
        prix_t, prix_l = "pas publiée", "Estimation"
    if o["plafond"]:
        plaf = f'<div class="fort"><dt>Enchère max</dt><dd class="pos">{montant(o["plafond"], d)}</dd><dd class="sous">{eur(o["plafond_eur"])}</dd></div>'
    else:
        plaf = '<div class="fort"><dt>Enchère max</dt><dd class="neg">aucune</dd><dd class="sous">pas rentable</dd></div>'
    if o["base"] in ("enchere", "estimation"):
        qui = "à l'enchère en cours" if o["base"] == "enchere" else "à l'estimation " + ("basse" if est and o["prix"] == est[0] else "haute")
        ben = f'<div><dt>Bénéfice {e(qui)}</dt><dd class="{"pos" if o["marge"] >= 0 else "neg"}">{signe(o["marge"])}</dd></div>'
    else:
        ben = ""
    meta = " · ".join(x for x in [o.get("maison"), o.get("lieu"), "volant à droite" if o["volant"] == "droite" else None] if x)
    return f"""<article class="carte lot" data-fin="{e(o['date_fin'])}">
 <div class="tete"><div class="qui"><h3>{lien(o)}</h3><p class="meta">{e(meta)}</p></div>
  <p class="quand"><b>{e(jour_fr(o['date'], o['date_fin']))}</b><span data-jour="{e(o['date'])}">{e(dans(o['jours']))}</span></p></div>
 <dl class="chiffres">
  {plaf}
  <div><dt>{prix_l}</dt><dd>{e(prix_t)}</dd></div>
  <div><dt>Revente en France</dt><dd>{eur(o['revente'])}</dd></div>
  {ben}
 </dl>
 {f'<p class="src">{e(o["note"])}.</p>' if o["note"] else ''}
</article>"""


def bloc_hors_budget(hors, plafond):
    """Lots au-dessus du budget (Supra MK4, Skyline, RX-7… demande de jérém, 12/12/2026) : à part, pour suivre la cote."""
    if not hors:
        return ""
    return (f'<h2>Hors budget</h2><p class="h2aide">{len(hors)} lot{"s" if len(hors) > 1 else ""} au-dessus de {e(plafond)} € : '
            f'à suivre pour la cote, pas à enchérir.</p><div class="liste" id="hors-budget">{"".join(carte(o) for o in hors)}</div>')


def rendre(lots, conf, gabarit, aujourdhui=None, hors=()):
    aujourdhui = aujourdhui or date.today()
    ventes = sorted({(o["date"], o.get("maison") or "") for o in lots})
    rentables = sum(1 for o in lots if o["plafond"])
    if lots:
        corps = "".join(carte(o) for o in lots)
    else:
        corps = '<p class="vide">Aucun lot à venir pour l\'instant.</p>'
    prochaine = jour_fr(ventes[0][0]) if ventes else "aucune"
    tuiles = (f'<div class="tuile"><b>{len(lots)}</b><span>lots suivis</span></div>'
              f'<div class="tuile"><b>{rentables}</b><span>avec une enchère max</span></div>'
              f'<div class="tuile"><b>{len(ventes)}</b><span>ventes</span><small>prochaine : {e(prochaine)}</small></div>')
    with open(os.path.join(ICI, "theme.css"), encoding="utf-8") as f:
        theme = f.read()
    with open(os.path.join(ICI, "menu.js"), encoding="utf-8") as f:
        menu = f.read()
    plafond = f"{preferences.de_conf(conf)['budget_max_eur']:,}".replace(",", " ")
    valeurs = {"THEME": theme, "MENU": menu, "TUILES": tuiles, "LOTS": corps, "HORS": bloc_hors_budget(hors, plafond),
               "PLAFOND": plafond,
               "TAUX": f"{conf['taux_change']['GBP']:g}".replace(".", ","), "MAJ": e(offres.date_fr(aujourdhui.isoformat()))}
    return re.sub(r"__([A-Z]+)__", lambda m: valeurs.get(m.group(1), m.group(0)), gabarit)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="chemin de config.json")
    p.add_argument("--hors-ligne", action="store_true", help="ne pas demander le taux GBP du jour à la BCE")
    args = p.parse_args(argv)
    conf = charger_config(args.config)
    if not args.hors_ligne:
        conf = maj_taux_bce(conf)
    budget = preferences.de_conf(conf)["budget_max_eur"]
    hors = []
    lots, ecartes = encheres.evaluer_tous(charger_lots(), charger_fiches(conf), conf, budget, hors_budget=hors)
    with open(os.path.join(ICI, "encheres_page.html"), encoding="utf-8") as f:
        gabarit = f.read()
    with open(os.path.join(ICI, "encheres.html"), "w", encoding="utf-8") as f:
        f.write(rendre(lots, conf, gabarit, hors=hors))
    for o in lots:
        print(f"{o['date']} {o['plafond'] or '-':>6} {o['devise']} {o['revente']:>6} {o['titre'][:44]}")
    print(f"{len(lots)} lots à venir, {len(hors)} hors budget")
    for titre, raison in ecartes:
        print(f"ÉCARTÉ : {titre} : {raison}", file=sys.stderr)
    return lots, ecartes


if __name__ == "__main__":
    main()
