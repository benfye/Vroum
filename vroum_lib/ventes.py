"""Repères de revente calés sur des ventes réelles (data/ventes/ventes.csv).

Une ligne du fichier = une vente conclue (enchère adjugée ou annonce marquée vendue), avec sa source et sa date.
Le repère d'un modèle est la médiane de ces ventes, en euros, ramenées à une conduite à gauche.
"""
import csv
import os
from datetime import date
from statistics import median, quantiles

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FICHIER = os.path.join(RACINE, "data", "ventes", "ventes.csv")

VENTES_MIN = 3          # en dessous, pas de repère : on préfère « pas assez de données » à un chiffre fragile
ANNEES_UTILES = 3       # ventes de l'année en cours et des 3 précédentes ; les plus anciennes restent au fichier, hors calcul
VENTES_SOLIDES = 5      # en dessous, ou avec des ventes britanniques ou des versions mélangées : repère « fragile »
BONUS_MAX_MELANGE = 1.0  # versions trop éloignées de la base (M3, Evolution, 500 E) jamais mélangées à la base
NIVEAUX = {1: "France", 2: "Europe, conduite à gauche", 3: "dont Royaume-Uni"}


CONDUITES = ("gauche", "droite", "inconnue")
FRAIS = ("inclus", "hors", "inconnu")
TYPES = ("enchere", "annonce_vendue")


def depuis(aujourdhui=None):
    """Première année prise en compte (fenêtre glissante)."""
    return str((aujourdhui or date.today()).year - ANNEES_UTILES)


def lire_vente(v, numero):
    """Contrôle et convertit une ligne du fichier ; ValueError avec le numéro de ligne si elle est mal saisie."""
    def erreur(champ, attendu):
        return ValueError(f"data/ventes/ventes.csv ligne {numero} : {champ} = {v.get(champ)!r}, attendu {attendu}")
    for champ, valeurs in (("conduite", CONDUITES), ("frais", FRAIS), ("type", TYPES), ("atypique", ("oui", "non")),
                           ("verifie", ("page", "extrait"))):
        if v.get(champ) not in valeurs:
            raise erreur(champ, " ou ".join(valeurs))
    if not (v["devise"].isalpha() and v["devise"].isupper() and len(v["devise"]) == 3):
        raise erreur("devise", "un code à 3 lettres majuscules (EUR, GBP)")
    if not (v["pays"].isalpha() and v["pays"].isupper() and len(v["pays"]) == 2):
        raise erreur("pays", "un code à 2 lettres majuscules (FR, GB)")
    d = v["date_vente"]
    if not (len(d) in (4, 7, 10) and d[:4].isdigit() and d.replace("-", "").isdigit() and d <= date.today().isoformat()):
        raise erreur("date_vente", "AAAA, AAAA-MM ou AAAA-MM-JJ, pas dans le futur")
    try:
        v["prix"] = float(v["prix"])
        v["km"] = int(v["km"]) if v.get("km") else None
    except ValueError:
        raise erreur("prix ou km", "un nombre sans espace ni unité") from None
    if v["prix"] <= 0:
        raise erreur("prix", "un nombre positif")
    if not v["url"].startswith("http") and v["maison"] != "vente directe":
        raise erreur("url", "une adresse http(s), sauf maison = « vente directe »")
    v["atypique"] = v["atypique"] == "oui"
    return v


def charger_ventes(chemin=FICHIER):
    if not os.path.exists(chemin):
        return []
    with open(chemin, encoding="utf-8", newline="") as f:
        return [lire_vente(v, i) for i, v in enumerate(csv.DictReader(f), start=2)]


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


def repere(fiche, ventes, conf, aujourdhui=None):
    """Repère d'une fiche : {"valeur", "devise", "note", "source", "n", "niveau", "melange", "versions"} ou None.

    "melange" est vrai quand la version de base n'a pas assez de ventes à elle seule et que le repère vient
    de toutes les versions ramenées à la base par leur écart de version (moins fiable).
    """
    bonus = {"base": 0.0, **{v["cle"]: v["bonus"] for v in fiche.get("versions", [])}}
    utiles, debut = [], depuis(aujourdhui)
    for v in ventes:
        if v["modele_id"] != fiche["id"] or v["atypique"] or v["date_vente"] < debut or v["version_cle"] not in bonus:
            continue
        prix = prix_eur_gauche(v, conf)
        if prix:
            utiles.append((v["version_cle"], prix, _niveau(v), v.get("km")))
    par_version, rares = {}, {}
    for cle in bonus:
        r = _mediane_par_niveau([(p, n) for c, p, n, _ in utiles if c == cle])
        if r:
            retenues = [(p, k) for c, p, n, k in utiles if c == cle and n <= r[2]]
            kms = [k for _, k in retenues if k]
            par_version[cle] = {"valeur": r[0], "n": r[1], "niveau": NIVEAUX[r[2]], "fragile": _fragile(r[1], r[2]),
                                "mini": round(min(p for p, _ in retenues)), "maxi": round(max(p for p, _ in retenues)),
                                "km_median": round(median(kms)) if len(kms) >= 3 else None}
        elif cle != "base" and any(c == cle for c, *_ in utiles):
            # 1 ou 2 ventes de cette version : plus sûr qu'un écart de version estimé, mais toujours fragile
            propres = [(p, n) for c, p, n, _ in utiles if c == cle]
            rares[cle] = {"valeur": round(median(p for p, _ in propres)), "n": len(propres),
                          "niveau": NIVEAUX[max(n for _, n in propres)], "fragile": True,
                          "mini": round(min(p for p, _ in propres)), "maxi": round(max(p for p, _ in propres)), "km_median": None}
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
        if not r and rares:
            cle = max(rares, key=lambda c: rares[c]["n"])
            r = (round(rares[cle]["valeur"] / (1 + bonus[cle])), rares[cle]["n"],
                 next(k for k, nom in NIVEAUX.items() if nom == rares[cle]["niveau"]))
        if not r:
            return None
        base = {"valeur": r[0], "n": r[1], "niveau": NIVEAUX[r[2]], "fragile": True}
        note = f"médiane de {r[1]} vente{'s' if r[1] > 1 else ''} réelle{'s' if r[1] > 1 else ''} toutes versions, ramenées à la version de base ({base['niveau']})"
    return {"valeur": base["valeur"], "devise": "EUR", "note": note, "source": "data/ventes/ventes.csv",
            "n": base["n"], "niveau": base["niveau"], "melange": melange, "fragile": base["fragile"], "mini": base.get("mini"), "maxi": base.get("maxi"),
            "km_median": base.get("km_median"), "versions": {**rares, **par_version}}


def marche_modele(modele_id, ventes, conf, version="base", aujourdhui=None):
    """Ventes conclues d'un modèle, pour la fiche du site (audit du 11/12/2026, points 7 et 8, issue #165).

    Renvoie None sans vente, sinon {"n", "mini", "maxi", "etats", "points"} :
    - seulement la version de l'annonce (règle « comparables propres » : une 190 2.5-16 Evolution ou une M3 ne se
      comparent pas à la version normale), prix en euros ramenés à la conduite à gauche (prix_eur_gauche), ventes
      atypiques exclues, même fenêtre de dates que le repère ;
    - "etats" : prix selon l'état, lus sur la répartition des ventes réelles et non sur un coefficient inventé :
      à restaurer = premier quartile, moyen = médiane, bon = troisième quartile ; None sous VENTES_SOLIDES ventes ;
    - "points" : [date, prix, pays] triés par date, pour la courbe.
    """
    debut = depuis(aujourdhui)
    points = []
    for v in ventes:
        if v["modele_id"] != modele_id or v["version_cle"] != (version or "base") or v["atypique"] or v["date_vente"] < debut:
            continue
        prix = prix_eur_gauche(v, conf)
        if prix:
            points.append([v["date_vente"], round(prix), v["pays"]])
    if not points:
        return None
    points.sort()
    prix = [p for _, p, _ in points]
    etats = None
    if len(prix) >= VENTES_SOLIDES:
        q1, q2, q3 = quantiles(prix, n=4, method="inclusive")
        etats = {"a_restaurer": round(q1), "moyen": round(q2), "bon": round(q3)}
    return {"n": len(prix), "mini": min(prix), "maxi": max(prix), "etats": etats, "points": points}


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
        if v["n"] == 1:
            note = f"médiane de 1 seule vente réelle de cette version ({v['niveau']})"
        else:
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


def controle(fiches, conf, ventes=None, niveau_max=3, aujourdhui=None):
    """Écart estimé / réel : chaque vente utile est mise de côté et estimée à partir des autres ventes du modèle.

    L'estimation est celle que voit l'utilisateur (`score.repere`, kilométrage compris). `niveau_max` = 2 ne garde
    que les ventes à conduite à gauche en France et en Europe. Renvoie les écarts relatifs signés (estimé − réel) / réel.
    """
    from . import score
    ventes = charger_ventes() if ventes is None else ventes
    ecarts = []
    for f in fiches:
        du_modele = [v for v in ventes if v["modele_id"] == f["id"]]
        for i, v in enumerate(du_modele):
            if v["atypique"] or v["date_vente"] < depuis(aujourdhui) or _niveau(v) > niveau_max:
                continue
            reel = prix_eur_gauche(v, conf)
            if not reel:
                continue
            fiche = dict(f, prix_repere=repere(f, du_modele[:i] + du_modele[i + 1:], conf, aujourdhui))
            cle = None if v["version_cle"] == "base" else v["version_cle"]
            estime, note = score.repere(fiche, cle, conf)
            if not estime:
                continue
            km_ref = km_repere(fiche, v["version_cle"], note)
            if v.get("km") and km_ref:
                estime *= score.facteur_km(v["km"], km_ref)
            ecarts.append((estime - reel) / reel)
    return ecarts


def resume(ecarts):
    a = [abs(x) for x in ecarts]
    return (f"{len(a)} ventes · écart médian {median(a):.0%} · biais médian {median(ecarts):+.0%} · "
            f"{sum(x <= 0.15 for x in a) / len(a):.0%} à ±15 % · {sum(x <= 0.30 for x in a) / len(a):.0%} à ±30 %")


def tableau(fiches, conf, ventes=None):
    """Tableau Markdown de ce que l'outil utilise comme revente, par fiche et par version (data/ventes/README.md)."""
    from . import score
    ventes = charger_ventes() if ventes is None else ventes
    eur = lambda x: f"{round(x):,} €".replace(",", " ")  # noqa: E731
    lignes = ["| Modèle | Version | Revente utilisée | D'où vient le chiffre | Ventes au fichier (dont France) |", "|---|---|---|---|---|"]
    for f in fiches:
        if f["id"] == "autre":
            continue
        for cle in [None] + [v["cle"] for v in f.get("versions", [])]:
            valeur, note = score.repere(f, cle, conf)
            du = [v for v in ventes if v["modele_id"] == f["id"] and v["version_cle"] == (cle or "base")]
            if not valeur:
                origine = "aucun repère : pas assez de ventes"
            elif not note.startswith("médiane de"):
                origine = "prix français relevé à la main (`repere_fr`)"
            else:
                origine = note.replace(" · " + FRAGILE, "") + (" · **fragile**" if FRAGILE in note else " · solide")
            lignes.append(f"| {f['nom'] if cle is None else ''} | {cle or 'base'} | {eur(valeur) if valeur else '–'} | {origine} | "
                          f"{len(du)} ({sum(v['pays'] == 'FR' for v in du)}) |")
    return "\n".join(lignes)


COLONNES_PHOTO = ("date", "modele_id", "version_cle", "repere_eur", "origine", "ventes", "ventes_france")
DOSSIER_PHOTOS = os.path.join(os.path.dirname(FICHIER), "reperes")


def photo(fiches, conf, ventes=None, jour=None):
    """Repères de revente du jour, une ligne par fiche et version : de quoi suivre leur évolution d'un relevé à l'autre."""
    from . import score
    ventes = charger_ventes() if ventes is None else ventes
    jour = (jour or date.today()).isoformat()
    lignes = []
    for f in fiches:
        if f["id"] == "autre":
            continue
        for cle in [None] + [v["cle"] for v in f.get("versions", [])]:
            valeur, note = score.repere(f, cle, conf)
            du = [v for v in ventes if v["modele_id"] == f["id"] and v["version_cle"] == (cle or "base")]
            origine = ("aucun" if not valeur else "estimation" if not note.startswith("médiane de")
                       else "ventes-fragile" if FRAGILE in note else "ventes")
            lignes.append(dict(date=jour, modele_id=f["id"], version_cle=cle or "base", repere_eur=round(valeur) if valeur else "",
                               origine=origine, ventes=len(du), ventes_france=sum(v["pays"] == "FR" for v in du)))
    return lignes


def ecrire_photo(lignes, dossier=DOSSIER_PHOTOS):
    os.makedirs(dossier, exist_ok=True)
    chemin = os.path.join(dossier, lignes[0]["date"] + ".csv")
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES_PHOTO)
        w.writeheader()
        w.writerows(lignes)
    return chemin


def lire_photo(chemin):
    with open(chemin, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def evolution(avant, apres):
    """Repères qui ont bougé entre deux photos : (modele_id, version, avant, après, écart en %, origine après)."""
    cle = lambda l: (l["modele_id"], l["version_cle"])  # noqa: E731
    a = {cle(l): l for l in avant}
    res = []
    for l in apres:
        b = a.get(cle(l))
        if not b or not b["repere_eur"] or not l["repere_eur"]:
            continue
        x, y = int(b["repere_eur"]), int(l["repere_eur"])
        if x != y:
            res.append((*cle(l), x, y, round((y - x) / x * 100, 1), l["origine"]))
    return sorted(res, key=lambda r: -abs(r[4]))


def tendance(fiches, conf, ventes=None):
    """Médiane par année des ventes réelles de chaque fiche (version de base seulement, hors atypiques : les versions mélangées fausseraient la tendance), en euros à gauche.
    Une année ne compte qu'avec VENTES_MIN ventes ou plus : la tendance vient des ventes, pas des photos."""
    ventes = charger_ventes() if ventes is None else ventes
    res = {}
    for f in fiches:
        par_an = {}
        for v in ventes:
            if v["modele_id"] != f["id"] or v["atypique"] or v["version_cle"] != "base":
                continue
            p = prix_eur_gauche(v, conf)
            if p:
                par_an.setdefault(v["date_vente"][:4], []).append(p)
        an = {a: (round(median(p)), len(p)) for a, p in sorted(par_an.items()) if len(p) >= VENTES_MIN}
        if len(an) >= 2:
            res[f["id"]] = an
    return res


if __name__ == "__main__":
    import sys
    from .config import DEFAUT, charger_fiches
    F = charger_fiches()
    if "--tableau" in sys.argv:
        print(tableau(F, DEFAUT))
        sys.exit()
    if "--photo" in sys.argv:  # photo datée des repères, à faire à chaque relevé de ventes
        print(ecrire_photo(photo(F, DEFAUT)))
        sys.exit()
    if "--evolution" in sys.argv:  # entre les deux dernières photos
        P = sorted(os.listdir(DOSSIER_PHOTOS))
        if len(P) < 2:
            print("Une seule photo pour l'instant : relance --photo au prochain relevé.")
        for m, c, x, y, pct, o in evolution(lire_photo(os.path.join(DOSSIER_PHOTOS, P[-2])), lire_photo(os.path.join(DOSSIER_PHOTOS, P[-1]))) if len(P) >= 2 else []:
            print(f"{m} {c} : {x} → {y} € ({pct:+g} %, {o})")
        sys.exit()
    if "--tendance" in sys.argv:
        for m, an in tendance(F, DEFAUT).items():
            print(m, " · ".join(f"{a} : {p} € ({n} ventes)" for a, (p, n) in an.items()))
        sys.exit()
    print("Toutes les ventes utiles :", resume(controle(F, DEFAUT)))
    print("France et Europe à gauche :", resume(controle(F, DEFAUT, niveau_max=2)))
