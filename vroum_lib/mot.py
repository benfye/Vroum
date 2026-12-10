"""Historique MOT (contrôle technique britannique) via l'API officielle DVSA.

Inscription gratuite : https://documentation.history.mot.api.gov.uk/mot-history-api/register
Les identifiants (URL du jeton, client_id, client_secret, clé API) arrivent par e-mail.
"""
import json
import re
from datetime import date
import urllib.parse
import urllib.request

from .extract import MILES_KM, normaliser

API = "https://history.mot.api.gov.uk/v1/trade/vehicles/registration/"
SCOPE = "https://tapi.dvsa.gov.uk/.default"


class ErreurMOT(Exception):
    pass


def _jeton(d):
    if not all(d.get(k) for k in ("token_url", "client_id", "client_secret", "api_key")):
        raise ErreurMOT("Identifiants DVSA absents : remplis la section dvsa de config.json")
    data = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": d["client_id"],
                                   "client_secret": d["client_secret"], "scope": SCOPE}).encode()
    req = urllib.request.Request(d["token_url"], data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())["access_token"]


def historique(immat, conf):
    d = conf["dvsa"]
    tok = _jeton(d)
    immat = re.sub(r"\s", "", immat).upper()
    req = urllib.request.Request(API + urllib.parse.quote(immat),
                                 headers={"Authorization": "Bearer " + tok, "X-API-Key": d["api_key"], "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise ErreurMOT(f"HTTP {e.code} : {e.read().decode()[:300]}")


MOTS_ROUILLE = re.compile(r"corro|rust|perforat", re.I)
# Corrosion banale sur une voiture de 30 ans (freins, échappement) : elle ne dit rien de la caisse.
ROUILLE_PERIPHERIQUE = re.compile(r"brake (pipe|hose|disc|drum|line)|exhaust|silencer|coil spring|anti-?roll|shock absorber|number plate", re.I)
MOTS_FUITE = re.compile(r"oil leak|leaking oil|fluid leak", re.I)
GRAVES = ("FAIL", "MAJOR", "DANGEROUS", "PRS")
AGE_DISPENSE_MOT = 40  # ans ; source : https://www.gov.uk/historic-vehicles/vehicles-exempt-from-mot (lu le 10/12/2026)
MARQUES_ALIAS = {"vw": "volkswagen", "mercedes-benz": "mercedes", "merc": "mercedes", "alfa": "alfa romeo"}


def _date(texte):
    """« 2013.11.03 09:33:08 » ou « 2021-05-01T10:00:00Z » -> date, sinon None."""
    m = re.match(r"(\d{4})[.-](\d{2})[.-](\d{2})", texte or "")
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None
    except ValueError:
        return None


def _defauts(test):
    return test.get("defects") or test.get("rfrAndComments") or []


def _km(valeur, unite):
    return int(valeur * (MILES_KM if (unite or "mi").lower().startswith("mi") else 1))


def _fr(n):
    return f"{n:,}".replace(",", " ")


def _reculs(releves):
    """Classe chaque baisse de kilométrage : erreur de saisie, tour de compteur ou vrai recul.

    releves : liste de (jour, km, valeur brute, unité). Renvoie des tuples (type, i) où i est l'indice du relevé le plus haut.
    """
    trouves = []
    for i in range(len(releves) - 1):
        (d1, k1, v1, _), (d2, k2, v2, _) = releves[i], releves[i + 1]
        if k2 + 1000 >= k1:
            continue
        # Un seul relevé aberrant, entouré de relevés cohérents : faute de frappe du contrôleur.
        creux = i + 2 < len(releves) and releves[i + 2][1] >= k1
        pic = False
        if i >= 1 and k2 >= releves[i - 1][1]:
            j0, j1 = _date(releves[i - 1][0]), _date(d1)
            ans = max((j1 - j0).days / 365.25, 0.25) if j0 and j1 else 1
            pic = (k1 - releves[i - 1][1]) / ans > 60000  # plus de 60 000 km par an : invraisemblable
        if creux or pic:
            trouves.append(("saisie", i))
        elif 85000 <= v1 <= 99999 and v2 < 20000:
            trouves.append(("tour", i))
        else:
            trouves.append(("recul", i))
    return trouves


def analyser_historique(data, annonce=None, aujourdhui=None):
    """Analyse un historique MOT et le croise avec l'annonce : chaque alerte dit pourquoi et cite ses relevés."""
    aujourdhui = aujourdhui or date.today()
    tests = sorted(data.get("motTests") or [], key=lambda t: t.get("completedDate", ""))
    alertes, resume = [], []
    releves, illisibles = [], 0
    for t in tests:
        v = t.get("odometerValue")
        if v and str(v).isdigit() and (t.get("odometerResultType") or "READ") == "READ":
            releves.append((t.get("completedDate", "")[:10], _km(int(v), t.get("odometerUnit")), int(v), (t.get("odometerUnit") or "mi").lower()))
        elif (t.get("odometerResultType") or "READ") != "READ":
            illisibles += 1

    # --- Compteur
    for genre, i in _reculs(releves):
        (d1, k1, _, _), (d2, k2, _, _) = releves[i], releves[i + 1]
        if genre == "saisie":
            alertes.append({"code": "mot-km-saisie", "gravite": "faible", "poids": 5,
                            "message": f"Un relevé isolé ne colle pas aux autres ({_fr(k1)} km le {d1}, {_fr(k2)} km le {d2}) : probable faute de frappe du contrôleur, à faire confirmer par les factures"})
        elif genre == "tour":
            alertes.append({"code": "mot-km-tour-compteur", "gravite": "fort", "poids": 25,
                            "message": f"Compteur à 5 chiffres revenu à zéro entre le {d1} et le {d2} : le kilométrage réel est le chiffre affiché plus 100 000, vérifier que l'annonce le compte"})
        else:
            alertes.append({"code": "mot-km-recule", "gravite": "bloquant", "poids": 60,
                            "message": f"Kilométrage qui recule : {_fr(k1)} km le {d1} puis {_fr(k2)} km le {d2} (compteur trafiqué ou changé)"})
    unites = {u[:2] for *_, u in releves}
    if len(unites) > 1:
        alertes.append({"code": "mot-unite-change", "gravite": "moyen", "poids": 10,
                        "message": "Le compteur est passé des miles aux kilomètres (ou l'inverse) entre deux contrôles : bloc compteur changé, demander la facture et le kilométrage au moment du changement"})
    if illisibles:
        alertes.append({"code": "mot-km-illisible", "gravite": "moyen", "poids": 10,
                        "message": f"Compteur illisible ou absent à {illisibles} contrôle(s) : le kilométrage a un trou dans son historique"})

    # --- Rouille : la caisse d'un côté, les pièces d'usure de l'autre
    structure, graves, usure = [], [], []
    for t in tests:
        textes = [(x.get("text", ""), (x.get("type") or "").upper()) for x in _defauts(t) if MOTS_ROUILLE.search(x.get("text", ""))]
        caisse = [(tx, ty) for tx, ty in textes if not ROUILLE_PERIPHERIQUE.search(tx)]
        if caisse:
            structure.append((t.get("completedDate", "")[:10], caisse[0][0]))
            if any(ty in GRAVES for _, ty in caisse):
                graves.append(t)
        elif textes:
            usure.append(t)
    if len(structure) >= 2 or graves:
        jour, texte = structure[-1]
        alertes.append({"code": "mot-rouille", "gravite": "fort", "poids": 25,
                        "message": f"Corrosion de la caisse relevée à {len(structure)} contrôle(s) MOT, dont {len(graves)} en échec ; dernière mention le {jour} : « {texte[:80]} »"})
    elif len(usure) >= 3:
        alertes.append({"code": "mot-corrosion-usure", "gravite": "faible", "poids": 5,
                        "message": f"Corrosion de pièces d'usure (freins, échappement) notée à {len(usure)} contrôles : entretien du dessous négligé, mais rien sur la caisse"})
    fuites = [t for t in tests if any(MOTS_FUITE.search(x.get("text", "")) for x in _defauts(t))]
    if len(fuites) >= 2:
        alertes.append({"code": "mot-fuites", "gravite": "moyen", "poids": 12, "message": f"Fuites d'huile notées à {len(fuites)} contrôles"})

    # --- État récent : seuls les deux derniers contrôles pèsent, le reste va au résumé
    echecs = [t for t in tests if (t.get("testResult") or "").upper() == "FAILED"]
    recents = [x for t in tests[-2:] for x in _defauts(t) if x.get("dangerous") or (x.get("type") or "").upper() == "DANGEROUS"]
    anciens = [x for t in tests[:-2] for x in _defauts(t) if x.get("dangerous") or (x.get("type") or "").upper() == "DANGEROUS"]
    if recents:
        alertes.append({"code": "mot-dangereux", "gravite": "moyen", "poids": 12,
                        "message": f"{len(recents)} défaut(s) classé(s) dangereux aux deux derniers contrôles : « {recents[-1].get('text', '')[:80]} »"})
    if tests and (tests[-1].get("testResult") or "").upper() == "FAILED":
        motifs = [x.get("text", "")[:60] for x in _defauts(tests[-1]) if (x.get("type") or "").upper() in GRAVES][:3]
        alertes.append({"code": "mot-dernier-echec", "gravite": "moyen", "poids": 15,
                        "message": "Le dernier contrôle MOT est un échec, sans contre-visite réussie depuis" + (" : " + " ; ".join(motifs) if motifs else "")})

    # --- Trous dans l'historique
    jours = [j for j in (_date(t.get("completedDate")) for t in tests) if j]
    for j1, j2 in zip(jours, jours[1:]):
        if (j2 - j1).days >= 913:  # deux ans et demi
            resume.append(f"Pas de MOT entre {j1} et {j2} (voiture stockée ou hors circulation)")

    # --- Croisement avec l'annonce
    annee = (annonce or {}).get("annee")
    if annonce and annonce.get("km") and releves:
        _, dernier, brut, unite = releves[-1]
        km = annonce["km"]
        if unite.startswith("mi") and abs(km - brut) <= max(1500, 0.03 * brut) and km + 2000 < dernier:
            alertes.append({"code": "mot-km-unite", "gravite": "fort", "poids": 30,
                            "message": f"L'annonce dit {_fr(km)} km, le dernier MOT relevait {_fr(brut)} miles : des miles pris pour des kilomètres, le vrai kilométrage est d'environ {_fr(dernier)} km"})
        elif km + 2000 < dernier:
            alertes.append({"code": "mot-km-annonce", "gravite": "bloquant", "poids": 60,
                            "message": f"L'annonce indique {_fr(km)} km mais le dernier MOT relevait {_fr(dernier)} km"})
    if annonce and data.get("make"):
        marque = normaliser(data["make"]).split(" ")[0]
        marque = MARQUES_ALIAS.get(marque, marque)
        titre = normaliser((annonce.get("titre") or "") + " " + (annonce.get("description") or ""))
        if annonce.get("titre") and marque and marque not in titre and marque.split("-")[0] not in titre:
            alertes.append({"code": "mot-identite", "gravite": "fort", "poids": 35,
                            "message": f"La plaque correspond à une {data['make']} {data.get('model') or ''} et non à la voiture de l'annonce : plaque mal saisie ou plaque d'une autre voiture".replace("  ", " ")})
    naissance = _date(data.get("manufactureDate")) or _date(data.get("firstUsedDate"))
    immatriculee = _date(data.get("registrationDate"))
    if naissance and immatriculee and immatriculee.year - naissance.year >= 3:
        alertes.append({"code": "mot-import", "gravite": "moyen", "poids": 12,
                        "message": f"Voiture de {naissance.year} immatriculée au Royaume-Uni en {immatriculee.year} : importée, le MOT ne dit rien du kilométrage d'avant ; demander le certificat d'export ou la feuille d'enchères"})
    if not tests:
        age = aujourdhui.year - (annee or (naissance.year if naissance else aujourdhui.year))
        if age < AGE_DISPENSE_MOT:
            alertes.append({"code": "mot-aucun", "gravite": "moyen", "poids": 10,
                            "message": "Aucun contrôle MOT enregistré pour cette plaque : plaque mal saisie, import récent ou voiture jamais contrôlée en Grande-Bretagne"})
        else:
            resume.append(f"Aucun MOT enregistré : normal au-delà de {AGE_DISPENSE_MOT} ans (dispense britannique), mais rien ne prouve l'état")

    resume.insert(0, f"{len(tests)} contrôles, {len(echecs)} échecs, {len(releves)} relevés de kilométrage")
    if releves:
        resume.append("Relevés : " + ", ".join(f"{d[:4]} : {k // 1000} 000 km" for d, k, *_ in releves[-6:]))
    if anciens:
        resume.append(f"{len(anciens)} défaut(s) dangereux dans des contrôles plus anciens")
    if data.get("hasOutstandingRecall") in (True, "Yes"):
        resume.append("Rappel constructeur en attente")
    return {"marque": data.get("make"), "modele": data.get("model"), "premiere_utilisation": data.get("firstUsedDate"),
            "resume": resume, "releves": [(d, k) for d, k, *_ in releves]}, alertes
