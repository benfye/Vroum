"""Ventes aux enchères (issue #180) : lots à venir, chiffrés comme les annonces, plus le plafond d'enchère.

Un lot (site/encheres.jsonl) a les champs d'une annonce du site sans `prix`, plus :
    date        jour de la vente (AAAA-MM-JJ) ; date_fin si la vente dure plusieurs jours
    estimation  [basse, haute] de la maison de ventes, dans la devise du lot, ou null
    enchere     enchère en cours (ventes en ligne), ou null

Le prix chiffré est l'enchère en cours, sinon l'estimation basse, sinon l'estimation haute ; sans aucun
de ces chiffres, le lot est chiffré à son plafond. Le plafond est le prix maximum de la page « À appeler »
(priorite.prix_max) : la plus forte adjudication dont le bénéfice couvre encore la réserve de travaux,
prime acheteur, transport et taxes compris. Aucun chiffre défini ici.
"""
import math
from datetime import date

from . import offres, priorite, score

def _jour(texte, nom):
    try:
        return date.fromisoformat(str(texte))
    except ValueError:
        raise offres.AnnonceEcartee(f"{nom} illisible ({texte!r}) : attendu AAAA-MM-JJ") from None


def evaluer_lot(lot, fiches, conf, aujourdhui=None):
    """Chiffre un lot à venir : l'offre de offres.evaluer, plus les champs propres aux enchères.

    Lève AnnonceEcartee si la vente est passée ou si le lot n'est pas chiffrable.
    """
    if not isinstance(lot, dict):
        raise offres.AnnonceEcartee("lot illisible : attendu un objet JSON")
    aujourdhui = aujourdhui or date.today()
    debut = _jour(lot.get("date"), "date de vente")
    fin = _jour(lot["date_fin"], "date de fin") if lot.get("date_fin") else debut
    if fin < aujourdhui:
        raise offres.AnnonceEcartee(f"vente terminée le {fin.isoformat()}")
    est = lot.get("estimation")
    if est is not None and not (isinstance(est, list) and len(est) == 2 and all(isinstance(x, (int, float)) and x > 0 for x in est) and est[0] <= est[1]):
        raise offres.AnnonceEcartee(f"estimation illisible ({est!r}) : attendu [basse, haute]")
    lot = {k: v for k, v in lot.items() if k != "prix"}
    maxi = priorite.prix_max(lot, fiches, conf)
    candidats = [("enchere", lot.get("enchere"))] + ([("estimation", est[0]), ("estimation", est[1])] if est else [])
    o = base = None
    for nature, prix in candidats:
        if prix:
            try:
                o, base = offres.evaluer(dict(lot, prix=prix), fiches, conf), nature
                break
            except offres.AnnonceEcartee as err:
                if "trop bas" not in str(err):
                    raise
    if o is None:
        # Ni enchère ni estimation chiffrable : le lot est montré à son plafond (ou au prix plancher s'il n'en a pas),
        # pour donner la revente et les frais ; l'erreur de offres.evaluer (modèle inconnu…) remonte telle quelle.
        prix = maxi or math.ceil(conf["prix_min_eur"] / score.en_eur(1, lot["devise"], conf))
        o, base = offres.evaluer(dict(lot, prix=prix), fiches, conf), "plafond" if maxi else None
    prime = score.prime_encheres(lot["url"], 1, conf)
    o.update(date=debut.isoformat(), date_fin=fin.isoformat(), jours=(debut - aujourdhui).days,
             maison=prime["nom"] if prime else None, estimation=est, enchere=lot.get("enchere"), base=base,
             plafond=maxi, plafond_eur=round(score.en_eur(maxi, lot["devise"], conf)) if maxi else None,
             note=str(lot.get("note") or ""))
    return o


def evaluer_tous(lots, fiches, conf, budget, aujourdhui=None, hors_budget=None):
    """(lots chiffrés triés par date puis bénéfice, lots écartés avec leur raison).

    Un lot dont le prix chiffré (enchère ou estimation basse) dépasse `budget` € est écarté ; si une liste
    `hors_budget` est donnée, il y est rangé (chiffré, trié comme les autres) au lieu d'être écarté.
    """
    out, ecartes, vus = [], [], set()
    for lot in lots:
        titre = str(lot.get("titre") or "?") if isinstance(lot, dict) else "?"
        try:
            o = evaluer_lot(lot, fiches, conf, aujourdhui)
        except offres.AnnonceEcartee as err:
            ecartes.append((titre, str(err)))
            continue
        except Exception as err:  # dernier filet : la page se génère quand même
            ecartes.append((titre, f"erreur imprévue ({type(err).__name__} : {err})"))
            continue
        if o["id"] in vus:
            ecartes.append((titre, f"doublon du lot {o['id']}"))
            continue
        vus.add(o["id"])
        if o["base"] in ("enchere", "estimation") and o["prix_eur"] > budget:
            if hors_budget is None:
                ecartes.append((titre, f"{o['prix_eur']} € au-dessus du budget de {budget} €"))
            else:
                hors_budget.append(o)
            continue
        out.append(o)
    cle = lambda o: (o["date"], -(o["plafond_eur"] or 0), -o["marge"])
    out.sort(key=cle)
    if hors_budget is not None:
        hors_budget.sort(key=cle)
    return out, ecartes
