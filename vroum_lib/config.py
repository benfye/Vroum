"""Chargement de la configuration et des fiches modèles."""
import json
import os
import re
import urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAUT = {
    "base": "vroum.db",
    "marche_revente": "FR",
    "taux_change": {"EUR": 1.0, "GBP": 1.17},
    "taux_auto_bce": True,
    "transport_eur": {"FR": 250, "ES": 900, "GB": 1200, "autre": 1500},
    # Espagne : sources et niveau de confiance de chaque chiffre dans vroum_lib/espagne.py (SOURCES)
    "espagne": {
        "transport_zone_eur": {"nord-est": 775, "nord": 775, "centre": 875, "sud": 1075, "nord-ouest": 1075,
                               "baleares": 1375, "canaries": 2475},
        "controle_technique_fr_eur": 80,
        "informe_dgt_eur": 8.67,
        "canaries_tva_import": 0.20,
    },
    "frais_immatriculation_eur": 350,
    "frais_ffve_eur": 75,
    "adaptation_conduite_droite_eur": 300,
    "decote_conduite_droite": 0.25,
    "decote_negociation": 0.92,
    "age_collection": 30,
    "taxe_import_collection": 0.055,
    "droits_douane_normal": 0.10,
    "tva_import_normale": 0.20,
    "comparables_min": 4,
    "prix_min_eur": 1500,
    "ebay": {"client_id": "", "client_secret": "", "marches": ["EBAY_FR", "EBAY_GB", "EBAY_ES"],
             "category_ids": {"EBAY_FR": "", "EBAY_GB": "", "EBAY_ES": ""},
             "max_par_recherche": 100, "details_max_par_lancement": 60},
    "dvsa": {"token_url": "", "client_id": "", "client_secret": "", "api_key": ""},
    "garder_captures": False,  # True : chaque clic sur « + Vroum » est aussi enregistré dans captures/ (pages de test)
    "port": 8765,
}


def _fusion(base, ajout):
    for k, v in ajout.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _fusion(base[k], v)
        else:
            base[k] = v
    return base


def charger_config(chemin=None):
    chemin = chemin or os.path.join(RACINE, "config.json")
    conf = json.loads(json.dumps(DEFAUT))
    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            _fusion(conf, json.load(f))
    if not os.path.isabs(conf["base"]):
        conf["base"] = os.path.join(RACINE, conf["base"])
    return conf


def charger_fiches():
    with open(os.path.join(RACINE, "data", "modeles.json"), encoding="utf-8") as f:
        return json.load(f)["modeles"]


def maj_taux_bce(conf):
    """Taux GBP du jour depuis la BCE (source officielle, gratuite). Silencieux si hors ligne."""
    if not conf.get("taux_auto_bce"):
        return conf
    try:
        with urllib.request.urlopen("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml", timeout=10) as r:
            xml = r.read().decode()
        m = re.search(r"currency='GBP' rate='([\d.]+)'", xml)
        if m:
            conf["taux_change"]["GBP"] = round(1 / float(m.group(1)), 4)  # 1 GBP = x EUR
    except Exception:
        pass
    return conf
