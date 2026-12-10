"""Repères de revente calés sur des ventes réelles (data/ventes/ventes.csv).

Une ligne du fichier = une vente conclue (enchère adjugée ou annonce marquée vendue), avec sa source et sa date.
Le repère d'un modèle est la médiane de ces ventes, en euros, ramenées à une conduite à gauche.
"""
import csv
import os
from statistics import median

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FICHIER = os.path.join(RACINE, "data", "ventes", "ventes.csv")

VENTES_MIN = 3          # en dessous, pas de repère : on préfère « pas assez de données » à un chiffre fragile
DEPUIS = "2023"         # ventes plus anciennes gardées dans le fichier mais hors calcul
VENTES_SOLIDES = 5      # en dessous, ou avec des ventes britanniques ou des versions mélangées : repère « fragile »
BONUS_MAX_MELANGE = 1.0  # versions trop éloignées de la base (M3, Evolution, 500 E) jamais mélangées à la base
NIVEAUX = {1: "France", 2: "Europe, conduite à gauche", 3: "dont Royaume-Uni"}


def charger_ventes(chemin=FICHIER):
    if not os.path.exists(chemin):
        return []
    with open(chemin, encoding="utf-8", newline="") as f:
        lignes = list(csv.DictReader(f))
    for v in lignes:
        v["prix"] = float(v["prix"])
        v["atypique"] = v["atypique"] == "oui"
    return lignes


def _niveau(v):
    """1 = vendue en France à conduite à gauche ; 2 = ailleurs en Europe à gauche ; 3 = le reste (Royaume-Uni, à droite)."""
    if v["conduite"] == "gauche" and v["pays"] == "FR":
        return 1
    if v["conduite"] == "gauche" and v["pays"] not in ("GB", "IE"):
        return 2
    return 3


def prix_eur_gauche(v, conf):
    """Prix en euros d'une voiture équivalente à conduite à gauche, ou None si la devise n'a pas de taux configuré.

    Une vente à conduite à droite (ou de conduite inconnue) est relevée par la décote de conduite à droite
    de la configuration : c'est la même hypothèse que celle appliquée à la revente, dans l'autre sens.
    """
    taux = conf["taux_change"].get(v["devise"])
    if not taux:
        return None
    prix = v["prix"] * taux
    if v["conduite"] != "gauche":
        prix /= 1 - conf["decote_conduite_droite"]
    return prix


def _mediane_par_niveau(prix_niveaux):
    """Médiane au niveau le plus proche de la France qui compte assez de ventes : (valeur, n, niveau) ou None."""
    for niveau in (1, 2, 3):
        echant = [p for p, n in prix_niveaux if n <= niveau]
        if len(echant) >= VENTES_MIN:
            return round(median(echant)), len(echant), niveau
    return None


def _fourchette(r):
    return f"de {r['mini']:,} à {r['maxi']:,} €".replace(",", " ")


def _fragile(n, niveau):
    return n < VENTES_SOLIDES or niveau == 3


FRAGILE = "repère fragile : moins de 5 ventes, ventes britanniques ou versions mélangées"


def repere(fiche, ventes, conf):
    """Repère d'une fiche : {"valeur", "devise", "note", "source", "n", "niveau", "melange", "versions"} ou None.

    "melange" est vrai quand la version de base n'a pas assez de ventes à elle seule et que le repère vient
    de toutes les versions ramenées à la base par leur écart de version (moins fiable).
    """
    bonus = {"base": 0.0, **{v["cle"]: v["bonus"] for v in fiche.get("versions", [])}}
    utiles = []
    for v in ventes:
        if v["modele_id"] != fiche["id"] or v["atypique"] or v["date_vente"] < DEPUIS or v["version_cle"] not in bonus:
            continue
        prix = prix_eur_gauche(v, conf)
        if prix:
            utiles.append((v["version_cle"], prix, _niveau(v), int(v["km"]) if v.get("km") else None))
    par_version = {}
    for cle in bonus:
        r = _mediane_par_niveau([(p, n) for c, p, n, _ in utiles if c == cle])
        if r:
            retenues = [(p, k) for c, p, n, k in utiles if c == cle and n <= r[2]]
            kms = [k for _, k in retenues if k]
            par_version[cle] = {"valeur": r[0], "n": r[1], "niveau": NIVEAUX[r[2]], "fragile": _fragile(r[1], r[2]),
                                "mini": round(min(p for p, _ in retenues)), "maxi": round(max(p for p, _ in retenues)),
                                "km_median": round(median(kms)) if len(kms) >= 3 else None}
    base = par_version.pop("base", None)
    melange = not base
    if base:
        note = f"médiane de {base['n']} ventes réelles de la version de base ({base['niveau']}, {_fourchette(base)})"
    else:
        r = _mediane_par_niveau([(p / (1 + bonus[c]), n) for c, p, n, _ in utiles if bonus[c] <= BONUS_MAX_MELANGE])
        if not r and par_version:
            # ni base ni mélange possible : on part de la version la mieux fournie, ramenée à la base
            cle = max(par_version, key=lambda c: par_version[c]["n"])
            r = (round(par_version[cle]["valeur"] / (1 + bonus[cle])), par_version[cle]["n"],
                 next(k for k, nom in NIVEAUX.items() if nom == par_version[cle]["niveau"]))
        if not r:
            return None
        base = {"valeur": r[0], "n": r[1], "niveau": NIVEAUX[r[2]], "fragile": True}
        note = f"médiane de {r[1]} ventes réelles toutes versions, ramenées à la version de base ({base['niveau']})"
    return {"valeur": base["valeur"], "devise": "EUR", "note": note, "source": "data/ventes/ventes.csv",
            "n": base["n"], "niveau": base["niveau"], "melange": melange, "fragile": base["fragile"], "mini": base.get("mini"), "maxi": base.get("maxi"),
            "km_median": base.get("km_median"), "versions": par_version}


def appliquer(fiches, conf, ventes=None):
    """Pose le repère calculé sur chaque fiche (None si pas assez de ventes)."""
    ventes = charger_ventes() if ventes is None else ventes
    for f in fiches:
        f["prix_repere"] = repere(f, ventes, conf) or f.get("prix_repere")
    return fiches


def valeur_repere(fiche, cle):
    """(valeur en EUR, note) du repère pour une version donnée, ou (None, None)."""
    rep = (fiche or {}).get("prix_repere")
    if not rep:
        return None, None
    v = rep.get("versions", {}).get(cle)
    if v:
        note = f"médiane de {v['n']} ventes réelles de cette version ({v['niveau']}, {_fourchette(v)})"
        return v["valeur"], note + (" · " + FRAGILE if v["fragile"] else "")
    b = next((x["bonus"] for x in fiche.get("versions", []) if x["cle"] == cle), 0.0)
    fragile = rep.get("fragile") or (b and "versions" in rep)  # écart de version estimé, pas mesuré
    return rep["valeur"] * (1 + b), rep["note"] + (" · " + FRAGILE if fragile else "")


def km_repere(fiche, cle, note):
    """Kilométrage médian des ventes derrière le repère de cette version, ou None (repère non tiré des ventes, trop peu de km)."""
    rep = (fiche or {}).get("prix_repere") or {}
    if "versions" not in rep or not note.startswith("médiane de"):
        return None
    v = rep["versions"].get(cle)
    if v:
        return v["km_median"]
    return None if rep["melange"] else rep["km_median"]


def controle(fiches, conf, ventes=None):
    """Écart estimé / réel : chaque vente utile est estimée à partir des autres ventes du modèle (une de côté).

    Renvoie la liste des écarts relatifs |estimé − réel| / réel, kilométrage pris en compte comme dans score.py.
    """
    from .score import facteur_km
    ventes = charger_ventes() if ventes is None else ventes
    ecarts = []
    for f in fiches:
        du_modele = [v for v in ventes if v["modele_id"] == f["id"]]
        for i, v in enumerate(du_modele):
            reel = None if v["atypique"] or v["date_vente"] < DEPUIS else prix_eur_gauche(v, conf)
            if not reel:
                continue
            fiche = dict(f, prix_repere=repere(f, du_modele[:i] + du_modele[i + 1:], conf))
            estime, note = valeur_repere(fiche, v["version_cle"])
            if not estime:
                continue
            km_ref = km_repere(fiche, v["version_cle"], note)
            if v.get("km") and km_ref:
                estime *= facteur_km(int(v["km"]), km_ref)
            ecarts.append(abs(estime - reel) / reel)
    return ecarts


if __name__ == "__main__":
    from .config import DEFAUT, charger_fiches
    e = controle(charger_fiches(), DEFAUT)
    print(f"{len(e)} ventes estimées à partir des autres : écart médian {median(e):.0%}, "
          f"{sum(x <= 0.15 for x in e) / len(e):.0%} à ±15 %, {sum(x <= 0.30 for x in e) / len(e):.0%} à ±30 %")
