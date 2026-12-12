"""Normalisation d'une annonce brute et imports (CSV, page capturée par le marque-page)."""
import csv
import io
import json
import re

from . import espagne, extract
from .db import enregistrer
from .score import en_eur


def _nombre(valeur):
    """Nombre saisi à la main (« 6 900 € », « 7.500 », « 73,000 », « 1994.0 ») ; None s'il est illisible."""
    if isinstance(valeur, (int, float)) and not isinstance(valeur, bool):
        return float(valeur)
    m = re.search(r"\d[\d .,\u00a0\u202f]*", str(valeur or ""))
    if not m:
        return None
    s = re.sub(r"[\u00a0\u202f]", " ", m.group()).strip(" .,")
    if re.fullmatch(r"\d{1,3}(?:[ .,]\d{3})+", s):
        return float(re.sub(r"[ .,]", "", s))
    s = re.sub(r"[ .,](?=\d{3}(?:[ .,]|$))", "", s).replace(",", ".").replace(" ", "")
    try:
        return float(s)
    except ValueError:
        return None


def _devise_du_prix(valeur):
    t = str(valeur).upper()
    if "₩" in t or "KRW" in t or "원" in t:
        return "KRW"
    if "¥" in t or "￥" in t or "JPY" in t or "円" in t:
        return "JPY"
    return "GBP" if "£" in t or "GBP" in t else "EUR" if "€" in t or "EUR" in t else None


def normaliser_annonce(brut, fiches, conf):
    """brut : dict avec au moins url et titre ; le reste est déduit du texte si absent ou illisible."""
    a = {k: v for k, v in brut.items() if v not in (None, "")}
    a["url"] = a["url"].strip()
    if a.get("pays"):
        a["pays"] = {"UK": "GB"}.get(str(a["pays"]).strip().upper(), str(a["pays"]).strip().upper())
    texte = (a.get("titre") or "") + " \n " + (a.get("description") or "")
    a.setdefault("pays", extract.pays_depuis_url(a["url"]) or "autre")
    a.setdefault("source", extract.source_depuis_url(a["url"]))
    if a["pays"] == "ES":  # libellés des fiches espagnoles : prix comptant, année, km, province, vendeur
        fiche = espagne.lire_fiche(a.get("titre"), a.get("description"))
        if fiche.pop("prix_sur"):
            a["prix"] = fiche["prix"]  # le prix étiqueté « contado » prime sur les données cachées de la page (souvent le prix financé)
        elif isinstance(a.get("prix"), str) and re.fullmatch(r"\d{1,3}(\.\d{3})+", a["prix"].strip()):
            a["prix"] = a["prix"].replace(".", "")  # « 10.900 » : le point sépare les milliers
        for k, v in fiche.items():
            if v is not None and not a.get(k):
                a[k] = v
    if isinstance(a.get("prix"), str) and ("만" in a["prix"] or "万" in a["prix"]):  # « 1,250만원 », « 85万円 » : dix mille
        a["prix"], a["devise"] = extract.parse_prix(a["prix"])
    if isinstance(a.get("prix"), str):
        if _devise_du_prix(a["prix"]):
            a.setdefault("devise", _devise_du_prix(a["prix"]))
    a["prix"] = _nombre(a.get("prix")) or None
    if not a["prix"]:
        a["prix"], dev = extract.parse_prix(texte)
        if dev:
            a.setdefault("devise", dev)
    a.setdefault("devise", {"GB": "GBP", "KR": "KRW", "JP": "JPY"}.get(a["pays"], "EUR"))
    a["prix_eur"] = en_eur(a["prix"], a["devise"], conf)
    annee = _nombre(a.get("annee"))
    a["annee"] = int(annee) if annee and 1900 <= annee <= 2100 else extract.parse_annee(texte)
    km = _nombre(a.get("km"))
    if km:
        a["km"] = int(km)
    else:
        a["km"], a["km_unite"] = extract.parse_km(texte, a["pays"])
    a["conduite"] = a.get("conduite") or extract.conduite(texte, a["pays"])
    fiche, version = extract.detecter_modele(texte, fiches)
    a["modele_id"] = fiche["id"] if fiche else None
    a["version"] = version["cle"] if version else None
    if a["pays"] == "GB" and not a.get("immat"):
        a["immat"] = extract.parse_immat_uk(texte)
    if a.get("photos") is not None:
        photos = _nombre(a["photos"])
        a["photos"] = int(photos) if photos is not None else None
    return a


_ROUES = r"(?:jantes?|wheels?|llantas)"  # souvent citées dans le titre d'une voiture entière
_OBJET = (r"\b(?:pieces?|parts|spares|phares?|headlights?|manuel|recambios|badge|emblem|calandre|brochure|miniature|maqueta"
          r"|manual book|1[:/](?:18|24|43))\b")


def garder(a, conf):
    """Filtre : modèle reconnu, prix plausible, et pas une pièce ni un objet.

    Un mot de pièce ou d'objet dans le titre suffit à refuser (phare, brochure, miniature 1/43…), sauf les roues,
    refusées seulement quand elles sont le sujet du titre : en tête (« Jantes alu Honda Prelude ») ou devant
    « pour / for / para ». « BMW E30 325i BBS wheels » reste une voiture.
    """
    if a.get("page") == "liste":
        return False, "page de liste ou annonce expirée : ouvre la fiche d'une annonce puis reclique sur « + Vroum »"
    if not a.get("modele_id"):
        return False, "modèle non reconnu"
    if a.get("prix_eur") and a["prix_eur"] < conf["prix_min_eur"]:
        return False, "prix trop bas pour une voiture entière (pièce ?)"
    t = extract.normaliser(a.get("titre"))
    debut = re.sub(r"^(?:(?:(?:lot|set|juego|paire|pair|jeu)(?: de| of)?|\d+ ?x?) )+", "", t)
    roues = re.match(_ROUES + r"\b", debut) or re.search(r"\b" + _ROUES + r" (?:pour|for|para|fits?)\b", t)
    if roues or (re.search(_OBJET, t) and not re.search(r"spares or repairs", t)):
        return False, "pièce ou objet, pas une voiture"
    return True, ""


def _lire_csv(chemin):
    """Lignes d'un CSV en UTF-8 ou, à défaut, en cp1252 (Excel sous Windows) ; séparateur « , » ou « ; »."""
    with open(chemin, "rb") as f:
        brut = f.read()
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        texte = brut.decode("cp1252")
    entete = texte.split("\n", 1)[0]
    lecteur = csv.DictReader(io.StringIO(texte, newline=""), delimiter=";" if entete.count(";") > entete.count(",") else ",")
    colonnes = [c.strip().lower() for c in lecteur.fieldnames or []]
    if colonnes and "url" not in colonnes:
        raise ValueError(f"{chemin} : colonne « url » absente (colonnes lues : {', '.join(colonnes)}). "
                         "Attendu au moins url et titre, puis prix, devise, pays, annee, km, description.")
    lecteur.fieldnames = colonnes
    return lecteur


def importer_csv(con, chemin, fiches, conf):
    """Importe un CSV. Renvoie (nombre importé, [(titre, raison)] des lignes écartées) ; une ligne illisible n'arrête rien."""
    n, ignores = 0, []
    for ligne in _lire_csv(chemin):
        ligne = {k: v for k, v in ligne.items() if k}
        if not ligne.get("url"):
            continue
        try:
            a = normaliser_annonce(ligne, fiches, conf)
        except (ValueError, TypeError, KeyError) as e:
            ignores.append((ligne.get("titre"), f"ligne illisible : {e}"))
            continue
        ok, raison = garder(a, conf)
        if ok:
            enregistrer(con, a)
            n += 1
        else:
            ignores.append((ligne.get("titre"), raison))
    return n, ignores


def depuis_capture(capture, fiches, conf):
    """Transforme ce qu'envoie le marque-page (JSON-LD + texte de la page) en annonce brute."""
    brut = {"url": capture.get("url"), "titre": capture.get("titre"), "description": str(capture.get("texte") or "")[:8000],
            "photos": capture.get("photos")}
    adresse = str(capture.get("adresse") or "").split("#")[0]
    if extract.pays_depuis_url(brut["url"] or adresse) == "ES":
        # coches.com : l'identifiant de l'annonce est dans ?id=, que l'adresse canonique peut perdre
        if "coches.com" in adresse and "id=" in adresse:
            brut["url"] = adresse
        if espagne.type_page(adresse or brut["url"]) == "liste":
            brut["page"] = "liste"
        onglet = capture.get("onglet")
        if isinstance(onglet, str) and onglet != brut["titre"]:  # le titre d'onglet porte souvent prix, année et ville
            brut["description"] = onglet + "\n" + brut["description"]
    for bloc in capture.get("jsonld", []) or []:
        try:
            d = json.loads(bloc) if isinstance(bloc, str) else bloc
        except ValueError:
            continue
        if not isinstance(d, (dict, list)):
            continue
        for item in (d if isinstance(d, list) else d.get("@graph", [d])):
            if not isinstance(item, dict):
                continue
            types = item.get("@type")
            types = types if isinstance(types, list) else [types]
            if not any(t in ("Car", "Vehicle", "Product", "Offer", "IndividualProduct") for t in types):
                continue
            brut["titre"] = item.get("name") or brut["titre"]
            if item.get("description"):
                brut["description"] = item["description"] + "\n" + brut["description"]
            off = item.get("offers") or {}
            off = off[0] if isinstance(off, list) and off else off
            if isinstance(off, dict) and off.get("price"):
                brut["prix"], brut["devise"] = off.get("price"), off.get("priceCurrency")
            odo = item.get("mileageFromOdometer")
            if isinstance(odo, dict) and odo.get("value"):
                v = _nombre(odo["value"])
                unite = str(odo.get("unitCode") or odo.get("unitText") or "").upper()
                if v:
                    miles = unite in ("SMI", "MI", "MILES")
                    brut["km"] = round(v * extract.MILES_KM) if miles else v
                    if miles or unite in ("KMT", "KM"):
                        brut["km_unite"] = "miles" if miles else "km"
            date = item.get("vehicleModelDate") or item.get("productionDate") or item.get("dateVehicleFirstRegistered")
            if date and re.match(r"\d{4}", str(date)):
                brut["annee"] = int(str(date)[:4])
            img = item.get("image")
            if isinstance(img, list) and brut.get("photos") is None:
                brut["photos"] = len(img)
    if not brut.get("prix") and capture.get("prix_meta"):
        brut["prix"], brut["devise"] = capture.get("prix_meta"), capture.get("devise_meta")
    return normaliser_annonce(brut, fiches, conf)
