"""Onglet « Acheteurs » : demandes publiques de recherche (WTB, recherche, busco)
rapprochées des voitures de la base.

  python3 site/acheteurs.py                       -> site/acheteurs.html (page seule)
  python3 site/acheteurs.py --fusion IN.html OUT  -> IN.html + un 2e onglet « Acheteurs »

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

PAYS = {"FR": "France", "GB": "Royaume-Uni", "ES": "Espagne", "PT": "Portugal", "HU": "Hongrie",
        "DE": "Allemagne", "IT": "Italie", "BE": "Belgique", "NL": "Pays-Bas", "autre": "autre pays"}
VISIBLES = 4  # voitures montrées par demande ; le reste se déplie
ANCIEN = 2025  # une demande d'avant cette année sert de repère, pas de piste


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
        ecart = None if bmax is None else bmax - o["cout"]
        res.append({"id": o["id"], "titre": o["titre"], "pays": o["pays"], "cout": o["cout"], "url": o.get("url"),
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
    return f"{v:,.0f} €".replace(",", " ")


def pluriel(n, mot, pl=None):
    return f"{n} {mot if n < 2 else (pl or mot + 's')}"


def _ligne(r):
    """Une voiture de la base : titre cliquable vers l'annonce, pays en clair, écart à droite."""
    e = html.escape
    if r["ecart"] is None:
        c = ""
    else:
        cl = "pos" if r["ecart"] >= 0 else "neg"
        c = f'<span class="ac-e {cl}">{"+" if r["ecart"] >= 0 else "−"}{eur(abs(r["ecart"]))}</span>'
    vol = " · volant à droite" if r.get("volant") == "droite" else ""
    u = r.get("url") or ""
    titre = (f'<a href="{e(u)}" target="_blank" rel="noopener noreferrer">{e(r["titre"])}</a>'
             if u.startswith("https://") else e(r["titre"]))
    return (f'<li><span class="ac-n">{titre} <small>{e(PAYS.get(r["pays"], r["pays"]))}{vol} · '
            f'rendu {eur(r["cout"])}</small></span>{c}</li>')


def resume(dems, offres):
    """Ce que la page dit en une ligne : combien de demandes, combien servies par la base."""
    servies = sum(1 for d in dems if any(r["dans_budget"] for r in correspondances(d, offres)))
    verif = sum(1 for d in dems if d.get("verifie"))
    return (f"{pluriel(len(dems), 'demande')}, dont {servies} avec au moins une voiture de ta base dans le budget. "
            f"{verif} sur {len(dems)} vérifiées à la main.")


def _carte(d, offres):
    e = html.escape
    b = budget_eur(d)
    if b and b[0] and b[1]:
        bud = f"{eur(b[0])} à {eur(b[1])}"
    elif b and b[1]:
        bud = f"jusqu'à {eur(b[1])}"
    else:
        bud = "budget non dit"
    if d.get("devise") == "GBP" and d.get("budget"):
        lo, hi = d["budget"]
        bud += f" ({'£' + format(lo, ',') + '-' if lo else '£'}{hi:,})"
    date = d.get("date")
    quand = "date inconnue" if not date else "/".join(reversed(date.split("-")))
    tags = [f'<span class="tag">{e(PAYS.get(d["pays"], d["pays"]))}</span>']
    if not d.get("verifie"):
        tags.append('<span class="tag">non vérifié</span>')
    elif date and int(date[:4]) < ANCIEN:
        tags.append('<span class="tag">ancien : repère de demande</span>')
    m = correspondances(d, offres)
    if d.get("special"):
        lignes = f'<p class="ac-v">{e(d["special"])}.</p>'
    elif not m:
        lignes = '<p class="ac-v">Aucune voiture de la base ne correspond.</p>'
    else:
        li = [_ligne(r) for r in m]
        n = sum(r["dans_budget"] for r in m)
        if n:
            ent = f"{pluriel(n, 'voiture')} de ta base dans son budget"
        elif b:
            ent = "Aucune dans son budget : les plus proches"
        else:
            ent = "À proposer (budget non dit)"
        lignes = f'<h3>{ent}</h3><ul class="ac-m">{"".join(li[:VISIBLES])}</ul>'
        if len(m) > VISIBLES:
            reste = len(m) - VISIBLES
            lignes += (f'<details class="ac-x"><summary>Voir {pluriel(reste, "autre voiture", "autres voitures")}</summary>'
                       f'<ul class="ac-m">{"".join(li[VISIBLES:])}</ul></details>')
    return (f'<article class="ac">'
            f'<a class="ac-t" href="{e(d["url"])}" target="_blank" rel="noopener noreferrer">{e(d["titre"])}</a>'
            f'<div class="m">{"".join(tags)}{e(d["source"])} · {e(quand)}</div>'
            f'<div class="ac-b">{e(bud)}</div>'
            f'<p class="ac-d">{e(d["detail"])}</p>{lignes}</article>')


CSS = """<style>
.tabs{display:flex;gap:6px;margin:14px 0 4px}
.tabs button{font:inherit;font-size:15px;min-height:40px;padding:0 16px;border-radius:99px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.tabs button[aria-selected=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.ac-list{display:flex;flex-direction:column;gap:8px;margin-top:14px}
.ac{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}
.ac-t{font-weight:500;font-size:17px;color:var(--ink);text-decoration:none}.ac-t:hover{text-decoration:underline}
.ac-b{font-size:20px;font-weight:700;margin-top:6px;font-variant-numeric:tabular-nums}
.ac-d{margin:4px 0 10px;font-size:15px}
.ac h3{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--mut);margin:12px 0 6px;font-weight:500}
.ac-m{list-style:none;padding:0;margin:0}
.ac-m li{display:flex;justify-content:space-between;gap:12px;padding:7px 0;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}
.ac-m li:last-child{border:0}.ac-m small{color:var(--mut);font-size:13px;display:block}
.ac-n{flex:1;min-width:0;overflow-wrap:anywhere}.ac-n a{color:inherit;text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:3px}
.ac-n a:hover{text-decoration-color:currentColor}.ac-e{font-weight:700;white-space:nowrap}
.ac-x summary{cursor:pointer;color:var(--mut);font-size:14px;padding:10px 0 4px;min-height:40px}
.ac-x[open] summary{border-bottom:1px solid var(--line)}
.ac-r{margin:14px 0 0;font-size:15px}.ac-l{color:var(--mut);font-size:13px;margin:4px 0 0}
.ac a:focus-visible,.ac-x summary:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.ac-v{font-size:13px;color:var(--mut);margin:6px 0 0}
[hidden]{display:none!important}
.ac-note{color:var(--mut);font-size:14px;margin-top:20px;border-top:1px solid var(--line);padding-top:12px}
</style>"""

NOTE = ("Demandes publiques trouvées sur des forums (FR, UK, ES), consultées à la main. "
        "Seul le lien vers le post est gardé, aucune coordonnée. Les groupes Facebook, Instagram "
        "et les annonces « recherche » de leboncoin demandent un compte : ils ne sont pas couverts ici.")


LEGENDE = ("Chiffre à droite = son budget max − coût rendu en France : "
           "ce qu'il te resterait au plus, pas un prix promis.")


def section(dems, offres):
    cartes = "".join(_carte(d, offres) for d in ordre(dems, offres))
    tete = (f'<p class="ac-r">{html.escape(resume(dems, offres))}</p>'
            f'<p class="ac-l">{html.escape(LEGENDE)}</p>')
    return (f'<section id="acheteurs" hidden>{tete}<div class="ac-list">{cartes}</div>'
            f'<p class="ac-note">{html.escape(NOTE)}</p></section>')


ONGLETS = ('<div class="tabs" role="tablist"><button role="tab" aria-selected="true" data-t="offres">Offres</button>'
           '<button role="tab" aria-selected="false" data-t="acheteurs">Acheteurs</button></div>')

JS = """<script>{
const ids=['main','chips','sub'],h=document.querySelector('h1'),f=document.querySelector('footer'),a=document.getElementById('acheteurs'),t0=h.textContent;
document.querySelector('.tabs').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const ach=b.dataset.t==='acheteurs';
document.querySelectorAll('.tabs button').forEach(x=>x.setAttribute('aria-selected',x===b));
ids.forEach(i=>{const el=document.getElementById(i);if(el)el.hidden=ach});if(f)f.hidden=ach;a.hidden=!ach;h.textContent=ach?'Acheteurs':t0;});
}</script>"""


def fusion(page, dems, offres):
    """Ajoute l'onglet à une page déjà construite par build.py, sans toucher page.html."""
    for repere in ('<div class="brand">Vroum</div>', "</main>", "</head>", "</body>"):
        if repere not in page:
            raise ValueError(f"repère absent de la page : {repere}")
    page = page.replace("</head>", CSS + "</head>", 1)
    page = page.replace('<div class="brand">Vroum</div>', '<div class="brand">Vroum</div>' + ONGLETS, 1)
    page = page.replace("</main>", "</main>" + section(dems, offres), 1)
    return page.replace("</body>", JS + "</body>", 1)


SEULE = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Vroum · acheteurs</title>
<style>:root{color-scheme:light dark;--bg:light-dark(#ececee,#131416);--card:light-dark(#fff,#1b1c1f);--ink:light-dark(#111,#eceded);--mut:light-dark(#6b6d72,#9a9ca2);--line:light-dark(#dfe0e3,#2a2c31);--acc:#ff4f00;--ok:light-dark(#0b7a43,#3ccf7e);--bad:light-dark(#b42318,#ff7a6e)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
.wrap{max-width:920px;margin:0 auto;padding:clamp(24px,4vw,56px) max(4vw,16px) 64px}
.brand{font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--acc);font-weight:700}
h1{font-size:clamp(30px,5vw,46px);margin:6px 0 8px}.m{color:var(--mut);font-size:14px}
.tag{display:inline-block;font-size:12px;padding:1px 8px;border-radius:99px;border:1px solid var(--line);margin-right:6px}
.pos{color:var(--ok)}.neg{color:var(--bad)}a.back{color:var(--mut)}</style>__CSS__</head>
<body><div class="wrap"><div class="brand">Vroum</div><h1>Acheteurs</h1>
<a class="back" href="index.html">← Meilleures offres</a>__SECTION__</div></body></html>"""


def main(argv):
    dems = charger(os.path.join(ICI, "acheteurs.jsonl"))
    with open(os.path.join(ICI, "data.json"), encoding="utf-8") as f:
        offres = json.load(f)
    if len(argv) == 3 and argv[0] == "--fusion":
        with open(argv[1], encoding="utf-8") as f:
            page = f.read()
        with open(argv[2], "w", encoding="utf-8") as f:
            f.write(fusion(page, dems, offres))
        print(f"{argv[2]} : onglet Acheteurs ajouté ({len(dems)} demandes)")
        return
    sortie = os.path.join(ICI, "acheteurs.html")
    page = SEULE.replace("__CSS__", CSS).replace("__SECTION__", section(dems, offres).replace(" hidden", "", 1))
    with open(sortie, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"{sortie} : {len(dems)} demandes")


if __name__ == "__main__":
    main(sys.argv[1:])
