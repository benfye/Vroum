"""Onglet « Acheteurs » : demandes publiques de recherche (WTB, recherche, busco)
rapprochées des voitures de la base.

  python3 site/build.py && python3 site/acheteurs.py   -> ajoute l'onglet à site/index.html
  (page.html prévoit l'emplacement <!--ACHETEURS--> ; sans ce script, l'onglet reste caché)

Données : site/acheteurs.jsonl (une demande par ligne, lien vers le post public,
jamais de nom ni de coordonnées). Offres : site/data.json, produit par build.py.
"""
import html
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
from vroum_lib.config import DEFAUT  # noqa: E402  une seule source pour le taux de change

PAYS = {"FR": "France", "GB": "Royaume-Uni", "ES": "Espagne"}
ANNEE_MIN = 2026  # jérém : les demandes d'avant 2026 ne l'intéressent pas


def charger(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def budget_eur(dem, taux=None):
    """(min, max) du budget en euros ; None si non dit."""
    taux = taux or DEFAUT["taux_change"]
    b = dem.get("budget")
    if not b:
        return None
    t = taux.get(dem.get("devise", "EUR"), 1.0)
    return tuple(None if v is None else round(v * t) for v in b)


def correspondances(dem, offres, taux=None):
    """Voitures de la base qui répondent à la demande, les plus proches du budget d'abord.
    ecart = budget max − coût rendu en France (None sans budget)."""
    if dem.get("special"):
        return []  # version spéciale : les versions normales ne sont pas comparables
    b = budget_eur(dem, taux)
    bmax = b[1] if b else None
    a = dem.get("annees")
    res = []
    for o in offres:
        if o["modele"] not in dem["modeles"]:
            continue
        if a and o.get("annee") and not (a[0] <= o["annee"] <= a[1]):
            continue
        # Même pays que l'acheteur : il l'achète sur place, sans import vers la France.
        sur_place = o["pays"] == dem.get("pays")
        base = o.get("prix_eur", o["cout"]) if sur_place else o["cout"]
        ecart = None if bmax is None else bmax - base
        res.append({"id": o["id"], "titre": o["titre"], "pays": o["pays"], "cout": base, "sur_place": sur_place,
                    "volant": o.get("volant"), "ecart": ecart,
                    "dans_budget": ecart is not None and ecart >= 0})
    res.sort(key=lambda r: (not r["dans_budget"], -(r["ecart"] if r["ecart"] is not None else -10**9), r["cout"]))
    return res


def ordre(dems, offres):
    """Demandes avec des voitures dans leur budget d'abord, puis les plus récentes."""
    def cle(d):
        n = sum(r["dans_budget"] for r in correspondances(d, offres))
        return (-n, -(int((d.get("date") or "0000")[:4])))
    return sorted(dems, key=cle)


def eur(v):
    return f"{v:,.0f} €".replace(",", "\u202f")


def recentes(dems, annee=ANNEE_MIN):
    """Seules les demandes datées de l'année voulue ou après (souhait de jérém : 2026)."""
    return [d for d in dems if d.get("date") and int(d["date"][:4]) >= annee]


def _budget_txt(d):
    b = budget_eur(d)
    if not b:
        return "Budget non dit"
    lo, hi = b
    t = f"{eur(lo)} à {eur(hi)}" if lo else f"Jusqu'à {eur(hi)}"
    if d.get("devise") == "GBP":
        blo, bhi = d["budget"]
        t += f" (£{blo:,}-{bhi:,})" if blo else f" (£{bhi:,})"
    return t


def _carte(d, offres):
    e = html.escape
    quand = "/".join(reversed(d["date"].split("-")))
    m = correspondances(d, offres)
    if d.get("special"):
        bas = f'<p class="note">{e(d["special"])}.</p>'
    elif not m:
        bas = '<p class="note">Aucune voiture de ta base ne correspond pour l\'instant.</p>'
    else:
        li = []
        for r in m[:4]:
            ec = ""
            if r["ecart"] is not None:
                cl = "pos" if r["ecart"] >= 0 else "neg"
                ec = f'<span class="ec {cl}">{"+" if r["ecart"] >= 0 else "−"}{eur(abs(r["ecart"]))}</span>'
            vol = " · volant à droite" if r.get("volant") == "droite" else ""
            li.append(f'<li><a href="#o-{e(r["id"])}" data-offre="{e(r["id"])}">{e(r["titre"])}</a>{ec}'
                      f'<small>{e(r["pays"])}{vol} · {"prix sur place" if r["sur_place"] else "rendu en France"} {eur(r["cout"])}</small></li>')
        plus = f'<p class="note">+ {len(m) - 4} autre(s) dans ta base.</p>' if len(m) > 4 else ""
        leg = '<p class="note">Chiffre = son budget max − prix de la voiture (sur place, ou rendue en France) : un plafond, pas un prix promis.</p>' if budget_eur(d) else ""
        bas = f'<ul class="corresp">{"".join(li)}</ul>{plus}{leg}'
    return (f'<article class="demande"><div class="quand">{e(quand)} · {e(PAYS.get(d["pays"], d["pays"]))} · {e(d["source"])}</div>'
            f'<h3>{e(d["titre"])}</h3><div class="bud">{e(_budget_txt(d))}</div>'
            f'<p>{e(d["detail"])}</p>{bas}'
            f'<a class="btn sec" href="{e(d["url"])}" target="_blank" rel="noopener noreferrer">Lire la demande ↗</a></article>')


NOTE = ("Demandes publiques publiées en 2026 sur des forums (FR, UK, ES), consultées à la main. "
        "Seul le lien vers le post est gardé, aucune coordonnée. Cette fois, seules des demandes de MX-5 "
        "au Royaume-Uni datent de 2026 ; les groupes Facebook, Instagram et les « recherche » leboncoin "
        "demandent un compte et ne sont pas couverts.")


def section(dems, offres):
    dems = recentes(dems)
    cartes = "".join(_carte(d, offres) for d in ordre(dems, offres))
    return (f'<section id="acheteurs" class="vue" hidden>'
            f'<div class="rubrique"><span class="num">{len(dems):02d}</span><h2>Ils cherchent</h2>'
            f'<p>Demandes d\'achat publiques, avec les voitures de ta base qui leur correspondent.</p></div>'
            f'<div class="annonces">{cartes}</div><p class="mention">{html.escape(NOTE)}</p></section>')


REPERE = "<!--ACHETEURS-->"


def fusion(page, dems, offres):
    """Insère l'onglet à l'emplacement prévu par page.html."""
    if REPERE not in page:
        raise ValueError(f"repère absent de la page : {REPERE}")
    return page.replace(REPERE, section(dems, offres), 1)


def main(argv):
    """python3 site/acheteurs.py [IN.html [OUT.html]] : par défaut site/index.html sur place."""
    src = argv[0] if argv else os.path.join(ICI, "index.html")
    dst = argv[1] if len(argv) > 1 else src
    dems = charger(os.path.join(ICI, "acheteurs.jsonl"))
    with open(os.path.join(ICI, "data.json"), encoding="utf-8") as f:
        offres = json.load(f)
    with open(src, encoding="utf-8") as f:
        page = f.read()
    with open(dst, "w", encoding="utf-8") as f:
        f.write(fusion(page, dems, offres))
    print(f"{dst} : onglet Acheteurs, {len(recentes(dems))} demandes de {ANNEE_MIN} ou après")


if __name__ == "__main__":
    main(sys.argv[1:])
