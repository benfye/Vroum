"""Onglet « Acheteurs » : demandes publiques de recherche (WTB, recherche, busco)
rapprochées des voitures de la base.

  python3 site/build.py && python3 site/acheteurs.py   -> ajoute l'onglet à site/index.html
  (page.html prévoit l'emplacement <!--ACHETEURS--> ; sans ce script, l'onglet reste caché)

Données : site/acheteurs.jsonl (une demande par ligne, lien vers le post public,
jamais de nom ni de coordonnées). Offres : site/data.json, produit par build.py.
"""
import datetime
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


def _date(v):
    try:
        return datetime.date.fromisoformat(v)
    except (TypeError, ValueError):
        return None


def preparer(dems, taux=None, auj=None):
    """(demandes utilisables, rejets). Une ligne mal saisie ne fait pas tomber la page :
    elle est écartée avec sa raison, ou gardée sans le champ illisible."""
    taux = taux or DEFAUT["taux_change"]
    auj = auj or datetime.date.today()
    bonnes, rejets = [], []
    for i, brut in enumerate(dems, 1):
        d = dict(brut) if isinstance(brut, dict) else {}
        nom = d.get("id") or f"ligne {i}"
        manque = [c for c in ("titre", "source", "detail") if not isinstance(d.get(c), str) or not d[c].strip()]
        if not isinstance(d.get("url"), str) or not d["url"].startswith("https://"):
            manque.append("url en https")
        if not isinstance(d.get("modeles"), list) or not d["modeles"]:
            manque.append("modeles")
        if manque:
            rejets.append((nom, "manque : " + ", ".join(manque)))
            continue
        if not isinstance(d.get("pays"), str):
            d["pays"] = "autre"
        j = _date(d.get("date"))
        d["date"] = j.isoformat() if j and j <= auj else None  # illisible ou future : inconnue, donc non retenue
        b = d.get("budget")
        if isinstance(b, (int, float)) and not isinstance(b, bool):
            b = [None, b]
        ok = (isinstance(b, (list, tuple)) and len(b) == 2 and b[1] is not None
              and all(v is None or (isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0) for v in b))
        d["budget"] = list(b) if ok else None
        devise = d.get("devise") or "EUR"
        if d["budget"] and devise not in taux:
            d["budget"], d["budget_note"] = None, f"Budget en {devise} : devise non convertie"
        a = d.get("annees")
        d["annees"] = sorted(a) if isinstance(a, (list, tuple)) and len(a) == 2 and all(isinstance(v, int) for v in a) else None
        bonnes.append(d)
    return bonnes, rejets


def budget_eur(dem, taux=None):
    """(min, max) du budget en euros ; None si non dit."""
    taux = taux or DEFAUT["taux_change"]
    b = dem.get("budget")
    if not b:
        return None
    t = taux.get(dem.get("devise") or "EUR")
    if t is None:
        return None  # devise inconnue : pas de conversion inventée
    return tuple(None if v is None else round(v * t) for v in b)


def decote_volant(dem, o):
    """Part du budget à retirer quand la voiture a le volant à droite et que l'acheteur roule à droite.
    Même constante que la revente en France (vroum_lib.config)."""
    if o.get("volant") == "droite" and dem.get("pays") in ("FR", "ES"):
        return DEFAUT["decote_conduite_droite"]
    return 0


def correspondances(dem, offres, taux=None):
    """Voitures de la base qui répondent à la demande, les plus proches du budget d'abord.
    ecart = budget max (baissé si volant à droite pour un acheteur qui roule à droite) − prix de la voiture
    chez lui : sur place si elle est dans son pays, rendue en France s'il est en France. Ailleurs la base
    ne sait pas chiffrer le rendu : pas d'écart. None aussi sans budget."""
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
        chiffrable = sur_place or dem.get("pays", "FR") == "FR"
        dec = decote_volant(dem, o)
        ecart = None if bmax is None or not chiffrable else round(bmax * (1 - dec)) - base
        res.append({"chiffrable": chiffrable, "decote": dec if ecart is not None else 0, "travaux": o.get("travaux") or 0,
                    "id": o["id"], "titre": o["titre"], "pays": o["pays"], "cout": base, "sur_place": sur_place, "url": o.get("url"),
                    "volant": o.get("volant"), "ecart": ecart,
                    "dans_budget": ecart is not None and ecart >= 0})
    res.sort(key=lambda r: (not r["dans_budget"], -(r["ecart"] if r["ecart"] is not None else -10**9), r["cout"]))
    return res


def ordre(dems, offres):
    """Demandes avec des voitures dans leur budget d'abord, puis les plus récentes."""
    def cle(d):
        n = sum(r["dans_budget"] for r in correspondances(d, offres))
        j = _date(d.get("date"))
        return (-n, -(j.toordinal() if j else 0))
    return sorted(dems, key=cle)


def eur(v):
    return f"{v:,.0f} €".replace(",", "\u202f")


def recentes(dems, annee=ANNEE_MIN):
    """Seules les demandes datées de l'année voulue ou après (souhait de jérém : 2026)."""
    return [d for d in dems if _date(d.get("date")) and _date(d["date"]).year >= annee]


def _budget_txt(d):
    b = budget_eur(d)
    if not b:
        return d.get("budget_note") or "Budget non dit"
    lo, hi = b
    t = f"{eur(lo)} à {eur(hi)}" if lo else f"Jusqu'à {eur(hi)}"
    if d.get("devise") == "GBP":
        blo, bhi = d["budget"]
        t += f" (£{blo:,}-{bhi:,})" if blo else f" (£{bhi:,})"
    return t


def pluriel(n, mot, pl=None):
    return f"{n} {mot if n < 2 else (pl or mot + 's')}"


def _ligne(r):
    """Une voiture de la base : titre cliquable vers l'annonce du vendeur, bouton vers sa fiche,
    pays en clair, écart à droite (seulement si l'acheteur a dit un budget)."""
    e = html.escape
    c = ""
    if r["ecart"] is not None:
        cl = "pos" if r["ecart"] >= 0 else "neg"
        c = f'<span class="ac-e {cl}">{"+" if r["ecart"] > 0 else "−" if r["ecart"] < 0 else ""}{eur(abs(r["ecart"]))}</span>'
    vol = " · volant à droite" if r.get("volant") == "droite" else ""
    if r.get("decote"):
        vol += f" (−{r['decote'] * 100:g} % sur son budget)"
    u = r.get("url") or ""
    titre = (f'<a href="{e(u)}" target="_blank" rel="noopener noreferrer">{e(r["titre"])} ↗</a>'
             if u.startswith("https://") else e(r["titre"]))
    prix = "prix sur place" if r.get("sur_place") else "rendu en France"
    prix = f"{prix} {eur(r['cout'])}"
    if not r.get("chiffrable", True):
        prix += " (rendu chez lui non calculé)"
    if r.get("travaux"):
        prix += f" · hors travaux estimés {eur(r['travaux'])}"
    return (f'<li><span class="ac-n">{titre}<small>{e(PAYS.get(r["pays"], r["pays"]))}{vol} · {e(prix)} · '
            f'<button type="button" class="fiche-lien" data-offre="{e(r["id"])}">voir la fiche</button></small></span>{c}</li>')


def resume(dems, offres):
    """Ce que la page dit en une ligne : combien de demandes, combien servies par la base."""
    servies = sum(1 for d in dems if any(r["dans_budget"] for r in correspondances(d, offres)))
    verif = sum(1 for d in dems if d.get("verifie"))
    return (f"{pluriel(len(dems), 'demande')}, dont {servies} avec au moins une voiture de ta base dans le budget. "
            f"{verif} sur {len(dems)} vérifiées à la main.")


def _carte(d, offres):
    e = html.escape
    quand = "/".join(reversed(d["date"].split("-")))
    m = correspondances(d, offres)
    if d.get("special"):
        bas = f'<p class="note">{e(d["special"])}.</p>'
    elif not m:
        bas = '<p class="note">Aucune voiture de ta base ne correspond pour l\'instant.</p>'
    else:
        n = sum(r["dans_budget"] for r in m)
        if not budget_eur(d):
            ent = f"À proposer (budget non dit) : {pluriel(len(m), 'voiture')}"
        elif n:
            ent = f"{pluriel(n, 'voiture')} dans son budget"
        else:
            ent = "Aucune dans son budget : les plus proches"
        bas = f'<div class="ent">{e(ent)}</div><ul class="corresp">{"".join(_ligne(r) for r in m[:4])}</ul>'
        if len(m) > 4:
            reste = len(m) - 4
            bas += (f'<details><summary>Voir {pluriel(reste, "autre voiture", "autres voitures")}</summary>'
                    f'<ul class="corresp">{"".join(_ligne(r) for r in m[4:])}</ul></details>')
    return (f'<article class="demande"><div class="quand">{e(quand)} · {e(PAYS.get(d["pays"], d["pays"]))} · {e(d["source"])}</div>'
            f'<h3>{e(d["titre"])}</h3><div class="bud">{e(_budget_txt(d))}</div>'
            f'<p>{e(d["detail"])}</p>{bas}'
            f'<a class="btn sec" href="{e(d["url"])}" target="_blank" rel="noopener noreferrer">Lire la demande ↗</a></article>')


NOTE = ("Demandes publiques publiées en 2026 sur des forums (FR, UK, ES), consultées à la main. "
        "Seul le lien vers le post est gardé, aucune coordonnée. Cette fois, seules des demandes de MX-5 "
        "au Royaume-Uni datent de 2026 ; les groupes Facebook, Instagram et les « recherche » leboncoin "
        "demandent un compte et ne sont pas couverts.")


def section(dems, offres):
    dems, rejets = preparer(dems)
    for nom, raison in rejets:
        print(f"demande écartée ({nom}) : {raison}", file=sys.stderr)
    dems = recentes(dems)
    cartes = "".join(_carte(d, offres) for d in ordre(dems, offres))
    return (f'<section id="acheteurs" class="vue" hidden>'
            f'<div class="rubrique"><span class="num">{len(dems):02d}</span><h2>Ils cherchent</h2>'
            f'<p>{html.escape(resume(dems, offres))} Chiffre vert ou rouge = son budget max − prix de la voiture (sur place, ou rendue en France), hors travaux : un plafond, pas un prix promis. Volant à droite pour un acheteur en France ou en Espagne : budget compté {DEFAUT["decote_conduite_droite"] * 100:g} % plus bas, comme pour la revente.</p></div>'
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
    print(f"{dst} : onglet Acheteurs, {len(recentes(preparer(dems)[0]))} demandes de {ANNEE_MIN} ou après")


if __name__ == "__main__":
    main(sys.argv[1:])
