"""Préférences de recherche de fye : un seul réglage pour la collecte et l'affichage (issue #111).

Le réglage vit dans data/preferences.json. Il se change :
- sur la page « À appeler » (panneau « Mes préférences ») : le filtre s'applique tout de suite dans le
  navigateur, et le bouton « Enregistrer pour la collecte » donne le fichier à recopier sur GitHub ;
- ou en éditant directement data/preferences.json.

Qui le lit :
- la collecte eBay (vroum_lib/ebay.py) : pays -> marchés eBay, fourchette de prix dans la recherche, puis
  écarte les annonces hors années, kilométrage ou modèles ;
- les pages du site (site/build.py, site/tableau.py) : budget maximum comme plafond, le reste comme valeurs
  de départ du filtre de la page.

Une valeur absente d'une annonce (kilométrage non donné, année inconnue) ne l'écarte jamais : on ne cache
pas une voiture faute d'information, la fiche dira ce qui manque.
"""
import json
import os

from .config import RACINE

CHEMIN = os.path.join(RACINE, "data", "preferences.json")

# Pays que la collecte sait chercher. Hors France, Royaume-Uni et Espagne, le coût rendu suit la règle « UE » de
# score.cout_rendu (pas de douane) avec le transport du pays dans transport_eur (Allemagne sourcée ; Belgique, Pays-Bas,
# Italie estimés, NON VÉRIFIÉ).
PAYS_POSSIBLES = {"FR": "France", "GB": "Royaume-Uni", "ES": "Espagne", "DE": "Allemagne", "BE": "Belgique",
                  "NL": "Pays-Bas", "IT": "Italie"}
MARCHE_EBAY = {"FR": "EBAY_FR", "GB": "EBAY_GB", "ES": "EBAY_ES", "DE": "EBAY_DE", "BE": "EBAY_BE",
               "NL": "EBAY_NL", "IT": "EBAY_IT"}

DEFAUT = {
    # Prix d'achat maximum, en euros (avant transport et taxes). Ancien plafond fixe du site (9 000 €).
    "budget_max_eur": 9000,
    "annee_min": 1975,
    "annee_max": 2006,
    "pays": ["FR", "GB", "ES", "DE", "BE", "NL", "IT"],
    # Identifiants de data/modeles.json ; liste vide = tous les modèles suivis.
    "modeles": [],
    # Kilométrage maximum ; null = sans limite.
    "km_max": None,
    # Bénéfice avant travaux minimum pour qu'une annonce reste affichée ; null = sans limite (les travaux ne
    # sont jamais déduits : règle du projet).
    "marge_min_eur": None,
}

_ENTIERS = ("budget_max_eur", "annee_min", "annee_max", "km_max", "marge_min_eur")


def valider(brut):
    """Préférences complètes et propres à partir d'un dict partiel ; ValueError sur une valeur invalide."""
    if not isinstance(brut, dict):
        raise ValueError("les préférences doivent être un objet JSON")
    inconnues = sorted(set(brut) - set(DEFAUT) - {"_aide"})
    if inconnues:
        raise ValueError(f"réglage inconnu : {', '.join(inconnues)}")
    p = json.loads(json.dumps(DEFAUT))
    for cle in _ENTIERS:
        if cle not in brut:
            continue
        v = brut[cle]
        if v in (None, ""):
            if cle in ("budget_max_eur", "annee_min", "annee_max"):
                raise ValueError(f"{cle} ne peut pas être vide")
            p[cle] = None
            continue
        try:
            p[cle] = int(round(float(v)))
        except (TypeError, ValueError):
            raise ValueError(f"{cle} doit être un nombre (lu : {v!r})")
    if p["budget_max_eur"] <= 0:
        raise ValueError("budget_max_eur doit être positif")
    if p["km_max"] is not None and p["km_max"] <= 0:
        raise ValueError("km_max doit être positif")
    if p["annee_min"] > p["annee_max"]:
        raise ValueError(f"annee_min ({p['annee_min']}) est après annee_max ({p['annee_max']})")
    if "pays" in brut:
        pays = [str(x).upper() for x in brut["pays"] or []]
        mauvais = [x for x in pays if x not in PAYS_POSSIBLES]
        if mauvais:
            raise ValueError(f"pays non pris en charge : {', '.join(mauvais)} (possibles : {', '.join(PAYS_POSSIBLES)})")
        if not pays:
            raise ValueError("choisis au moins un pays")
        p["pays"] = list(dict.fromkeys(pays))
    if "modeles" in brut:
        p["modeles"] = list(dict.fromkeys(str(x) for x in brut["modeles"] or []))
    return p


def charger(chemin=None):
    """Préférences du fichier, complétées par DEFAUT ; DEFAUT seul si le fichier n'existe pas."""
    chemin = chemin or CHEMIN
    if not os.path.exists(chemin):
        return valider({})
    with open(chemin, encoding="utf-8") as f:
        return valider(json.load(f))


def de_conf(conf):
    """Préférences portées par la configuration (charger_config les y met), sinon celles du fichier."""
    return (conf or {}).get("preferences") or charger()


def ecarts(a, prefs):
    """Raisons pour lesquelles l'annonce sort des préférences (liste vide : elle passe).

    `a` : annonce normalisée ou offre chiffrée (prix_eur, annee, pays, modele_id, km, et marge si chiffrée)."""
    r = []
    prix = a.get("prix_eur")
    if prix is not None and prix > prefs["budget_max_eur"]:
        r.append(f"prix {round(prix)} € au-dessus du budget de {prefs['budget_max_eur']} €")
    an = a.get("annee")
    if an and not prefs["annee_min"] <= an <= prefs["annee_max"]:
        r.append(f"année {an} hors de {prefs['annee_min']}-{prefs['annee_max']}")
    # Un pays que la collecte ne sait pas chercher (Portugal, Hongrie… arrivés par un relevé) n'est pas filtré :
    # l'annonce a été ajoutée à la main, on la garde.
    if a.get("pays") in PAYS_POSSIBLES and a["pays"] not in prefs["pays"]:
        r.append(f"pays {a['pays']} non retenu")
    modele = a.get("modele_id")
    if prefs["modeles"] and modele and modele not in prefs["modeles"]:
        r.append(f"modèle {modele} non retenu")
    km = a.get("km")
    if km and prefs["km_max"] is not None and km > prefs["km_max"]:
        r.append(f"{km} km au-dessus de {prefs['km_max']} km")
    marge = a.get("marge")
    if marge is not None and prefs["marge_min_eur"] is not None and marge < prefs["marge_min_eur"]:
        r.append(f"bénéfice avant travaux {marge} € sous {prefs['marge_min_eur']} €")
    return r


def marches_ebay(prefs):
    """Marchés eBay à interroger pour les pays retenus, dans l'ordre des préférences."""
    return [MARCHE_EBAY[p] for p in prefs["pays"]]
