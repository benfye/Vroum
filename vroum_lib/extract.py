"""Extraction d'informations depuis le texte d'une annonce (FR / EN / ES)."""
import re
import unicodedata

MILES_KM = 1.609344


def normaliser(texte):
    """Minuscules sans accents, espaces simples."""
    if not texte:
        return ""
    t = unicodedata.normalize("NFKD", str(texte))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t.lower()).strip()


def pays_depuis_url(url):
    u = (url or "").lower()
    host = re.sub(r"^https?://", "", u).split("/")[0]
    if host.endswith(".co.uk") or host.endswith(".uk") or host in ("www.autotrader.co.uk", "www.pistonheads.com", "www.carandclassic.com", "www.collectingcars.com"):
        return "GB"
    if host.endswith(".es") or "wallapop" in host or "milanuncios" in host or "coches.net" in host or "coches.com" in host or "autocasion" in host:
        return "ES"
    if host.endswith(".fr"):
        return "FR"
    return None


def source_depuis_url(url):
    host = re.sub(r"^https?://", "", (url or "").lower()).split("/")[0]
    host = re.sub(r"^(www|m|es|fr)\.", "", host)
    return host or "manuel"


def parse_annee(texte, mini=1975, maxi=2006):
    t = normaliser(texte)
    # priorité aux formes explicites
    for motif in (r"(?:annee|year|ano|mise en circulation|registered|matriculad[oa])\D{0,15}((?:19|20)\d\d)",
                  r"\b(?:0?[1-9]|1[0-2])[/.-]((?:19|20)\d\d)\b",
                  r"\b((?:19|20)\d\d)\b"):
        for m in re.finditer(motif, t):
            a = int(m.group(1))
            if mini <= a <= maxi:
                return a
    return None


_NOMBRE = r"(\d{1,3}(?:[ .,  ]\d{3})+|\d+(?:[.,]\d+)?)"


def _to_number(s):
    s = s.replace(" ", " ").replace(" ", " ")
    if re.fullmatch(r"\d{1,3}(?:[ .,]\d{3})+", s):
        return float(re.sub(r"[ .,]", "", s))
    return float(s.replace(",", "."))


def parse_km(texte, pays=None):
    """Renvoie (km, unite_origine) ou (None, None)."""
    t = normaliser(texte)
    meilleurs = []
    for m in re.finditer(_NOMBRE + r"\s*(k\b|000\b)?\s*(km|kms|kilometres?|kilometros?|klm|miles?|mls|mi\b)", t):
        n = _to_number(m.group(1))
        if m.group(2):
            n *= 1000
        unite = m.group(3)
        if unite.startswith(("mile", "mls", "mi")):
            km = n * MILES_KM
            u = "miles"
        else:
            km = n
            u = "km"
        if 100 <= km <= 900000:
            meilleurs.append((int(round(km)), u))
    if not meilleurs:
        m = re.search(r"(?:mileage|kilometrage|kilometraje)\D{0,12}" + _NOMBRE + r"\s*(k\b)?", t)
        if m:
            n = _to_number(m.group(1)) * (1000 if m.group(2) else 1)
            if pays == "GB":
                return int(round(n * MILES_KM)), "miles"
            return int(n), "km"
        return None, None
    return meilleurs[0]


def parse_prix(texte):
    """Renvoie (montant, devise) en cherchant €, £, EUR, GBP."""
    t = (texte or "").replace(" ", " ").replace(" ", " ")
    motifs = [
        (r"£\s*" + _NOMBRE, "GBP"), (_NOMBRE + r"\s*£", "GBP"), (r"GBP\s*" + _NOMBRE, "GBP"),
        (_NOMBRE + r"\s*€", "EUR"), (r"€\s*" + _NOMBRE, "EUR"), (_NOMBRE + r"\s*EUR\b", "EUR"),
    ]
    for motif, devise in motifs:
        for m in re.finditer(motif, t):
            v = _to_number(m.group(1))
            if 300 <= v <= 2000000:
                return v, devise
    return None, None


def conduite(texte, pays):
    t = normaliser(texte)
    if re.search(r"\blhd\b|left[- ]hand[- ]drive|conduite a gauche|volante a la izquierda", t):
        return "gauche"
    if re.search(r"\brhd\b|right[- ]hand[- ]drive|conduite a droite|volant a droite|volante a la derecha", t):
        return "droite"
    return "droite" if pays == "GB" else "gauche"


def detecter_modele(texte, fiches):
    """Renvoie (fiche, version) pour le premier modèle reconnu."""
    t = normaliser(texte)
    for f in fiches:
        if any(re.search(m, t) for m in f["motifs"]):
            version = None
            for v in f.get("versions", []):
                if re.search(v["motif"], t):
                    version = v
                    break
            return f, version
    return None, None


def detecter_carrosserie(texte, fiche):
    """Clé de carrosserie (cabriolet, coupe, break, berline...) pour les fiches qui en distinguent, sinon None."""
    t = normaliser(texte)
    for c in (fiche or {}).get("carrosseries", []):
        if not c["motif"] or re.search(c["motif"], t):
            return c["cle"]
    return None


def parse_immat_uk(texte):
    m = re.search(r"(?:reg(?:istration)?|plate|vrm)\W{0,3}([A-Z0-9 ]{5,8})", texte or "", re.I)
    if m:
        return m.group(1).replace(" ", "").upper()
    return None
