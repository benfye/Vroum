"""Assistant papiers et loi (issue #59) : démarches de l'achat-revente par étape, origine et statut.

Une seule source : data/papiers.json (règles lues sur les sites officiels, chacune avec sa source datée).
Ce module charge et contrôle ce fichier ; le tri par voiture se fait dans le navigateur (site/gestion.js,
Gestion.papiers), parce que les voitures suivies ne quittent pas le navigateur.
"""
import json
import os
import re

CHEMIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "papiers.json")
ETAPES = ("vue", "achetee", "transport", "papiers", "travaux", "en-vente", "vendue")   # étapes de site/gestion.js
ORIGINES = ("FR", "UE", "GB")
STATUTS = (None, "particulier", "societe")
DOMAINES_OFFICIELS = ("service-public.gouv.fr", "douane.gouv.fr", "impots.gouv.fr", "economie.gouv.fr",
                      "ecologie.gouv.fr", "legifrance.gouv.fr", "ants.gouv.fr")


def charger(chemin=CHEMIN):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def origine(pays, pays_ue):
    """Code pays d'une annonce (FR, GB, ES…) vers l'origine des règles : FR, UE, GB, ou None si hors champ."""
    p = (pays or "").upper()
    return "FR" if p == "FR" else "GB" if p in ("GB", "UK") else "UE" if p in pays_ue else None


def _domaine_officiel(url):
    m = re.match(r"https://([^/]+)/", url or "")
    return bool(m) and any(m.group(1) == d or m.group(1).endswith("." + d) for d in DOMAINES_OFFICIELS)


def controler(d):
    """Liste des défauts du fichier (vide si tout va bien). Une règle « vérifiée » a une source officielle datée ;
    une source non officielle ("officielle": false) ne sert qu'en complément (« voir »)."""
    defauts = []
    sources = d.get("sources", {})
    for k, s in sources.items():
        if s.get("officielle") is False:
            if not (s.get("url") or "").startswith("https://"):
                defauts.append(f"source {k} : adresse absente")
        elif not _domaine_officiel(s.get("url")):
            defauts.append(f"source {k} : adresse hors des sites officiels ({s.get('url')})")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s.get("date") or ""):
            defauts.append(f"source {k} : date absente ou mal écrite")
    if set(d.get("etapes", {})) != set(ETAPES):
        defauts.append("étapes : il faut exactement " + ", ".join(ETAPES))
    vus = set()
    for e in d.get("demarches", []) + d.get("regles", []):
        i = e.get("id") or "?"
        if i in vus:
            defauts.append(f"{i} : identifiant en double")
        vus.add(i)
        if not e.get("titre") or not (e.get("detail") or e.get("texte")):
            defauts.append(f"{i} : titre ou texte vide")
        if e.get("theme") not in d.get("themes", {}):
            defauts.append(f"{i} : thème inconnu {e.get('theme')}")
        if e.get("source") is not None and e["source"] not in sources:
            defauts.append(f"{i} : source inconnue {e['source']}")
        if e.get("voir") is not None and e["voir"] not in sources:
            defauts.append(f"{i} : source « voir » inconnue {e['voir']}")
        if e.get("source") in sources and sources[e["source"]].get("officielle") is False:
            defauts.append(f"{i} : source principale non officielle (la mettre en « voir »)")
        if e.get("verifie") and not e.get("source"):
            defauts.append(f"{i} : marquée vérifiée sans source")
        if re.search(r"\b(?:bonne affaire|sans risque|garanti)\b", (e.get("detail") or e.get("texte") or "").lower()):
            defauts.append(f"{i} : formule qui promet un résultat")
    for e in d.get("demarches", []):
        i = e.get("id")
        if e.get("etape") not in ETAPES:
            defauts.append(f"{i} : étape inconnue {e.get('etape')}")
        if not e.get("origines") or any(o not in ORIGINES for o in e["origines"]):
            defauts.append(f"{i} : origines à choisir parmi {ORIGINES}")
        if e.get("statut") not in STATUTS:
            defauts.append(f"{i} : statut inconnu {e.get('statut')}")
        if not isinstance(e.get("conseil"), bool):
            defauts.append(f"{i} : conseil vaut true (pas une obligation) ou false")
        if e.get("collection") not in (None, True, False):
            defauts.append(f"{i} : collection vaut true, false ou null")
    return defauts
