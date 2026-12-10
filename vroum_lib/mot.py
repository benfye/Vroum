"""Historique MOT (contrôle technique britannique) via l'API officielle DVSA.

Inscription gratuite : https://documentation.history.mot.api.gov.uk/mot-history-api/register
Les identifiants (URL du jeton, client_id, client_secret, clé API) arrivent par e-mail.
"""
import json
import re
import urllib.parse
import urllib.request

from .extract import MILES_KM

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
MOTS_FUITE = re.compile(r"oil leak|leaking oil|fluid leak", re.I)


def analyser_historique(data, annonce=None):
    """Analyse un historique MOT : kilométrage qui recule, rouille récurrente, échecs, trous."""
    tests = sorted(data.get("motTests") or [], key=lambda t: t.get("completedDate", ""))
    alertes, resume = [], []
    releves = []
    for t in tests:
        v = t.get("odometerValue")
        if v and str(v).isdigit() and t.get("odometerResultType", "READ") == "READ":
            km = int(v) * (MILES_KM if (t.get("odometerUnit") or "mi").lower().startswith("mi") else 1)
            releves.append((t.get("completedDate", "")[:10], int(km)))
    for (d1, k1), (d2, k2) in zip(releves, releves[1:]):
        if k2 + 1000 < k1:
            alertes.append({"code": "mot-km-recule", "gravite": "bloquant", "poids": 60,
                            "message": f"Kilométrage qui recule : {k1:,} km le {d1} puis {k2:,} km le {d2} (compteur trafiqué ou changé)".replace(",", " ")})
    rouille = [t for t in tests if any(MOTS_ROUILLE.search(x.get("text", "")) for x in t.get("defects", []) or [])]
    if len(rouille) >= 2:
        alertes.append({"code": "mot-rouille", "gravite": "fort", "poids": 25,
                        "message": f"Corrosion relevée lors de {len(rouille)} contrôles MOT"})
    fuites = [t for t in tests if any(MOTS_FUITE.search(x.get("text", "")) for x in t.get("defects", []) or [])]
    if len(fuites) >= 2:
        alertes.append({"code": "mot-fuites", "gravite": "moyen", "poids": 12, "message": f"Fuites d'huile notées à {len(fuites)} contrôles"})
    echecs = [t for t in tests if (t.get("testResult") or "").upper() == "FAILED"]
    dangereux = [x for t in tests for x in (t.get("defects") or []) if x.get("dangerous")]
    if dangereux:
        alertes.append({"code": "mot-dangereux", "gravite": "moyen", "poids": 12,
                        "message": f"{len(dangereux)} défaut(s) classé(s) dangereux dans l'historique"})
    for (d1, _), (d2, _) in zip(releves, releves[1:]):
        if d1 and d2 and int(d2[:4]) - int(d1[:4]) >= 3:
            resume.append(f"Pas de MOT entre {d1} et {d2} (voiture stockée ou hors circulation)")
    if annonce and annonce.get("km") and releves:
        dernier = releves[-1][1]
        if annonce["km"] + 2000 < dernier:
            alertes.append({"code": "mot-km-annonce", "gravite": "bloquant", "poids": 60,
                            "message": f"L'annonce indique {annonce['km']:,} km mais le dernier MOT relevait {dernier:,} km".replace(",", " ")})
    resume.insert(0, f"{len(tests)} contrôles, {len(echecs)} échecs, {len(releves)} relevés de kilométrage")
    if releves:
        resume.append("Relevés : " + ", ".join(f"{d[:4]} : {k // 1000} 000 km" for d, k in releves[-6:]))
    if data.get("hasOutstandingRecall") in (True, "Yes"):
        resume.append("Rappel constructeur en attente")
    return {"marque": data.get("make"), "modele": data.get("model"), "premiere_utilisation": data.get("firstUsedDate"),
            "resume": resume, "releves": releves}, alertes
