"""Tableau de bord : ordre de traitement des annonces, prix d'achat maximum, écarts entre deux relevés.

Aucun calcul de coût ni de revente ici : tout part d'une offre déjà chiffrée par `offres.evaluer`.
Ce module ajoute seulement les règles du classement, nommées ci-dessous. Ce sont des hypothèses de
travail (10/12/2026), à ajuster quand des achats réels diront ce qui prédit une bonne affaire.
"""
from . import offres

# Barème de la priorité, sur 100.
POINTS_MARGE = 50       # bénéfice après réserve de travaux, rapporté au coût rendu
MARGE_PLEINE = 0.25     # 25 % du coût rendu = tous les points de marge
POINTS_CONFIANCE = 15   # la revente vient d'un repère sourcé, pas d'une estimation
POINTS_RISQUE = 25      # capital entamé par chaque alerte de l'annonce
PENALITE = {"-": 4, "!": 6}  # un défaut connu coûte moins qu'une information manquante
POINTS_FRAICHEUR = 10   # nouvelle annonce ou baisse de prix : à voir avant les autres
MAX_EN_AVANT = 5        # nombre d'annonces mises en avant
RABAIS_REALISTE = 0.15  # au-delà, le rabais à obtenir est signalé comme peu réaliste

PAS_REVUE = "Pas revue au dernier relevé : vérifier que l'annonce existe encore"


def _eur(x):
    return ("−" if x < 0 else "+") + f"{abs(round(x)):,}".replace(",", " ") + " €"


def revente_estimee(o):
    """Vrai si le prix de revente est une estimation, sans repère chiffré vérifiable."""
    return "estimation" in (o.get("source") or "").lower()


def risques(o):
    """Alertes de l'offre : [(signe, texte)], sans la ligne de prix (toujours la première)."""
    return [(s, t) for s, t in o.get("raisons", [])[1:] if s in PENALITE]


def priorite(o, nouvelle=False, baisse=False):
    """Note de priorité d'une offre chiffrée : {"total": 0 à 100, "parts": [(libellé, points, maximum, pourquoi)]}."""
    ratio = o["net"] / o["cout"] if o.get("cout") else 0
    p_marge = round(POINTS_MARGE * min(max(ratio / MARGE_PLEINE, 0), 1))
    pourquoi = f"{_eur(o['net'])} après la réserve de travaux, soit {round(ratio * 100)} % du coût rendu"
    if o["net"] < 0:
        pourquoi += " : le bénéfice ne couvre pas la réserve"
    estime = revente_estimee(o)
    p_conf = 0 if estime else POINTS_CONFIANCE
    R = risques(o)
    p_risque = max(POINTS_RISQUE - sum(PENALITE[s] for s, _ in R), 0)
    p_frais = POINTS_FRAICHEUR if (nouvelle or baisse) else 0
    parts = [
        ("Bénéfice après réserve", p_marge, POINTS_MARGE, pourquoi),
        ("Confiance dans la revente", p_conf, POINTS_CONFIANCE,
         "prix de revente estimé, sans repère chiffré" if estime else "prix de revente appuyé sur un repère sourcé"),
        ("Risque", p_risque, POINTS_RISQUE,
         f"{len(R)} alerte{'s' if len(R) > 1 else ''} dans l'annonce" if R else "aucune alerte dans l'annonce"),
        ("Fraîcheur", p_frais, POINTS_FRAICHEUR,
         "prix en baisse" if baisse else "nouvelle annonce" if nouvelle else "déjà vue au relevé précédent"),
    ]
    return {"total": sum(p[1] for p in parts), "parts": parts}


def classer(offres_chiffrees, ecarts=None):
    """Ajoute `priorite` à chaque offre et renvoie (à traiter d'abord, les autres), triées par priorité.

    Une offre sans bénéfice avant travaux (marge < 0) n'est jamais mise en avant, quelle que soit sa note.
    Chaque offre mise en avant porte `palier` : "appeler" (le bénéfice couvre la réserve de travaux) ou
    "si-saine" (rentable seulement si elle n'a pas besoin de travaux) ; les premières passent toujours devant.
    `ecarts` : résultat de `changements` (facultatif).
    """
    ecarts = ecarts or {}
    nouvelles = set(ecarts.get("nouvelles", []))
    baisses = {b["id"] for b in ecarts.get("baisses", [])}
    disparues = set(ecarts.get("disparues", []))
    out, vus = [], set()
    for o in offres_chiffrees:
        if o["id"] in vus:  # même annonce deux fois dans le relevé : la première suffit
            continue
        vus.add(o["id"])
        o = dict(o)
        if o["id"] in disparues and (("!", PAS_REVUE) not in [tuple(r) for r in o["raisons"]]):
            o["raisons"] = list(o["raisons"]) + [("!", PAS_REVUE)]
        o["priorite"] = priorite(o, o["id"] in nouvelles, o["id"] in baisses)
        out.append(o)
    out.sort(key=lambda o: (-o["priorite"]["total"], -o["net"], o["id"]))
    # D'abord celles dont le bénéfice couvre la réserve de travaux, puis celles qui ne sont rentables que saines.
    devant = ([o for o in out if o["net"] >= 0] + [o for o in out if o["net"] < 0 <= o["marge"]])[:MAX_EN_AVANT]
    for o in devant:
        o["palier"] = "appeler" if o["net"] >= 0 else "si-saine"
    ids = {o["id"] for o in devant}
    return devant, [o for o in out if o["id"] not in ids]


def prix_max(a, fiches, conf, objectif_net=0):
    """Prix d'achat le plus haut (devise de l'annonce, arrondi à la dizaine inférieure) qui laisse
    un bénéfice après réserve de travaux d'au moins `objectif_net` euros. None si aucun prix ne le permet.

    Recalcule l'offre entière à chaque essai : taxes et frais qui dépendent du prix suivent.
    """
    def net(prix):
        return offres.evaluer(dict(a, prix=prix), fiches, conf)["net"]

    # Plus petit prix que le chiffrage accepte (en dessous de `prix_min_eur`, l'annonce est écartée).
    taux = conf["taux_change"].get(str(a.get("devise") or "EUR").upper())
    if not taux:
        return None
    bas = int(conf.get("prix_min_eur", 0) / taux) + 1
    try:
        if net(bas) < objectif_net:
            return None
    except offres.AnnonceEcartee:
        return None
    prix = a.get("prix")
    haut = max(prix if isinstance(prix, (int, float)) and prix == prix else bas, bas)
    while net(haut) >= objectif_net:
        bas, haut = haut, haut * 2
        if haut > 10 ** 7:
            return None
    for _ in range(40):
        milieu = (bas + haut) / 2
        if net(milieu) >= objectif_net:
            bas = milieu
        else:
            haut = milieu
    return int(bas // 10 * 10)


def changements(avant, apres):
    """Écarts entre deux relevés (listes de {id, prix, devise}).

    Renvoie {"nouvelles": [id], "disparues": [id], "baisses": [{id, avant, apres}], "hausses": [...]}.
    Un prix n'est comparé que dans la même devise (casse ignorée) ; un id en double compte une fois. « Disparue » veut dire : absente du second relevé.
    """
    devise = lambda x: (x.get("devise") or "").upper()
    A = {a["id"]: a for a in avant}
    B = {b["id"]: b for b in apres}
    out = {"nouvelles": [i for i in B if i not in A], "disparues": [i for i in A if i not in B], "baisses": [], "hausses": []}
    for i, b in B.items():
        a = A.get(i)
        if not a or devise(a) != devise(b) or not a.get("prix") or not b.get("prix"):
            continue
        if b["prix"] < a["prix"]:
            out["baisses"].append({"id": i, "avant": a["prix"], "apres": b["prix"]})
        elif b["prix"] > a["prix"]:
            out["hausses"].append({"id": i, "avant": a["prix"], "apres": b["prix"]})
    return out
