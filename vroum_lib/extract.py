"""Extraction d'informations depuis le texte d'une annonce (FR / EN / ES)."""
import re
import unicodedata

MILES_KM = 1.609344


# Mots coréens des annonces (Encar, KCar) traduits avant la détection du modèle. Faits avant la décomposition
# NFKD, qui casse les syllabes coréennes en lettres.
COREEN = {"벤츠": " mercedes ", "메르세데스": " mercedes ", "클래스": " class ", "시리즈": " series ", "포르쉐": " porsche ",
          "재규어": " jaguar ", "볼보": " volvo ", "사브": " saab ", "아우디": " audi ", "폭스바겐": " volkswagen ",
          "년식": " "}
# « 1,250만원 », « 12.3만km » : 만 = dix mille. Point décimal à la coréenne, virgule des milliers.
_MAN = re.compile(r"(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*만\s*(원|km)")


def _man(m):
    n = round(float(m.group(1).replace(",", "")) * 10000)
    return f"{n} " + ("krw" if m.group(2) == "원" else "km")


def _coreen(texte):
    texte = _MAN.sub(_man, texte)
    for mot, fr in COREEN.items():
        texte = texte.replace(mot, fr)
    return texte


def normaliser(texte):
    """Minuscules sans accents, espaces simples. Les mots coréens courants sont traduits (COREEN)."""
    if not texte:
        return ""
    t = unicodedata.normalize("NFKD", _coreen(str(texte)))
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
    if host.endswith(".kr") or host.split(".")[-2:-1] in (["encar"], ["kcar"]) or "bobaedream" in host:
        return "KR"
    if host.endswith(".jp"):
        return "JP"
    for fin, pays in ((".de", "DE"), (".be", "BE"), (".nl", "NL"), (".it", "IT")):
        if host.endswith(fin):
            return pays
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


_KM_MAX = 900000


def _km_plausible(nombre):
    """Nombre lu devant l'unité. « 205 130 000 km » : le modèle ou l'année collés devant sont retirés."""
    groupes = re.split(r"[ .,]", nombre)
    while len(groupes) > 2 and all(len(g) == 3 for g in groupes[1:]) and _to_number(" ".join(groupes)) > _KM_MAX:
        groupes = groupes[1:]
    return _to_number(" ".join(groupes)) if len(groupes) > 1 and all(len(g) == 3 for g in groupes[1:]) else _to_number(nombre)


def parse_km(texte, pays=None):
    """Renvoie (km, unite_origine) ou (None, None). Seuls 100 à 900 000 km sont retenus ; les km/h sont ignorés."""
    t = normaliser(texte)
    meilleurs = []
    # un nombre ne commence ni au milieu d'un autre (« 1994 168 000 km ») ni après sa virgule (« 1.9 130 000 km »)
    for m in re.finditer(r"(?<!\d)(?<!\d[.,])" + _NOMBRE + r"\s*(k\b|000\b)?\s*(km|kms|kilometres?|kilometros?|klm|miles?|mls|mi\b)(?!/h|h\b)", t):
        n = _km_plausible(re.sub(r"[  ]", " ", m.group(1)))
        if m.group(2):
            n *= 1000
        unite = m.group(3)
        if unite.startswith(("mile", "mls", "mi")):
            km = n * MILES_KM
            u = "miles"
        else:
            km = n
            u = "km"
        if 100 <= km <= _KM_MAX:
            meilleurs.append((int(round(km)), u))
    if not meilleurs:
        m = re.search(r"(?:mileage|kilometrage|kilometraje|kilometerstand|chilometraggio)\D{0,12}" + _NOMBRE + r"\s*(k\b)?", t)
        if m:
            n = _to_number(m.group(1)) * (1000 if m.group(2) else 1)
            km, u = (n * MILES_KM, "miles") if pays == "GB" else (n, "km")
            if 100 <= km <= _KM_MAX:
                return int(round(km)), u
        return None, None
    return meilleurs[0]


def parse_prix(texte):
    """Renvoie (montant, devise) en cherchant €, £, EUR, GBP, pour la Corée ₩, KRW ou 만원 (dix mille wons), et pour
    le Japon ¥, JPY, 円 ou 万円 (dix mille yens)."""
    t = (texte or "").replace(" ", " ").replace(" ", " ")
    m = _MAN.search(t)
    if m and m.group(2) == "원":
        return float(round(float(m.group(1).replace(",", "")) * 10000)), "KRW"
    for m in re.finditer(r"(?:₩|KRW)\s*(\d{1,3}(?:,\d{3})+|\d+)|(\d{1,3}(?:,\d{3})+|\d+)\s*(?:₩|KRW|원)", t):
        v = float((m.group(1) or m.group(2)).replace(",", ""))
        if 1000000 <= v <= 5000000000:
            return v, "KRW"
    m = re.search(r"(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*万\s*円", t)
    if m:
        return float(round(float(m.group(1).replace(",", "")) * 10000)), "JPY"
    for m in re.finditer(r"(?:¥|￥|JPY)\s*(\d{1,3}(?:,\d{3})+|\d+)|(\d{1,3}(?:,\d{3})+|\d+)\s*(?:¥|￥|JPY|円)", t):
        v = float((m.group(1) or m.group(2)).replace(",", ""))
        if 10000 <= v <= 500000000:
            return v, "JPY"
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
    return "droite" if pays in ("GB", "JP") else "gauche"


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


# Formats de plaques britanniques, du plus long au plus court : actuel (AB12 CDE), préfixe (H123 ABC),
# suffixe (ABC 123A), sans date et Irlande du Nord (ABC 123, AEZ 1234, 123 ABC, A 1).
_PLAQUES_UK = [r"[a-z]{2}\d{2} ?[a-z]{3}", r"[a-z]\d{1,3} ?[a-z]{3}", r"[a-z]{3} ?\d{1,3}[a-z]",
               r"[a-z]{1,3} ?\d{1,4}", r"\d{1,4} ?[a-z]{1,3}"]
_MOTS_COURANTS = {"an", "as", "at", "in", "is", "it", "no", "of", "on", "or", "to", "and", "are", "but", "car",
                  "for", "has", "had", "mot", "new", "not", "now", "old", "tax", "the", "was", "you", "all", "any"}


def parse_immat_uk(texte):
    """Plaque britannique citée après « reg », « registration », « plate » ou « VRM » ; None sinon."""
    texte = texte or ""
    for cle in re.finditer(r"\b(?:reg(?:istration)?|plate|vrm)\b(?: number| no\b| is)?\W{0,3}", texte, re.I):
        for motif in _PLAQUES_UK:
            m = re.compile(motif + r"\b", re.I).match(texte, cle.end())
            # un mot courant écrit en minuscules (« reg H123 and … », « reg on 205 ») n'est pas un morceau de plaque
            if m and not any(g in _MOTS_COURANTS for g in re.findall(r"[a-z]+", m.group())):
                return m.group().replace(" ", "").upper()
    return None
