"""Données de l'accueil du tableau de bord (issue #55), calculées une seule fois ici.

- meilleure_offre : l'annonce qui colle le mieux à `profil_cible` (vroum_lib/config.py) ;
- meilleur_acheteur : la demande d'acheteur la plus compatible avec une annonce trouvée ;
- prix_par_modele : prix d'achat et revente estimée, par modèle (graphique).

Le nombre de voitures par étape dépend du suivi saisi dans le navigateur : il est compté dans
site/gestion.js (Gestion.parEtape), pas ici.
"""
from statistics import median

from . import ventes


def ecarts_profil(o, profil):
    """Critères de `profil_cible` que l'offre ne remplit pas (liste vide : elle passe)."""
    ecarts = []
    if o["marge"] < profil["marge_min_eur"]:
        ecarts.append(f"bénéfice avant travaux {o['marge']} € < {profil['marge_min_eur']} €")
    if (o.get("travaux") or 0) > profil["reserve_travaux_max_eur"]:
        ecarts.append(f"réserve de travaux {o['travaux']} € > {profil['reserve_travaux_max_eur']} €")
    if o.get("risque") is None:
        ecarts.append("risque non évalué")
    elif o["risque"] > profil["risque_max"]:
        ecarts.append(f"risque {o['risque']}/100 > {profil['risque_max']}")
    if ventes.FRAGILE in (o.get("source") or ""):
        # Règle du projet : un repère fragile ne suffit jamais à recommander une voiture.
        ecarts.append("revente sur un repère fragile")
    return ecarts


def meilleure_offre(offres, profil):
    """{"offre", "passe", "ecarts", "n_passent"} ou None sans offre.

    Parmi les offres qui passent le profil : le plus gros bénéfice avant travaux (les travaux ne sont
    jamais déduits d'office), puis la plus petite réserve de travaux, puis le risque le plus bas. Si
    aucune ne passe : la plus proche (le moins de critères manqués, puis le même ordre), avec les
    critères manqués pour ne pas la survendre. Un risque inconnu compte comme le pire (100)."""
    if not offres:
        return None
    notees = [(ecarts_profil(o, profil), o) for o in offres]
    n_passent = sum(1 for e, _ in notees if not e)
    e, o = min(notees, key=lambda x: (len(x[0]), -x[1]["marge"], x[1].get("travaux") or 0, x[1].get("risque", 100)))
    return {"offre": o, "passe": not e, "ecarts": e, "n_passent": n_passent}


def meilleur_acheteur(paires):
    """La demande la plus compatible parmi des paires (demande, correspondance), ou None sans paire.

    Une correspondance vient de site/acheteurs.correspondances (même modèle, années compatibles).
    Ordre : budget chiffrable avant budget inconnu, dans le budget, tient aussi avec la réserve de
    travaux, plus grande marge de budget (écart) ; à égalité, la demande la plus récente."""
    if not paires:
        return None
    def cle(p):
        d, c = p
        chiffre = c.get("ecart") is not None
        return (chiffre, c["dans_budget"], c["tient_avec_travaux"], c["ecart"] if chiffre else 0, d.get("date") or "")
    d, c = max(paires, key=cle)
    return {"demande": d, "correspondance": c}


def prix_par_modele(offres, mini=1):
    """Par modèle : nombre d'annonces, prix d'achat, coût rendu en France et revente estimée (médianes, euros),
    triés par écart revente − coût rendu décroissant (les modèles les plus rentables d'abord)."""
    groupes = {}
    for o in offres:
        groupes.setdefault(o["modele"], []).append(o)
    res = []
    for modele, L in groupes.items():
        if len(L) < mini:
            continue
        achat = round(median(o["prix_eur"] for o in L))
        cout = round(median(o["cout"] for o in L))
        revente = round(median(o["revente"] for o in L))
        res.append({"modele": modele, "n": len(L), "achat": achat, "cout": cout, "revente": revente, "ecart": revente - cout})
    res.sort(key=lambda r: (-r["ecart"], r["modele"]))
    return res
