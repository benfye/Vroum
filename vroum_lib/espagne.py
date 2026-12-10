"""Espagne : lecture des fiches d'annonces (coches.net, Milanuncios, Wallapop, AutoScout24.es, coches.com,
motor.es, Autocasión) et coûts propres à un achat en Espagne.

Rien ici n'appelle les sites : on lit seulement ce que le marque-page a relevé dans la page ouverte par l'utilisateur.
Libellés relevés le 10/12/2026 sur des fiches réelles (texte visible seulement). Les données cachées des pages
(JSON-LD, __NEXT_DATA__, __INITIAL_PROPS__) n'ont pas pu être vérifiées et ne sont donc pas lues.
"""
import re
from datetime import date

from .extract import _NOMBRE, _to_number, normaliser, parse_km

# --- Sources des chiffres (une seule source par constante : les valeurs vivent dans config.DEFAUT["espagne"]) ---
SOURCES = {
    "controle_technique_fr_eur": "médiane 80 € (prix-ct.com sur données ouvertes DGCCRF du 01/12/2026) : source non officielle",
    "ct_ue_age_max_mois": "contrôle technique fait dans l'UE accepté s'il a moins de 6 mois au dépôt de la carte grise (service-public.gouv.fr F34300, vérifiée le 06/02/2026 ; reconnaissance UE : F16539) : officiel ; seuil de 4 mois à l'annonce = hypothèse prudente",
    "informe_dgt_eur": "informe completo DGT, taxe 4.1 : 8,67 € en 2026 (sede.dgt.gob.es, vu le 10/12/2026) : officiel",
    "baja_export": "baja definitiva por traslado a otro país : 0 € si immatriculé en Espagne depuis 15 ans ou plus, sinon 8,67 € (sede.dgt.gob.es, 2026) : officiel",
    "itv_periodicite": "ITV annuelle au-delà de 10 ans (RD 920/2017, administracion.gob.es) ; véhicule « histórico » : tous les 2 à 4 ans (RD 892/2024) : officiel",
    "transport_zone_eur": "milieux de fourchettes publiées par des transporteurs en 2025-2026 (esyloads, Carington, AutoHolly, JUR, Macingo) : non officiel ; "
                          "sud, nord et nord-ouest sans devis publié : non vérifié, à remplacer par tes devis",
    "canaries_tva_import": "Canaries hors territoire TVA de l'UE : TVA à l'importation de 20 % sur prix + transport (douane.gouv.fr, fiche du 05/02/2021) : officiel ; "
                           "taux collection de 5,5 % depuis les Canaries : non vérifié, donc non appliqué",
}

# --- Provinces : nom, préfixe du code postal, zone de transport, autres écritures ---
_PROVINCES = [
    ("Álava", "01", "nord", "alava araba vitoria"), ("Albacete", "02", "centre", ""), ("Alicante", "03", "nord-est", "alacant elche benidorm"),
    ("Almería", "04", "sud", ""), ("Ávila", "05", "centre", ""), ("Badajoz", "06", "sud", "merida"),
    ("Baleares", "07", "baleares", "illes balears islas baleares mallorca palma de mallorca menorca ibiza"),
    ("Barcelona", "08", "nord-est", ""), ("Burgos", "09", "centre", ""), ("Cáceres", "10", "sud", ""),
    ("Cádiz", "11", "sud", "jerez de la frontera algeciras"), ("Castellón", "12", "nord-est", "castello"), ("Ciudad Real", "13", "centre", ""),
    ("Córdoba", "14", "sud", ""), ("A Coruña", "15", "nord-ouest", "la coruna coruna santiago de compostela"), ("Cuenca", "16", "centre", ""),
    ("Girona", "17", "nord-est", "gerona"), ("Granada", "18", "sud", ""), ("Guadalajara", "19", "centre", ""),
    ("Gipuzkoa", "20", "nord", "guipuzcoa san sebastian donostia"), ("Huelva", "21", "sud", ""), ("Huesca", "22", "nord-est", ""),
    ("Jaén", "23", "sud", ""), ("León", "24", "centre", ""), ("Lleida", "25", "nord-est", "lerida"), ("La Rioja", "26", "nord", "rioja logrono"),
    ("Lugo", "27", "nord-ouest", ""), ("Madrid", "28", "centre", ""), ("Málaga", "29", "sud", "marbella"), ("Murcia", "30", "sud", "cartagena"),
    ("Navarra", "31", "nord", "pamplona"), ("Ourense", "32", "nord-ouest", "orense"), ("Asturias", "33", "nord-ouest", "oviedo gijon"),
    ("Palencia", "34", "centre", ""), ("Las Palmas", "35", "canaries", "gran canaria lanzarote fuerteventura"), ("Pontevedra", "36", "nord-ouest", "vigo"),
    ("Salamanca", "37", "centre", ""), ("Santa Cruz de Tenerife", "38", "canaries", "tenerife la palma"), ("Cantabria", "39", "nord", "santander"),
    ("Segovia", "40", "centre", ""), ("Sevilla", "41", "sud", ""), ("Soria", "42", "centre", ""), ("Tarragona", "43", "nord-est", ""),
    ("Teruel", "44", "nord-est", ""), ("Toledo", "45", "centre", ""), ("Valencia", "46", "nord-est", ""), ("Valladolid", "47", "centre", ""),
    ("Bizkaia", "48", "nord", "vizcaya bilbao"), ("Zamora", "49", "centre", ""), ("Zaragoza", "50", "nord-est", ""),
    ("Ceuta", "51", "ceuta-melilla", ""), ("Melilla", "52", "ceuta-melilla", ""),
]
_VILLES_MULTI = ("palma de mallorca", "jerez de la frontera", "santiago de compostela", "san sebastian", "gran canaria", "la palma",
                 "illes balears", "islas baleares", "la coruna")
_PAR_NOM, _PAR_CP, _ZONE = {}, {}, {}
for _nom, _cp, _zone, _alias in _PROVINCES:
    _PAR_CP[_cp] = _nom
    _ZONE[_nom] = _zone
    _PAR_NOM[normaliser(_nom)] = _nom
    _reste = " " + _alias + " "
    for _v in _VILLES_MULTI:
        if " " + _v + " " in _reste:
            _PAR_NOM[_v] = _nom
            _reste = _reste.replace(" " + _v + " ", " ")
    for _v in _reste.split():
        _PAR_NOM[_v] = _nom
_NOMS_TRIES = sorted(_PAR_NOM, key=len, reverse=True)


def province(lieu):
    """Nom de province reconnu au début de `lieu` (texte libre), sinon None."""
    t = normaliser(lieu)
    for n in _NOMS_TRIES:
        if t == n or t.startswith(n + " ") or t.startswith(n + ",") or t.startswith(n + ")"):
            return _PAR_NOM[n]
    return None


def zone_transport(localisation):
    """Zone de transport d'une localisation enregistrée (« Málaga », « Marbella (Málaga) », « ES-46183 l'Eliana »)."""
    t = normaliser(localisation)
    if not t:
        return None
    m = re.search(r"\bes-(\d{2})\d{3}\b", t)
    if m and m.group(1) in _PAR_CP:
        return _ZONE[_PAR_CP[m.group(1)]]
    m = re.search(r"\(([^)]+)\)", t)
    p = (m and province(m.group(1))) or province(t)
    return _ZONE[p] if p else None


# --- Fiche ou liste ? (formes d'URL relevées le 10/12/2026) ---
_PAGES = [
    # (hôte contient, motif d'une fiche, motif d'une liste)
    ("coches.net", r"-\d{6,}-covo\.aspx", r"/segunda-mano/|/km-0/"),
    ("milanuncios.", r"-\d{7,}\.htm", r"\.htm|/anuncios/"),
    ("wallapop.", r"/item/", r"/coches-segunda-mano|/search|/app/search"),
    ("autoscout24.", r"/anuncios/", r"/lst(/|\?|$)"),
    ("coches.com", r"/ocasion-[^/]*\.htm", r"/coches-segunda-mano/"),
    ("motor.es", r"/segunda-mano/anuncio/\d+", r"/segunda-mano/"),
    ("autocasion.", r"-ref\d+", r"/coches-segunda-mano|/coches-ocasion|/coches-km0"),
]


def type_page(url):
    """« fiche », « liste » ou None (site inconnu ou forme d'URL non reconnue : on laisse passer)."""
    u = (url or "").lower()
    host = re.sub(r"^https?://", "", u).split("/")[0]
    chemin = u[u.find(host) + len(host):]
    for cle, fiche, liste in _PAGES:
        if cle in host:
            if re.search(fiche, chemin):
                return "fiche"
            if re.search(liste, chemin):
                return "liste"
            return None
    return None


# --- Lecture du texte visible d'une fiche ---
_COUPES = r"mas vehiculos del anunciante|recomendado para ti|sigue explorando|anuncios similares|coches similares|vehiculos similares|" \
          r"otros anuncios|tambien te puede interesar|tiene \d+ anuncios"
_PRIX = r"(?:€\s*" + _NOMBRE + r"|" + _NOMBRE + r"\s*(?:€|eur\b))"
_PAS_LE_PRIX = r"(financiad[oa]|financiando|antes|precio de venta nuevo|precio nuevo|reserva\w*( por)?|desde|cuota|entrada|ahorra|descuento)\W{0,12}$"
_ANNEE = r"((?:19|20)\d\d)\b"
_MOIS = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
         "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}


def _montant(m):
    v = _to_number(m.group(1) or m.group(2))
    return v if 300 <= v <= 2000000 else None


def lire_prix(t):
    """Prix comptant : le montant étiqueté « contado » d'abord, sinon le premier prix qui n'est ni financé, ni barré, ni le prix neuf."""
    for m in re.finditer(r"\b(?:precio al contado|al contado|contado)\b[^€\d]{0,40}" + _PRIX, t):
        v = _montant(m)
        if v:
            return v
    for m in re.finditer(_PRIX, t):
        if re.search(_PAS_LE_PRIX, t[max(0, m.start() - 40):m.start()]) or re.match(r"\s*(/|al|por)\s*mes", t[m.end():m.end() + 10]):
            continue
        v = _montant(m)
        if v:
            return v
    return None


def lire_annee(t):
    """Année étiquetée (« Año 1991 », « Año de fabricación », « Matriculado: 01/1992 », « 10 / 1990 Matriculación »)."""
    mois = r"(?:(?:0?[1-9]|1[0-2])\s*/\s*)?"
    for motif in (r"\b(?:ano de fabricacion|matriculad[oa]|matriculacion|ano)\s*:?\s*" + mois + _ANNEE,
                  r"\b(?:0?[1-9]|1[0-2])\s*/\s*" + _ANNEE + r"\s*matriculacion",
                  _ANNEE + r"\s*matriculacion"):
        m = re.search(motif, t)
        if m and 1950 <= int(m.group(1)) <= date.today().year:
            return int(m.group(1))
    return None


_NOMBRE_ES = r"(?<![\d.,])(\d{1,3}(?:[.,]\d{3})+|\d+)"  # en Espagne le séparateur de milliers est le point, jamais l'espace


def lire_km(t):
    for motif in (r"\b(?:kilometros|kilometraje|kms?)\s*:?\s*" + _NOMBRE_ES + r"(?!\s*(?:€|eur|cv|cc)|[.,]?\d)",
                  _NOMBRE_ES + r"\s*kms?\s*kilometraje", _NOMBRE_ES + r"\s*(?:kms?|kilometros)\b"):
        for m in re.finditer(motif, t):
            km = _to_number(m.group(1))
            if 100 <= km <= 900000:
                return int(km)
    return parse_km(t, "ES")[0]


def lire_localisation(t, titre=""):
    m = re.search(r"\bprovincia\s*:?\s*([a-z ]{3,30})", t)
    if m and province(m.group(1)):
        return province(m.group(1))
    m = re.search(r"\bes-(\d{2})\d{3}\b", t)
    if m and m.group(1) in _PAR_CP:
        return m.group(0).upper() + " (" + _PAR_CP[m.group(1)] + ")"
    for m in re.finditer(r"([a-z][a-z' ]{2,30}) \(([a-z ]{4,25})\)", t):
        if province(m.group(2)):
            return m.group(1).strip().title() + " (" + province(m.group(2)) + ")"
    for source in (normaliser(titre), t[:300]):
        m = re.search(r"(?:\beur|€) en ([a-z' ]{3,30})|\ben ([a-z' ]{3,30})\s*$", source)
        if m:
            lieu = (m.group(1) or m.group(2)).strip()
            return province(lieu) or lieu.title()
    # sans libellé (coches.com, motor.es, Autocasión) : la province est écrite juste sous le titre
    debut = t.replace(normaliser(titre), " ")[:160]
    for n in _NOMS_TRIES:
        m = re.search(r"(?<!seat )\b" + re.escape(n) + r"\b", debut)  # Seat Ibiza, León, Toledo… ne sont pas des lieux
        if m:
            return _PAR_NOM[n]
    return None


def lire_vendeur(t):
    if re.search(r"tienda profesional|vendedor:? profesional|quien vende este vehiculo\?? ?profesional|datos del vendedor.{0,60}profesional|\bprofesional es-\d{5}", t):
        return "pro"
    if re.search(r"vendedor:? particular|quien vende este vehiculo\?? ?particular|\bparticular es-\d{5}|anunciante particular", t):
        return "particulier"
    return None


def lire_itv(t):
    """État de l'ITV dit par l'annonce : {"etat": "absente"|"valide"|"recente", "echeance": (année, mois)|None} ou None."""
    if re.search(r"sin itv|no tiene itv|itv (caducada|desfavorable|negativa|sin pasar|pendiente|no pasada)", t):
        return {"etat": "absente", "echeance": None}
    if re.search(r"itv (recien pasada|recien hecha|pasada (este mes|hoy|ayer|esta semana|la semana pasada))|recien pasada (la )?itv", t):
        return {"etat": "recente", "echeance": None}
    m = re.search(r"itv\b[^.;\n]{0,25}?hasta (?:el )?(?:\d{1,2} (?:de )?)?(?:(" + "|".join(_MOIS) + r")\w* (?:de |del )?)?(20\d\d)", t)
    if m:
        return {"etat": "valide", "echeance": (int(m.group(2)), _MOIS.get(m.group(1)))}
    m = re.search(r"itv\b[^.;\n]{0,25}?hasta (?:el )?(?:\d{1,2}[/-])?(0?[1-9]|1[0-2])[/-](20\d\d)", t)
    if m:
        return {"etat": "valide", "echeance": (int(m.group(2)), int(m.group(1)))}
    if re.search(r"itv (en vigor|al dia|vigente|pasada|ok)|con itv", t):
        return {"etat": "valide", "echeance": None}
    return None


def lire_fiche(titre, description):
    """Prix comptant, année, km, localisation, type de vendeur lus dans le texte visible d'une fiche espagnole."""
    t = normaliser((titre or "") + " \n " + (description or ""))
    coupe = re.search(_COUPES, t)
    if coupe and coupe.start() > 200:
        t = t[:coupe.start()]
    return {"prix": lire_prix(t), "annee": lire_annee(t), "km": lire_km(t),
            "localisation": lire_localisation(t, titre), "vendeur_type": lire_vendeur(t)}


# --- Coûts propres à l'Espagne ---
def _itv_reconnue_en_france(itv, aujourdhui):
    """L'ITV est annuelle après 10 ans. Le contrôle doit avoir moins de 6 mois au dépôt de la carte grise
    (service-public F34300). Décision du 10/12/2026 (expert import) : exonérer seulement si l'ITV a 4 mois ou moins
    à la date de l'annonce (échéance à 8 mois ou plus), pour laisser le temps de l'achat, du transport et du quitus."""
    if not itv:
        return False
    if itv["etat"] == "recente":
        return True
    if itv["etat"] == "valide" and itv["echeance"] and itv["echeance"][1]:
        an, mois = itv["echeance"]
        return (an - aujourdhui.year) * 12 + (mois - aujourdhui.month) >= 8
    return False


def couts(a, conf, transport_defaut, aujourdhui=None):
    """Lignes de coût à ajouter au détail pour une voiture achetée en Espagne (transport par zone, démarches, contrôle technique)."""
    e = conf["espagne"]
    aujourdhui = aujourdhui or date.today()
    d = {}
    zone = zone_transport(a.get("localisation"))
    if zone in e["transport_zone_eur"]:
        d["transport"] = e["transport_zone_eur"][zone]
        d["note_transport"] = f"camion depuis la zone {zone} ({a.get('localisation')}) : estimation, remplace par ton devis"
    else:
        d["transport"] = transport_defaut
        d["note_transport"] = "province inconnue : forfait Espagne" if zone is None else \
            "Ceuta ou Melilla : hors territoire douanier de l'UE, droits de douane et transport non chiffrés"
    if zone == "canaries":
        d["taxes_import"] = round(((a.get("prix_eur") or 0) + d["transport"]) * e["canaries_tva_import"])
        d["note_taxes"] = "Canaries : hors territoire TVA de l'UE, TVA à l'importation de 20 % sur prix + transport (douane.gouv.fr)"
    d["demarches_espagne"] = round(e["informe_dgt_eur"])
    itv = lire_itv(normaliser((a.get("titre") or "") + " " + (a.get("description") or "")))
    if _itv_reconnue_en_france(itv, aujourdhui):
        d["note_ct"] = "ITV de moins de 6 mois d'après l'annonce : reconnue en France, pas de contrôle technique à repasser (à vérifier sur le rapport)"
    else:
        d["controle_technique"] = e["controle_technique_fr_eur"]
        raison = {None: "ITV non mentionnée", "absente": "sans ITV valide (transport par camion obligatoire)",
                  "valide": "ITV valide mais sans preuve qu'elle a moins de 6 mois"}[itv and itv["etat"]]
        d["note_ct"] = raison + " : contrôle technique français compté"
    return d
