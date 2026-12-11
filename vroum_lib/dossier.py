"""Vérification du dossier papiers d'un véhicule (issue #143) : cohérence, score de conformité, points d'attention.

On compare ce que disent les pièces entre elles (VIN, immatriculation, titulaire, dates, kilométrage) et avec les
règles du pays (FR, GB, ES), chacune avec sa source officielle datée (SOURCES). Ce contrôle repère les incohérences ;
il ne certifie pas qu'un papier est authentique (LIMITE).

Les papiers restent sur l'ordinateur de celui qui lance le serveur local, hors du dépôt (racine_stockage) :
jamais dans Git, jamais sur GitHub Pages.
"""
import base64
import json
import os
import re
import secrets
import unicodedata
from datetime import date, datetime

from .config import RACINE

LIMITE = ("Contrôle de cohérence, pas une expertise : je repère ce qui ne colle pas entre les pièces et avec la loi, "
          "je ne peux pas prouver qu'un papier est authentique. Un faux bien fait et cohérent passe. "
          "Avant de payer : VIN frappé sur la caisse, originaux en main, historique officiel (HistoVec, MOT, DGT).")

LIMITE_COURTE = "Je repère les incohérences ; je ne peux pas prouver qu'un papier est vrai."

# Une source par règle : titre, adresse, date de la page (« vérifié le » ou mise à jour), lue le 11/12/2026.
SOURCES = {
    "sp-vendre": ("Vendre ou donner son véhicule (F1707)", "https://www.service-public.gouv.fr/particuliers/vosdroits/F1707", "2026-10-13"),
    "sp-ct-vente": ("Vendre un véhicule sans contrôle technique ? (F16540)", "https://www.service-public.gouv.fr/particuliers/vosdroits/F16540", "2026-10-30"),
    "sp-ct-collection": ("Contrôle technique d'un véhicule de collection (F328)", "https://www.service-public.gouv.fr/particuliers/vosdroits/F328", "2026-01-01"),
    "sp-collection": ("Carte grise de collection (F1925)", "https://www.service-public.gouv.fr/particuliers/vosdroits/F1925", "2026-06-19"),
    "sp-etranger": ("Immatriculer un véhicule acheté à l'étranger (F20992)", "https://www.service-public.gouv.fr/particuliers/vosdroits/F20992", "2026-09-30"),
    "douane-vehicule": ("Douane : achat d'un véhicule à l'étranger, certificat 846 A", "https://www.douane.gouv.fr/fiche/achat-dun-vehicule-letranger-ou-dans-un-dom-com", "2026-12-11"),
    "gov-checks": ("GOV.UK : Check a used vehicle you're buying (V5C, numéros de série volés)", "https://www.gov.uk/checks-when-buying-a-used-car", "2026-12-08"),
    "gov-mot-exempt": ("GOV.UK : Historic vehicles, MOT exemption (40 ans)", "https://www.gov.uk/historic-vehicles/vehicles-exempt-from-mot", "2026-12-08"),
    "gov-plaque": ("GOV.UK : une plaque ne peut pas rajeunir un véhicule", "https://www.gov.uk/personalised-vehicle-registration-numbers/keep-or-assign", "2025-01-13"),
    "dgt-compra": ("DGT : comprar un vehículo de segunda mano", "https://www.dgt.es/nuestros-servicios/tu-vehiculo/vas-a-comprar-o-vender-un-vehiculo-de-segunda-mano/", "2026-12-02"),
    "dgt-informe": ("DGT : informe de un vehículo", "https://sede.dgt.gob.es/es/vehiculos/informacion-de-vehiculos/informe-de-un-vehiculo/", "2026-12-11"),
    "iso-3779": ("Norme ISO 3779 (VIN 17 caractères, sans I, O, Q) : non officielle ici, repère", "", "2026-12-11"),
}

# Délais réglementaires (jours), chacun avec sa source.
NON_GAGE_JOURS = 15            # sp-vendre : certificat de situation administrative de moins de 15 jours
CT_VENTE_JOURS = 183           # sp-ct-vente : contrôle technique de moins de 6 mois
CONTRE_VISITE_JOURS = 61       # sp-ct-vente : vente en l'état moins de 2 mois après la visite initiale
CT_COLLECTION_ANS = 5          # sp-ct-collection : périodicité 5 ans, exemption avant 1960
CT_COLLECTION_EXEMPT_AVANT = 1960
CT_OBLIGATOIRE_ANS = 4         # sp-ct-vente : voiture de plus de 4 ans
COLLECTION_ANS = 30            # sp-collection : 30 ans ou plus
MOT_EXEMPT_ANS = 40            # gov-mot-exempt
VIN_17_DEPUIS = 1981           # iso-3779 (repère)
KM_TOLERANCE = 100             # recul toléré (faute de frappe sur un relevé), en km
MILE_KM = 1.609344
SCORE_MAX_BLOQUANT = 40        # un seul point bloquant suffit : le score ne peut pas rassurer
SCORE_MAX_MANQUE = 75          # pièce obligatoire absente : au mieux « à compléter »

# V5C : séries volées publiées par GOV.UK (gov-checks).
V5C_VOLES = (("BG", 8229501, 9999030), ("BI", 2305501, 2800000))

# Plaques britanniques à préfixe (A123 BCD) : date de début de chaque lettre. Table de repère NON OFFICIELLE
# (aucune page GOV.UK ne la publie) ; la règle appliquée, elle, est officielle (gov-plaque).
GB_PREFIXE = {"A": "1983-08-01", "B": "1984-08-01", "C": "1985-08-01", "D": "1986-08-01", "E": "1987-08-01",
              "F": "1988-08-01", "G": "1989-08-01", "H": "1990-08-01", "J": "1991-08-01", "K": "1992-08-01",
              "L": "1993-08-01", "M": "1994-08-01", "N": "1995-08-01", "P": "1996-08-01", "R": "1997-08-01",
              "S": "1998-08-01", "T": "1999-08-01", "V": "1999-09-01", "W": "2000-03-01", "X": "2000-09-01",
              "Y": "2001-03-01"}

# Règle appliquée par chaque contrôle, en une phrase (affichée dans la bulle à côté du commentaire).
REGLES = {
    "titre": "Le vendeur remet le titre de circulation complet (carte grise, V5C, permiso).",
    "vin": "Le VIN doit être le même sur toutes les pièces et sur la voiture.",
    "vin-format": "Après 1981, VIN de 17 caractères sans I, O ni Q (norme ISO 3779, repère).",
    "immat": "L'immatriculation du jour est la même sur toutes les pièces officielles.",
    "plaque-age": "Royaume-Uni : une plaque ne peut pas faire paraître la voiture plus récente.",
    "titulaire": "Seul le titulaire (ou son mandataire) peut céder la voiture.",
    "premiere": "La 1re immatriculation est une seule date, la même partout.",
    "dates": "Aucune pièce datée dans le futur ni avant la naissance de la voiture.",
    "km": "Le compteur ne recule jamais d'un relevé daté au suivant.",
    "collection": "Carte grise de collection : 30 ans ou plus, non modifiée.",
    "non-gage": "France : certificat de situation administrative de moins de 15 jours, sans gage ni opposition.",
    "ct": "France : CT de moins de 6 mois à la vente (plus de 4 ans) ; collection tous les 5 ans ; contre-visite sous 2 mois.",
    "v5c-serie": "GOV.UK : V5C des séries BG8229501-BG9999030 et BI2305501-BI2800000 volés.",
    "mot": "Royaume-Uni : MOT valide pour rouler, sauf voiture de plus de 40 ans non modifiée.",
    "informe": "Espagne : charge, saisie ou réserve de propriété bloquent le transfert.",
    "itv": "Espagne : ITV en cours de validité.",
    "ivtm": "Espagne : impôt de circulation de l'année précédente payé, sinon pas de transfert.",
    "pays": "Règles couvertes : France, Royaume-Uni, Espagne.",
}

TYPES = {
    "carte_grise": "Carte grise (FR)", "v5c": "V5C (UK)", "permiso_circulacion": "Permiso de circulación (ES)",
    "ficha_itv": "Tarjeta ITV / ficha técnica (ES)", "ct": "Contrôle technique (FR)", "mot": "MOT (UK)",
    "itv": "ITV (ES)", "non_gage": "Certificat de situation administrative (FR)", "informe_dgt": "Informe DGT (ES)",
    "ivtm": "Impuesto de circulación IVTM (ES)", "facture": "Facture / entretien", "846a": "Certificat 846 A (douane)",
    "quitus": "Quitus fiscal", "coc": "Certificat de conformité (COC)", "ffve": "Attestation FFVE",
    "cession": "Certificat de cession", "autre": "Autre pièce",
}
TITRES = {"FR": "carte_grise", "GB": "v5c", "ES": "permiso_circulacion"}
# Pièces dont l'immatriculation doit être celle du jour (une vieille facture peut porter une ancienne plaque).
IMMAT_DU_JOUR = ("carte_grise", "v5c", "permiso_circulacion", "ficha_itv", "ct", "mot", "itv", "non_gage", "informe_dgt")
POIDS = {"bloquant": 0.0, "attention": 0.5, "ok": 1.0, "manque": 0.0}


# ---------- normalisation ----------

def _d(v):
    if isinstance(v, date):
        return v
    if not v:
        return None
    try:
        return datetime.strptime(str(v)[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def vin(v):
    return re.sub(r"[^A-Z0-9]", "", (v or "").upper())


def immat(v):
    return re.sub(r"[^A-Z0-9]", "", (v or "").upper())


def nom(v):
    t = unicodedata.normalize("NFKD", v or "").encode("ascii", "ignore").decode().upper()
    t = re.sub(r"\b(M|MR|MME|MRS|MS|MISS|SR|SRA|DON|DONA)\b\.?", " ", t)
    return frozenset(x for x in re.split(r"[^A-Z]+", t) if len(x) > 1)


def km_en_km(doc, pays):
    """Relevé en km ; un MOT ou un V5C sans unité est en miles (usage britannique), le reste en km."""
    k = doc.get("km")
    if k in (None, ""):
        return None
    try:
        k = float(k)
    except (TypeError, ValueError):
        return None
    unite = (doc.get("unite") or ("mi" if doc.get("type") in ("mot", "v5c") else "km")).lower()
    return round(k * MILE_KM) if unite.startswith("mi") else round(k)


def format_immat_ok(pays, p):
    if pays == "FR":
        return bool(re.fullmatch(r"[A-HJ-NP-TV-Z]{2}\d{3}[A-HJ-NP-TV-Z]{2}", p) or re.fullmatch(r"\d{1,4}[A-Z]{1,3}(\d{2}|2A|2B|97\d)", p))
    if pays == "GB":
        return bool(re.fullmatch(r"[A-Z]{2}\d{2}[A-Z]{3}|[A-Z]\d{1,3}[A-Z]{3}|[A-Z]{3}\d{1,3}[A-Z]|[A-Z]{1,3}\d{1,4}|\d{1,4}[A-Z]{1,3}", p))
    if pays == "ES":
        return bool(re.fullmatch(r"\d{4}[BCDFGHJKLMNPRSTVWXYZ]{3}|[A-Z]{1,2}\d{4}[A-Z]{0,2}|E\d{4}[BCDFGHJKLMNPRSTVWXYZ]{3}", p))
    return True


def date_plaque_gb(p):
    """Date la plus ancienne qu'une plaque britannique annonce (format 2001 ou préfixe), sinon None."""
    m = re.fullmatch(r"[A-Z]{2}(\d{2})[A-Z]{3}", p)
    if m:
        n = int(m.group(1))
        return date(2000 + n, 3, 1) if n < 50 else date(2000 + n - 50, 9, 1)
    m = re.fullmatch(r"([A-Z])\d{1,3}[A-Z]{3}", p)
    if m and m.group(1) in GB_PREFIXE:
        return _d(GB_PREFIXE[m.group(1)])
    return None


def v5c_vole(serie):
    s = re.sub(r"[^A-Z0-9]", "", (serie or "").upper())
    m = re.fullmatch(r"([A-Z]{2})(\d{7})", s)
    return bool(m) and any(m.group(1) == p and a <= int(m.group(2)) <= b for p, a, b in V5C_VOLES)


# ---------- vérification ----------

def _sans_accent(t):
    return unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower().strip()


def _age(premiere, ref):
    if not premiere:
        return None
    return ref.year - premiere.year - ((ref.month, ref.day) < (premiere.month, premiere.day))


def verifier(fiche, aujourd_hui=None):
    """Analyse d'un dossier : verdict, score en %, contrôles (état, détail, source) et ce qu'il reste à faire."""
    auj = aujourd_hui or date.today()
    pays = (fiche.get("pays") or "").upper().replace("UK", "GB")
    ref = _d(fiche.get("date_vente")) or auj
    docs = [d for d in fiche.get("documents") or [] if isinstance(d, dict)]
    ctl = []

    def note(cid, titre, etat, detail, source=None, poids=1):
        ctl.append({"id": cid, "titre": titre, "etat": etat, "detail": detail, "source": source, "poids": poids,
                    "regle": REGLES.get(cid, "")})

    def de_type(*t):
        return [d for d in docs if d.get("type") in t]

    titre_type = TITRES.get(pays)
    titres = de_type(titre_type) if titre_type else []
    titre = titres[0] if titres else {}
    premieres = sorted({p for p in (_d(d.get("premiere_immat")) for d in docs) if p})
    premiere = premieres[0] if premieres else None
    age = _age(premiere, ref)

    # 1. Titre de circulation
    if not titre_type:
        note("pays", "Pays du dossier", "attention", f"Pays « {pays or '?'} » non couvert : règles FR, GB, ES seulement.", poids=1)
    elif titres:
        note("titre", f"{TYPES[titre_type]} présente", "ok", "Pièce d'identité du véhicule fournie.", poids=3)
    else:
        note("titre", f"{TYPES[titre_type]} présente", "manque", "Sans titre de circulation, rien ne prouve qui peut vendre la voiture.",
             "sp-vendre" if pays == "FR" else "gov-checks" if pays == "GB" else "dgt-compra", poids=3)

    # 2. VIN : présent, identique partout, au bon format
    vins = {(d.get("type"), vin(d.get("vin"))) for d in docs if vin(d.get("vin"))}
    distincts = sorted({v for _, v in vins})
    if not distincts:
        note("vin", "Numéro de série (VIN) relevé", "manque", "Aucun VIN saisi : c'est la clé de tout le dossier.", "gov-checks", poids=3)
    elif len(distincts) == 1:
        n = len(vins)
        note("vin", "Même VIN sur toutes les pièces", "ok" if n > 1 else "attention",
             f"{distincts[0]} sur {n} pièce(s)." + ("" if n > 1 else " Une seule pièce le porte : rien à croiser."), "gov-checks", poids=3)
    else:
        detail = " ; ".join(f"{TYPES.get(t, t)} : {v}" for t, v in sorted(vins, key=lambda x: str(x)))
        note("vin", "Même VIN sur toutes les pièces", "bloquant", f"VIN différents : {detail}.", "gov-checks", poids=3)
    if distincts:
        mauvais = [v for v in distincts if (premiere and premiere.year >= VIN_17_DEPUIS) and (len(v) != 17 or re.search(r"[IOQ]", v))]
        if mauvais:
            note("vin-format", "Format du VIN", "attention",
                 f"{', '.join(mauvais)} : 17 caractères sans I, O, Q attendus après {VIN_17_DEPUIS}. Faute de saisie ou plaque refaite ?", "iso-3779")
        else:
            note("vin-format", "Format du VIN", "ok", "Format plausible." if premiere and premiere.year >= VIN_17_DEPUIS else
                 "Voiture d'avant 1981 ou date inconnue : format libre, contrôle limité.", "iso-3779")

    # 3. Immatriculation
    plaques = {(d.get("type"), immat(d.get("immat"))) for d in docs if immat(d.get("immat"))}
    du_jour = sorted({p for t, p in plaques if t in IMMAT_DU_JOUR})
    anciennes = sorted({p for t, p in plaques if t not in IMMAT_DU_JOUR} - set(du_jour))
    if len(du_jour) > 1:
        note("immat", "Même immatriculation sur les pièces officielles", "bloquant",
             f"Plusieurs immatriculations : {', '.join(du_jour)}.", "gov-checks", poids=2)
    elif du_jour:
        p = du_jour[0]
        etat, det = ("ok", f"{p} partout.") if format_immat_ok(pays, p) else ("attention", f"{p} : format inhabituel pour {pays}.")
        if anciennes:
            etat, det = "attention", det + f" Ancienne(s) plaque(s) sur des factures : {', '.join(anciennes)} (changement à expliquer)."
        note("immat", "Même immatriculation sur les pièces officielles", etat, det, poids=2)
        if pays == "GB" and premiere:
            dp = date_plaque_gb(p)
            if dp and dp > premiere:
                note("plaque-age", "Plaque compatible avec l'âge", "bloquant",
                     f"{p} annonce au plus tôt {dp:%m/%Y}, la voiture est de {premiere:%m/%Y} : une plaque ne peut pas la rajeunir.", "gov-plaque", poids=2)
    elif docs:
        note("immat", "Immatriculation relevée", "manque", "Aucune immatriculation saisie.", poids=1)

    # 4. Titulaire = vendeur
    vendeur = nom(fiche.get("vendeur"))
    tit = nom(titre.get("titulaire"))
    if titre and vendeur and tit:
        commun = len(vendeur & tit)
        if commun >= min(2, len(vendeur), len(tit)):
            note("titulaire", "Le vendeur est le titulaire", "ok", "Même nom sur le titre et chez le vendeur.", poids=2)
        else:
            note("titulaire", "Le vendeur est le titulaire", "attention",
                 f"Titre au nom de « {titre.get('titulaire')} », vendeur « {fiche.get('vendeur')} » : mandat écrit, "
                 "facture d'achat ou succession à demander (voiture non mutée ou revendeur non déclaré)."
                 + (" Au Royaume-Uni le V5C désigne le « keeper », pas forcément le propriétaire." if pays == "GB" else ""),
                 "sp-vendre" if pays == "FR" else "gov-checks", poids=2)
    elif titre:
        note("titulaire", "Le vendeur est le titulaire", "manque", "Nom du vendeur ou du titulaire non saisi.", poids=2)

    # 5. Première immatriculation cohérente
    if len(premieres) > 1 and (premieres[-1] - premieres[0]).days > 31:
        note("premiere", "Même date de 1re immatriculation", "attention",
             f"Dates différentes : {', '.join(p.strftime('%d/%m/%Y') for p in premieres)}.", poids=1)

    # 6. Dates : rien dans le futur, rien avant la naissance de la voiture
    futur = [d for d in docs if _d(d.get("date")) and _d(d.get("date")) > auj]
    if futur:
        note("dates", "Dates possibles", "bloquant",
             "Pièce datée dans le futur : " + ", ".join(f"{TYPES.get(d.get('type'), d.get('type'))} ({d.get('date')})" for d in futur) + ".", poids=2)
    elif premiere:
        avant = [d for d in docs if _d(d.get("date")) and _d(d.get("date")) < premiere and d.get("type") not in ("coc",)]
        if avant:
            note("dates", "Dates possibles", "attention",
                 "Pièce antérieure à la 1re immatriculation : " + ", ".join(f"{TYPES.get(d.get('type'))} ({d.get('date')})" for d in avant) + ".", poids=2)
        else:
            note("dates", "Dates possibles", "ok", "Toutes les dates suivent la 1re immatriculation.", poids=2)

    # 7. Kilométrage : jamais en recul
    rel = sorted(((_d(d.get("date")), km_en_km(d, pays), d) for d in docs if _d(d.get("date")) and km_en_km(d, pays) is not None),
                 key=lambda x: (x[0], x[1]))
    if len(rel) >= 2:
        reculs = [(a, b) for a, b in zip(rel, rel[1:]) if b[1] < a[1] - KM_TOLERANCE]
        if reculs:
            a, b = reculs[0]
            note("km", "Kilométrage qui ne recule jamais", "bloquant",
                 f"{a[1]:,} km le {a[0]:%d/%m/%Y} ({TYPES.get(a[2].get('type'))}) puis {b[1]:,} km le {b[0]:%d/%m/%Y} "
                 f"({TYPES.get(b[2].get('type'))}) : compteur changé ou trafiqué, à justifier.".replace(",", " "), poids=3)
        else:
            note("km", "Kilométrage qui ne recule jamais", "ok", f"{len(rel)} relevés dans l'ordre, dernier : {rel[-1][1]:,} km.".replace(",", " "), poids=3)
    elif docs:
        note("km", "Kilométrage qui ne recule jamais", "attention", "Moins de deux relevés datés : impossible de suivre le compteur.", poids=2)

    collection = bool(fiche.get("collection") or titre.get("collection"))
    if collection and age is not None and age < COLLECTION_ANS:
        note("collection", "Âge pour le statut collection", "bloquant",
             f"{age} ans : la carte grise de collection demande {COLLECTION_ANS} ans ou plus.", "sp-collection", poids=2)

    # 8. Règles du pays
    if pays == "FR":
        _france(note, de_type, ref, age, premiere, collection)
    elif pays == "GB":
        _royaume_uni(note, de_type, ref, age, collection)
    elif pays == "ES":
        _espagne(note, de_type, ref)

    # Score et verdict
    total = sum(c["poids"] for c in ctl) or 1
    score = round(100 * sum(c["poids"] * POIDS[c["etat"]] for c in ctl) / total)
    n = {e: sum(1 for c in ctl if c["etat"] == e) for e in POIDS}
    if n["bloquant"]:
        verdict, score = "incoherent", min(score, SCORE_MAX_BLOQUANT)
    elif n["manque"]:
        verdict, score = "incomplet", min(score, SCORE_MAX_MANQUE)
    elif n["attention"]:
        verdict = "reserves"
    else:
        verdict = "coherent"
    ordre = {"bloquant": 0, "manque": 1, "attention": 2, "ok": 3}
    ctl.sort(key=lambda c: (ordre[c["etat"]], -c["poids"]))
    return {"verdict": verdict, "score": score, "compte": n, "controles": ctl,
            "a_faire": a_faire(pays), "limite": LIMITE, "limite_courte": LIMITE_COURTE, "date_reference": ref.isoformat(),
            "demarches_import": demarches_import(pays, age, collection),
            "sources": {k: {"titre": t, "url": u, "date": d} for k, (t, u, d) in SOURCES.items()}}


def _france(note, de_type, ref, age, premiere, collection):
    ng = sorted(de_type("non_gage"), key=lambda d: _d(d.get("date")) or date.min)
    if not ng:
        note("non-gage", "Certificat de situation administrative (non-gage)", "manque", "À demander au vendeur (HistoVec), moins de 15 jours.", "sp-vendre", poids=3)
    else:
        d = ng[-1]
        jours = (ref - _d(d.get("date"))).days if _d(d.get("date")) else None
        if d.get("gage") or d.get("opposition"):
            note("non-gage", "Certificat de situation administrative (non-gage)", "bloquant",
                 "Gage ou opposition inscrit : la carte grise ne pourra pas être refaite à ton nom.", "sp-vendre", poids=3)
        elif jours is None:
            note("non-gage", "Certificat de situation administrative (non-gage)", "attention", "Date non saisie.", "sp-vendre", poids=3)
        elif jours > NON_GAGE_JOURS:
            note("non-gage", "Certificat de situation administrative (non-gage)", "attention",
                 f"Daté de {jours} jours : il en faut un de moins de {NON_GAGE_JOURS} jours le jour de la vente.", "sp-vendre", poids=3)
        else:
            note("non-gage", "Certificat de situation administrative (non-gage)", "ok", f"Sans gage ni opposition, {jours} jour(s).", "sp-vendre", poids=3)

    if age is not None and age <= CT_OBLIGATOIRE_ANS:
        return
    cts = sorted(de_type("ct"), key=lambda d: _d(d.get("date")) or date.min)
    if collection and premiere and premiere.year < CT_COLLECTION_EXEMPT_AVANT:
        note("ct", "Contrôle technique", "ok", "Collection d'avant 1960 : exemptée de contrôle technique.", "sp-ct-collection", poids=2)
        return
    if not cts:
        note("ct", "Contrôle technique", "manque", "Procès-verbal de contrôle technique non fourni.", "sp-ct-vente", poids=2)
        return
    d = cts[-1]
    dt = _d(d.get("date"))
    res = _sans_accent(d.get("resultat"))
    jours = (ref - dt).days if dt else None
    if jours is None:
        note("ct", "Contrôle technique", "attention", "Date du contrôle non saisie.", "sp-ct-vente", poids=2)
    elif "contre" in res or res.startswith("def"):
        etat = "attention" if jours <= CONTRE_VISITE_JOURS else "bloquant"
        note("ct", "Contrôle technique", etat,
             f"Contre-visite demandée il y a {jours} jours : vente en l'état possible moins de 2 mois après, puis contre-visite à ta charge."
             if etat == "attention" else f"Contre-visite dépassée ({jours} jours) : contrôle complet à refaire avant la vente.", "sp-ct-vente", poids=2)
    elif collection:
        lim = CT_COLLECTION_ANS * 365 + 1
        note("ct", "Contrôle technique", "ok" if jours <= lim else "attention",
             f"Collection : contrôle tous les {CT_COLLECTION_ANS} ans, celui-ci a {jours // 365} an(s)." if jours <= lim
             else f"Collection : contrôle de plus de {CT_COLLECTION_ANS} ans, à refaire.", "sp-ct-collection", poids=2)
    elif jours > CT_VENTE_JOURS:
        note("ct", "Contrôle technique", "attention", f"Contrôle de {jours} jours : il faut moins de 6 mois à la demande de carte grise.", "sp-ct-vente", poids=2)
    else:
        note("ct", "Contrôle technique", "ok", f"Favorable, {jours} jour(s), valable pour la vente (moins de 6 mois).", "sp-ct-vente", poids=2)


def _royaume_uni(note, de_type, ref, age, collection):
    for d in de_type("v5c"):
        serie = d.get("numero_serie")
        if not serie:
            note("v5c-serie", "Numéro de série du V5C", "attention", "Numéro de série non saisi : impossible de le comparer aux séries volées.", "gov-checks", poids=2)
        elif v5c_vole(serie):
            note("v5c-serie", "Numéro de série du V5C", "bloquant", f"{serie} est dans une série de V5C volés publiée par GOV.UK : prévenir la police, ne pas acheter.", "gov-checks", poids=3)
        else:
            note("v5c-serie", "Numéro de série du V5C", "ok", "Hors des séries volées publiées.", "gov-checks", poids=2)
        break
    if age is not None and age >= MOT_EXEMPT_ANS:
        note("mot", "MOT", "ok", f"{age} ans : exemptée de MOT si pas de modification importante.", "gov-mot-exempt", poids=1)
        return
    mots = sorted(de_type("mot"), key=lambda d: _d(d.get("date")) or date.min)
    if not mots:
        note("mot", "MOT", "attention", "Aucun MOT fourni : historique gratuit sur gov.uk/check-mot-history.", "gov-checks", poids=2)
        return
    d = mots[-1]
    res = _sans_accent(d.get("resultat"))
    fin = _d(d.get("expiration"))
    if res.startswith("fail") or res.startswith("ref"):
        note("mot", "MOT", "attention", "Dernier MOT refusé : lire les défauts (corrosion, freins) avant d'acheter.", "gov-checks", poids=2)
    elif fin and fin < ref:
        note("mot", "MOT", "attention", f"MOT expiré le {fin:%d/%m/%Y} : la voiture ne peut pas rouler au Royaume-Uni sans MOT.", "gov-checks", poids=2)
    else:
        note("mot", "MOT", "ok", "MOT réussi" + (f", valable jusqu'au {fin:%d/%m/%Y}." if fin else "."), "gov-checks", poids=2)


def _espagne(note, de_type, ref):
    inf = de_type("informe_dgt")
    if not inf:
        note("informe", "Informe DGT (charges, saisies, réserve de propriété)", "manque",
             "À demander (sede.dgt.gob.es) : sans lui, une saisie ou un crédit peut bloquer le transfert.", "dgt-informe", poids=3)
    else:
        d = inf[-1]
        if d.get("cargas") or d.get("embargo") or d.get("reserva_dominio") or d.get("baja"):
            note("informe", "Informe DGT (charges, saisies, réserve de propriété)", "bloquant",
                 "Charge, saisie, réserve de propriété ou baja inscrite : transfert bloqué tant qu'elle n'est pas levée.", "dgt-compra", poids=3)
        else:
            note("informe", "Informe DGT (charges, saisies, réserve de propriété)", "ok", "Rien d'inscrit.", "dgt-informe", poids=3)
    itv = sorted(de_type("itv"), key=lambda d: _d(d.get("date")) or date.min)
    if itv:
        fin = _d(itv[-1].get("expiration"))
        res = _sans_accent(itv[-1].get("resultat"))
        if res.startswith("desf") or res.startswith("neg"):
            note("itv", "ITV", "attention", "Dernière ITV défavorable ou négative.", "dgt-compra", poids=2)
        elif fin and fin < ref:
            note("itv", "ITV", "attention", f"ITV expirée le {fin:%d/%m/%Y}.", "dgt-compra", poids=2)
        else:
            note("itv", "ITV", "ok", "ITV en cours de validité.", "dgt-compra", poids=2)
    else:
        note("itv", "ITV", "attention", "Aucune ITV fournie.", "dgt-compra", poids=2)
    an = []
    for d in de_type("ivtm"):
        try:
            an.append(int(d.get("annee") or (_d(d.get("date")) or date.min).year))
        except (TypeError, ValueError):
            pass
    if not an or max(an) < ref.year - 1:
        note("ivtm", "Impuesto de circulación (IVTM) payé", "attention",
             "Reçu de l'année précédente non fourni : un véhicule aux impôts locaux impayés ne peut pas être transféré.", "dgt-compra", poids=2)
    else:
        note("ivtm", "Impuesto de circulación (IVTM) payé", "ok", f"Payé pour {max(an)}.", "dgt-compra", poids=2)


def demarches_import(pays, age, collection):
    """Pièces à obtenir après l'achat pour l'immatriculer en France (non notées dans le score)."""
    if pays == "GB":
        l = [("Certificat 846 A remis par la douane au dédouanement (facture ou certificat de vente signé par le titulaire, V5C).", "douane-vehicule"),
             ("Certificat de conformité (COC) ou réception à titre isolé (RTI) à la Dreal.", "sp-etranger")]
    elif pays == "ES":
        l = [("Quitus fiscal (achat dans l'UE).", "sp-etranger"),
             ("COC ou attestation d'identification, sinon réception à titre isolé (RTI).", "sp-etranger")]
    else:
        return []
    if collection or (age is not None and age >= COLLECTION_ANS):
        l.append(("Pour une carte grise de collection : attestation du constructeur ou de la FFVE (30 ans et plus).", "sp-collection"))
    return [{"texte": t, "source": s} for t, s in l]


def a_faire(pays):
    l = ["Comparer le VIN du dossier au VIN frappé sur la caisse et à la plaque constructeur, photo à l'appui.",
         "Voir les originaux (pas seulement des scans) avant de payer ; payer par virement, jamais en espèces."]
    if pays == "FR":
        l.append("Demander le code de partage HistoVec (histovec.interieur.gouv.fr) : propriétaires, sinistres, kilométrage au CT.")
    elif pays == "GB":
        l += ["Vérifier le filigrane « DVL » du V5C.", "Comparer l'historique MOT officiel (gov.uk/check-mot-history) aux relevés du dossier."]
    elif pays == "ES":
        l.append("Demander l'informe DGT complet (propriétaires, ITV, kilométrage) si le vendeur ne l'a pas fourni.")
    return l


# ---------- stockage privé (hors dépôt) ----------

EXTENSIONS = (".pdf", ".jpg", ".jpeg", ".png", ".webp", ".heic")
TAILLE_MAX = 15 * 1024 * 1024
ID_RE = re.compile(r"\d{8}-[0-9a-f]{8}")


def racine_stockage(conf=None):
    """Dossier privé des papiers : conf["dossiers"] ou ~/.vroum/dossiers. Refusé s'il est dans le dépôt."""
    r = os.path.realpath(os.path.expanduser((conf or {}).get("dossiers") or os.path.join("~", ".vroum", "dossiers")))
    depot = os.path.realpath(RACINE)
    if r == depot or r.startswith(depot + os.sep):
        raise ValueError("les papiers ne doivent pas être rangés dans le dépôt (ils finiraient sur GitHub)")
    os.makedirs(r, mode=0o700, exist_ok=True)
    return r


def _chemin(conf, did):
    if not ID_RE.fullmatch(did or ""):
        raise KeyError(did)
    return os.path.join(racine_stockage(conf), did)


def _ecrire(chemin, octets):
    fd = os.open(chemin, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(octets)


def nom_fichier(n):
    base = os.path.basename((n or "").replace("\\", "/"))
    base = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode()
    base = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._")[:80]
    if not base or os.path.splitext(base)[1].lower() not in EXTENSIONS:
        raise ValueError("fichier refusé : PDF ou photo (jpg, png, webp, heic) seulement")
    return base


def enregistrer(conf, fiche, did=None, aujourd_hui=None):
    """Crée ou met à jour un dossier ; rend son identifiant."""
    did = did or f"{(aujourd_hui or date.today()):%Y%m%d}-{secrets.token_hex(4)}"
    ch = _chemin(conf, did)
    os.makedirs(os.path.join(ch, "pieces"), mode=0o700, exist_ok=True)
    _ecrire(os.path.join(ch, "fiche.json"), json.dumps(fiche, ensure_ascii=False, indent=1).encode())
    return did


def lire(conf, did):
    with open(os.path.join(_chemin(conf, did), "fiche.json"), encoding="utf-8") as f:
        return json.load(f)


def ajouter_piece(conf, did, nom, contenu_b64):
    ch = _chemin(conf, did)
    if not os.path.isdir(ch):
        raise KeyError(did)
    n = nom_fichier(nom)
    try:
        octets = base64.b64decode(contenu_b64 or "", validate=True)
    except ValueError:
        raise ValueError("fichier illisible") from None
    if not octets or len(octets) > TAILLE_MAX:
        raise ValueError(f"fichier vide ou trop gros (max {TAILLE_MAX // 1024 // 1024} Mo)")
    _ecrire(os.path.join(ch, "pieces", n), octets)
    return n


def pieces(conf, did):
    p = os.path.join(_chemin(conf, did), "pieces")
    return sorted(os.listdir(p)) if os.path.isdir(p) else []


def chemin_piece(conf, did, nom):
    n = nom_fichier(nom)
    p = os.path.join(_chemin(conf, did), "pieces", n)
    if not os.path.isfile(p):
        raise KeyError(nom)
    return p


def lister(conf):
    r = racine_stockage(conf)
    out = []
    for did in sorted(os.listdir(r), reverse=True):
        if ID_RE.fullmatch(did) and os.path.isfile(os.path.join(r, did, "fiche.json")):
            try:
                f = lire(conf, did)
                a = verifier(f)
            except (ValueError, TypeError, AttributeError):
                out.append({"id": did, "titre": did + " (fiche illisible)", "pays": "", "verdict": "incomplet", "score": 0})
                continue
            out.append({"id": did, "titre": f.get("titre") or did, "pays": f.get("pays"), "verdict": a["verdict"], "score": a["score"]})
    return out
