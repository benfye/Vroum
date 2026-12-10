"""Normalisation d'une annonce brute et imports (CSV, page capturée par le marque-page)."""
import csv
import json
import re

from . import espagne, extract
from .db import enregistrer
from .score import en_eur


def normaliser_annonce(brut, fiches, conf):
    """brut : dict avec au moins url et titre ; le reste est déduit du texte si absent."""
    a = {k: v for k, v in brut.items() if v not in (None, "")}
    a["url"] = a["url"].strip()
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
    if not a.get("prix"):
        a["prix"], dev = extract.parse_prix(texte)
        a.setdefault("devise", dev)
    a["prix"] = float(a["prix"]) if a.get("prix") else None
    a.setdefault("devise", "GBP" if a["pays"] == "GB" else "EUR")
    a["prix_eur"] = en_eur(a["prix"], a["devise"], conf)
    if not a.get("annee"):
        a["annee"] = extract.parse_annee(texte)
    else:
        a["annee"] = int(a["annee"])
    if not a.get("km"):
        a["km"], a["km_unite"] = extract.parse_km(texte, a["pays"])
    else:
        a["km"] = int(float(a["km"]))
    a["conduite"] = a.get("conduite") or extract.conduite(texte, a["pays"])
    fiche, version = extract.detecter_modele(texte, fiches)
    a["modele_id"] = fiche["id"] if fiche else None
    a["version"] = version["cle"] if version else None
    if a["pays"] == "GB" and not a.get("immat"):
        a["immat"] = extract.parse_immat_uk(texte)
    if a.get("photos") is not None:
        a["photos"] = int(a["photos"])
    return a


def garder(a, conf):
    """Filtre : modèle reconnu, prix plausible (pas une pièce détachée)."""
    if a.get("page") == "liste":
        return False, "page de liste ou annonce expirée : ouvre la fiche d'une annonce puis reclique sur « + Vroum »"
    if not a.get("modele_id"):
        return False, "modèle non reconnu"
    if a.get("prix_eur") and a["prix_eur"] < conf["prix_min_eur"]:
        return False, "prix trop bas pour une voiture entière (pièce ?)"
    t = extract.normaliser(a.get("titre"))
    if re.search(r"\b(piece|pieces|parts|spares|jante|jantes|wheels?|phare|headlight|manuel|manual book|brochure|miniature|1:18|1/18|1:43|maqueta|llantas|recambios|badge|emblem|calandre)\b", t) and not re.search(r"spares or repairs", t):
        return False, "pièce ou objet, pas une voiture"
    return True, ""


def importer_csv(con, chemin, fiches, conf):
    n, ignores = 0, []
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        for ligne in csv.DictReader(f):
            if not ligne.get("url"):
                continue
            a = normaliser_annonce(ligne, fiches, conf)
            ok, raison = garder(a, conf)
            if ok:
                enregistrer(con, a)
                n += 1
            else:
                ignores.append((ligne.get("titre"), raison))
    return n, ignores


def depuis_capture(capture, fiches, conf):
    """Transforme ce qu'envoie le marque-page (JSON-LD + texte de la page) en annonce brute."""
    brut = {"url": capture.get("url"), "titre": capture.get("titre"), "description": capture.get("texte", "")[:8000],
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
                v = float(str(odo["value"]).replace(",", "."))
                unite = (odo.get("unitCode") or odo.get("unitText") or "").upper()
                brut["km"] = round(v * extract.MILES_KM) if unite in ("SMI", "MI", "MILES") else v
            date = item.get("vehicleModelDate") or item.get("productionDate") or item.get("dateVehicleFirstRegistered")
            if date and re.match(r"\d{4}", str(date)):
                brut["annee"] = int(str(date)[:4])
            img = item.get("image")
            if isinstance(img, list) and brut.get("photos") is None:
                brut["photos"] = len(img)
    if not brut.get("prix") and capture.get("prix_meta"):
        brut["prix"], brut["devise"] = capture.get("prix_meta"), capture.get("devise_meta")
    return normaliser_annonce(brut, fiches, conf)
