"""Espagne : lecture des fiches d'annonces (coches.net, Milanuncios, Wallapop, AutoScout24.es, coches.com,
motor.es, Autocasión) et coûts propres à un achat en Espagne.

Rien ici n'appelle les sites : on lit seulement ce que le marque-page a relevé dans la page ouverte par l'utilisateur.
Libellés relevés le 10/12/2026 sur des fiches réelles (texte visible seulement). Les données cachées des pages
(JSON-LD, __NEXT_DATA__, __INITIAL_PROPS__) n'ont pas pu être vérifiées et ne sont donc pas lues.
"""
import re
from datetime import date

from .extract import MILES_KM, normaliser, parse_annee, parse_km
from .signaux import _trouve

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
    ("Baleares", "07", "baleares", "illes balears islas baleares mallorca palma de mallorca palma menorca ibiza"),
    ("Barcelona", "08", "nord-est", "hospitalet badalona sabadell terrassa mataro"), ("Burgos", "09", "centre", ""), ("Cáceres", "10", "sud", ""),
    ("Cádiz", "11", "sud", "jerez de la frontera jerez algeciras"), ("Castellón", "12", "nord-est", "castello"), ("Ciudad Real", "13", "centre", ""),
    ("Córdoba", "14", "sud", ""), ("A Coruña", "15", "nord-ouest", "la coruna coruna santiago de compostela"), ("Cuenca", "16", "centre", ""),
    ("Girona", "17", "nord-est", "gerona"), ("Granada", "18", "sud", ""), ("Guadalajara", "19", "centre", ""),
    ("Gipuzkoa", "20", "nord", "guipuzcoa san sebastian donostia"), ("Huelva", "21", "sud", ""), ("Huesca", "22", "nord-est", ""),
    ("Jaén", "23", "sud", ""), ("León", "24", "centre", ""), ("Lleida", "25", "nord-est", "lerida"), ("La Rioja", "26", "nord", "rioja logrono"),
    ("Lugo", "27", "nord-ouest", ""), ("Madrid", "28", "centre", "getafe mostoles leganes fuenlabrada alcorcon alcobendas"), ("Málaga", "29", "sud", "marbella"), ("Murcia", "30", "sud", "cartagena"),
    ("Navarra", "31", "nord", "pamplona"), ("Ourense", "32", "nord-ouest", "orense"), ("Asturias", "33", "nord-ouest", "oviedo gijon"),
    ("Palencia", "34", "centre", ""), ("Las Palmas", "35", "canaries", "gran canaria lanzarote fuerteventura"), ("Pontevedra", "36", "nord-ouest", "vigo"),
    ("Salamanca", "37", "centre", ""), ("Santa Cruz de Tenerife", "38", "canaries", "tenerife la palma"), ("Cantabria", "39", "nord", "santander"),
    ("Segovia", "40", "centre", ""), ("Sevilla", "41", "sud", ""), ("Soria", "42", "centre", ""), ("Tarragona", "43", "nord-est", ""),
    ("Teruel", "44", "nord-est", ""), ("Toledo", "45", "centre", ""), ("Valencia", "46", "nord-est", "torrent gandia paterna sagunto"), ("Valladolid", "47", "centre", ""),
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
    m = re.search(r"\b(?:es-)?(\d{2})\d{3}\b", t)  # code postal : ses deux premiers chiffres sont la province
    if m and m.group(1) in _PAR_CP:
        return _ZONE[_PAR_CP[m.group(1)]]
    m = re.search(r"\(([^)]+)\)", t)
    p = (m and province(m.group(1))) or province(t)
    return _ZONE[p] if p else None


# --- Fiche ou liste ? (formes d'URL relevées le 10/12/2026) ---
_PAGES = [
    # (hôte, motif d'une fiche, motif d'une liste ; None = forme de fiche vérifiée, tout le reste du site est refusé)
    (r"coches\.net", r"-\d{6,}-covo\.aspx", None),
    (r"milanuncios\.com", r"-\d{7,}\.htm", None),
    (r"wallapop\.com", r"/item/", None),
    (r"coches\.com", r"/ocasion-[^/]*\.htm", None),
    (r"autocasion\.com", r"-ref\d+", None),
    # forme de fiche non vérifiée : on ne refuse que les listes sûres
    (r"autoscout24\.es", r"/anuncios/", r"/lst(/|\?|$)"),
    (r"motor\.es", r"/segunda-mano/anuncio/\d+", r"/segunda-mano/"),
]


def type_page(url):
    """« fiche », « liste » ou None (site inconnu ou forme d'URL non reconnue : on laisse passer)."""
    u = re.sub(r"^https?://", "", str(url or "").lower())
    host, _, chemin = u.partition("/")
    host = host.split(":")[0]
    for cle, fiche, liste in _PAGES:
        if re.search(r"(^|\.)" + cle + "$", host):
            if re.search(fiche, "/" + chemin):
                return "fiche"
            if liste is None or re.search(liste, "/" + chemin):
                return "liste"
            return None
    return None


# --- Lecture du texte visible d'une fiche ---
_COUPES = r"mas vehiculos del anunciante|recomendado para ti|sigue explorando|anuncios similares|coches similares|vehiculos similares|" \
          r"otros anuncios|tambien te puede interesar|tiene \d+ anuncios"
# Nombres à l'espagnole : point pour les milliers, virgule pour les centimes
_MONTANT = r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+|\d+)(?:,\d{1,2})?(?![\d.])"
_PRIX = r"(?:€\s*" + _MONTANT + r"|" + _MONTANT + r"\s*(?:€|euros?\b|eur\b))"
_PAS_PRIX_AVANT = r"(financiad|financiando|antes|precio (de venta )?nuevo|reserva|senal|gastad|invertid|cuota|entrada|ahorr|descuento|" \
                  r"desde|transferencia|rebaja de|menos de|mas de)[^€.;!?]{0,25}$"
_PAS_PRIX_APRES = r"\s*(financiad|/ ?mes|al mes|por mes|mensual|en facturas|de (senal|reserva|entrada|descuento)|menos)"
_ANNEE = r"((?:19|20)\d\d)\b"
_MOIS = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
         "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}


def _montant(m):
    v = float((m.group(1) or m.group(2)).replace(".", ""))
    return v if 300 <= v <= 2000000 else None


def prix_candidats(t):
    """(prix étiquetés « contado », autres prix plausibles) dans l'ordre du texte, sans le financé, le barré, les acomptes."""
    contado = [v for v in (_montant(m) for m in re.finditer(r"\b(?:precio al contado|al contado|contado)\b[^€\d]{0,40}" + _PRIX, t)) if v]
    # « X € financiado Y € » : impossible de savoir quel prix le mot qualifie ; le prix financé est le plus bas des deux
    exclus, paires = set(), set()
    for m in re.finditer(_PRIX + r"\s*financiad\w*\s*(?=" + _PRIX + ")", t):
        suivant = re.match(_PRIX, t[m.end():])
        v1, v2 = _montant(m), _montant(suivant)
        if v1 and v2:
            paires.update((m.start(), m.end()))
            exclus.add(m.start() if v1 < v2 else m.end())
    autres, borne = [], 0
    for m in re.finditer(_PRIX, t):
        if m.start() in paires:
            if m.start() in exclus:
                continue
        else:
            apres = re.match(_PAS_PRIX_APRES, t[m.end():m.end() + 14])
            if apres:  # « 199 €/mes », « 9.900 € financiado » : ce libellé qualifie ce prix-ci, pas le suivant
                borne = m.end() + apres.end()
                continue
            if re.search(_PAS_PRIX_AVANT, t[max(borne, m.start() - 45):m.start()]):
                continue
        v = _montant(m)
        if v and v not in autres:
            autres.append(v)
    return contado, autres


def lire_prix(t):
    """(prix, sûr) : le montant étiqueté « contado » d'abord (sûr), sinon le premier prix plausible, sinon « Precio: 5.000 »."""
    contado, autres = prix_candidats(t)
    if contado:
        return contado[0], True
    if autres:
        return autres[0], False
    m = re.search(r"\bprecio\s*:?\s*" + _MONTANT, t)
    if m and 300 <= float(m.group(1).replace(".", "")) <= 2000000:
        return float(m.group(1).replace(".", "")), False
    return None, False


def lire_annee(t):
    """Année étiquetée (« Año 1991 », « Matriculado: 01/1992 », « 10 / 1990 Matriculación »), sinon année du texte
    une fois retirées les dates qui ne sont pas celle de la voiture (publication, « desde 1990 », ITV, garantie)."""
    mois = r"(?:(?:0?[1-9]|1[0-2])\s*/\s*)?"
    for motif in (r"\b(?:ano de fabricacion|matriculad[oa]|matriculacion|ano)\s*:?\s*" + mois + _ANNEE,
                  r"\b(?:0?[1-9]|1[0-2])\s*/\s*" + _ANNEE + r"\s*matriculacion",
                  _ANNEE + r"\s*matriculacion"):
        m = re.search(motif, t)
        if m and 1950 <= int(m.group(1)) <= date.today().year:
            return int(m.group(1))
    propre = re.sub(r"(publicado|editado|actualizado|renovado)( el)? [\d/ -]+|desde( el)?( ano)? (19|20)\d\d|"
                    r"(itv|garantia|revision|correa|distribucion|embrague|pintad[oa]|restaurad[oa])[^.;]{0,30}?(19|20)\d\d", " ", t)
    annee = parse_annee(propre)
    if annee:
        return annee
    m = re.search(r"\b(?:del|ano) (?:ano )?'?([789]\d)\b", propre)
    return 1900 + int(m.group(1)) if m else None


_KM = r"(?<![\d.,])(\d{1,3}(?:[.,]\d{3})+|\d{1,3} \d{3}(?! ?\d)|\d+)(?![\d.])"  # milliers : point, parfois virgule ou espace


def _km(texte_nombre, mil=False):
    km = float(re.sub(r"[ .,]", "", texte_nombre)) * (1000 if mil else 1)
    return int(km) if 100 <= km <= 900000 else None


def lire_km(t):
    """Kilométrage étiqueté d'abord ; sinon le plus grand « N km » du texte (les autres sont des entretiens : « correa a los 150.000 km »)."""
    for motif in (r"\b(?:kilometros|kilometraje|kms?)(?: reales)?\s*:?\s*" + _KM + r"(?!\s*(?:€|eur|cv|cc))", _KM + r"\s*kms?\s*kilometraje"):
        for m in re.finditer(motif, t):
            if _km(m.group(1)):
                return _km(m.group(1))
    trouves = []
    for m in re.finditer(_KM + r"\s*(mil\s*)?(kms?|kilometros|millas)\b", t):
        if re.search(r"(cada|garantia( de)?|hasta|autonomia( de)?|a los|con|hace|ultimos|primeros) $", t[max(0, m.start() - 14):m.start()]):
            continue
        km = _km(m.group(1), bool(m.group(2)))
        if km and m.group(3) == "millas":
            km = int(round(km * MILES_KM))
        if km:
            trouves.append(km)
    if trouves:
        return max(trouves)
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
    # sans libellé (coches.com, motor.es, Autocasión) : le lieu est écrit juste sous le titre ; on prend le premier rencontré
    debut = t.replace(normaliser(titre), " ")[:160]
    places = []
    for n in _NOMS_TRIES:
        m = re.search(r"(?<!seat )(?<!azul )(?<!rojo )(?<!gris )(?<!verde )\b" + re.escape(n) + r"\b", debut)  # Seat Ibiza, « azul valencia »…
        if m:
            places.append((m.start(), -len(n), _PAR_NOM[n]))
    return min(places)[2] if places else None


def lire_vendeur(t):
    if re.search(r"tienda profesional|vendedor:? profesional|quien vende este vehiculo\?? ?profesional|datos del vendedor.{0,60}profesional|\bprofesional es-\d{5}", t):
        return "pro"
    if re.search(r"vendedor:? particular|quien vende este vehiculo\?? ?particular|\bparticular es-\d{5}|anunciante particular", t):
        return "particulier"
    return None


def lire_itv(t):
    """État de l'ITV dit par l'annonce : {"etat": "absente"|"valide"|"recente", "echeance": (année, mois)|None} ou None."""
    if re.search(r"sin (la )?itv|no tiene (la )?itv|(le )?falta (pasar )?(la )?itv|itv (caducada|desfavorable|negativa|sin pasar|pendiente|no pasada|vencida)|sin pasar (la )?itv", t):
        return {"etat": "absente", "echeance": None}
    if re.search(r"itv (recien pasada|recien hecha|pasada (este mes|hoy|ayer|esta semana|la semana pasada))|recien pasada (la )?itv", t):
        return {"etat": "recente", "echeance": None}
    contexte = r"(?:proxima itv|itv)\b[^.;]{0,25}?(?:hasta|vence|caduca|valida|vigor|:)[^.;\d]{0,12}?"
    m = re.search(contexte + r"(?:\d{1,2} (?:de )?)?(" + "|".join(_MOIS) + r")\w* (?:de |del )?(20\d\d)", t)
    if m:
        return {"etat": "valide", "echeance": (int(m.group(2)), _MOIS[m.group(1)])}
    m = re.search(contexte + r"(?:\d{1,2}[/-])?(0?[1-9]|1[0-2])[/-](20\d\d|\d\d)\b", t)
    if m:
        an = int(m.group(2))
        return {"etat": "valide", "echeance": (an if an > 100 else 2000 + an, int(m.group(1)))}
    m = re.search(contexte + r"(20\d\d)\b", t)
    if m:
        return {"etat": "valide", "echeance": (int(m.group(1)), None)}
    if re.search(r"itv (en vigor|al dia|vigente|pasada|ok)|con itv", t):
        return {"etat": "valide", "echeance": None}
    return None


def _texte(titre, description):
    t = normaliser((titre or "") + " \n " + (description or ""))
    coupe = re.search(_COUPES, t)
    return t[:coupe.start()] if coupe and coupe.start() > 200 else t


def lire_fiche(titre, description):
    """Prix comptant, année, km, localisation, type de vendeur lus dans le texte visible d'une fiche espagnole."""
    t = _texte(titre, description)
    prix, sur = lire_prix(t)
    return {"prix": prix, "prix_sur": sur, "annee": lire_annee(t), "km": lire_km(t),
            "localisation": lire_localisation(t, titre), "vendeur_type": lire_vendeur(t)}


# --- Signaux propres à l'Espagne (ajoutés à ceux de signaux.py) ---
_HISTORICO = r"matricula historica|vehiculo historico|matriculad[oa] como historic[oa]|placas? historicas?"
_REGLES = [
    ("es-precinto", "bloquant", 55, "Voiture sous scellés (precinto) : la radiation pour export (baja) est refusée par la DGT", r"precint"),
    ("es-pour-pieces", "bloquant", 50, "Vendue pour pièces (despiece, desguace)", r"despiece|para (el )?desguace"),
    ("es-km-non-reels", "fort", 30, "Kilométrage non réel ou compteur en panne d'après l'annonce",
     r"(km|kms|kilometros|kilometraje) no (son )?reales|no son (los )?(km|kilometros) reales|(marcador|cuentakilometros|cuenta kilometros) (parado|roto|no funciona|averiado)"),
    ("es-baja", "fort", 25, "Voiture radiée (baja temporal ou « de baja ») : ne peut pas rouler, ITV à repasser, camion obligatoire",
     r"baja temporal|dad[oa] de baja|esta de baja"),
    ("es-importee", "faible", 5, "Voiture importée en Espagne : historique à reconstituer, date de première immatriculation d'origine à prouver "
                                  "(seuil des 30 ans), radiation payante si moins de 15 ans d'immatriculation espagnole",
     r"\bimportad[oa]\b|de importacion|matriculad[oa] en espana en (19|20)\d\d"),
    ("es-historico", "faible", 0, "Matrícula histórica : l'ITV n'est plus annuelle (tous les 2 à 4 ans), elle peut dater de plus de 6 mois ; "
                                   "prévoir un contrôle technique en France", _HISTORICO),
]


def alertes(a):
    """Alertes propres à une annonce espagnole : pièges du pays, prix ambigu, rappel du rapport DGT."""
    t = _texte(a.get("titre"), a.get("description"))
    out = [{"code": c, "gravite": g, "poids": p, "message": msg} for c, g, p, msg, motif in _REGLES if _trouve(motif, t)]
    contado, autres = prix_candidats(t)
    if not contado and len(autres) > 1:
        liste = ", ".join(f"{v:,.0f} €".replace(",", " ") for v in autres[:4])
        out.append({"code": "es-prix-ambigu", "gravite": "faible", "poids": 5,
                    "message": f"Plusieurs prix sur la page ({liste}) sans libellé « contado » : vérifie le prix retenu sur l'annonce"})
    if zone_transport(a.get("localisation")) == "ceuta-melilla":
        out.append({"code": "es-ceuta-melilla", "gravite": "fort", "poids": 30,
                    "message": "Ceuta ou Melilla : hors territoire douanier de l'UE, droits de douane, TVA et traversée non chiffrés ; coût rendu sous-estimé"})
    out.append({"code": "es-informe-dgt", "gravite": "info", "poids": 0,
                "message": "Avant tout acompte, demande au vendeur l'informe completo de la DGT (8,67 €) : charges, reserva de dominio, "
                           "embargo, historique des ITV et kilométrage relevé"})
    return out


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


_ZONES_SANS_DEVIS = ("sud", "nord", "nord-ouest")


def couts(a, conf, transport_defaut, aujourdhui=None):
    """Lignes de coût à ajouter au détail pour une voiture achetée en Espagne (transport par zone, démarches, contrôle technique)."""
    e = conf["espagne"]
    aujourdhui = aujourdhui or date.today()
    d = {}
    zone = zone_transport(a.get("localisation"))
    if zone in e["transport_zone_eur"]:
        d["transport"] = e["transport_zone_eur"][zone]
        source = "extrapolé, aucun devis publié pour cette zone" if zone in _ZONES_SANS_DEVIS else "prix publiés par des transporteurs en 2025-2026, non officiel"
        d["note_transport"] = f"camion depuis la zone {zone} ({a.get('localisation')}) : {source} ; remplace par ton devis"
    else:
        d["transport"] = transport_defaut
        d["note_transport"] = {None: "province inconnue : forfait Espagne (non officiel) ; remplace par ton devis",
                               "ceuta-melilla": "Ceuta ou Melilla : droits de douane, TVA et traversée non chiffrés, forfait Espagne par défaut"}.get(
            zone, f"zone {zone} sans tarif dans la configuration : forfait Espagne")
    if zone == "canaries":
        d["taxes_import"] = round(((a.get("prix_eur") or 0) + d["transport"]) * e["canaries_tva_import"])
        d["note_taxes"] = "Canaries : hors territoire TVA de l'UE, TVA à l'importation de 20 % sur prix + transport (douane.gouv.fr, fiche du 05/02/2021)"
    d["demarches_espagne"] = round(e["informe_dgt_eur"])
    t = normaliser((a.get("titre") or "") + " " + (a.get("description") or ""))
    itv = lire_itv(t)
    historico = bool(re.search(_HISTORICO, t))
    if _itv_reconnue_en_france(itv, aujourdhui) and not historico:
        d["note_ct"] = "ITV de 4 mois ou moins d'après l'annonce : reconnue en France si elle a moins de 6 mois au dépôt de la carte grise (service-public.gouv.fr F34300), " \
                       "pas de contrôle technique compté ; à vérifier sur le rapport d'ITV"
    else:
        d["controle_technique"] = e["controle_technique_fr_eur"]
        raison = "matrícula histórica, ITV non annuelle" if historico and itv and itv["etat"] != "absente" else \
            {None: "ITV non mentionnée", "absente": "sans ITV valide, camion obligatoire",
             "valide": "ITV valide mais sans preuve qu'elle a 4 mois ou moins", "recente": "ITV récente"}[itv and itv["etat"]]
        d["note_ct"] = raison + " : contrôle technique français compté (médiane 80 €, prix-ct.com 12/2026, non officiel)"
    d["note_non_chiffre"] = "Non chiffré : certificat de conformité si la voiture a moins de 30 ans (100 à 350 € selon la marque, non officiel) ; " \
                            "plaques vertes (taxe 20,61 €), assurance temporaire et trajet si retour par la route"
    return d
