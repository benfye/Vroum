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
    "frais_immatriculation_eur": 350,
    "frais_ffve_eur": 75,
    "frais_homologation_eur": 250,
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
             "max_par_recherche": 100, "details_max_par_lancement": 60,
             "jours_avant_inactive": 3, "purger_disparues": False},
    "releves": "data/releves",
    "dvsa": {"token_url": "", "client_id": "", "client_secret": "", "api_key": ""},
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
    # Les secrets et le chemin de la base peuvent venir de l'environnement (tâche programmée, sans config.json).
    env = os.environ
    conf["base"] = env.get("VROUM_BASE") or conf["base"]
    conf["ebay"]["client_id"] = env.get("EBAY_CLIENT_ID") or conf["ebay"]["client_id"]
    conf["ebay"]["client_secret"] = env.get("EBAY_CLIENT_SECRET") or conf["ebay"]["client_secret"]
    for cle in ("base", "releves"):
        if not os.path.isabs(conf[cle]):
            conf[cle] = os.path.join(RACINE, conf[cle])
    return conf


def charger_fiches(conf=None):
    """Fiches modèles, avec leur repère de prix calculé depuis les ventes réelles (data/ventes/ventes.csv)."""
    from . import ventes
    with open(os.path.join(RACINE, "data", "modeles.json"), encoding="utf-8") as f:
        fiches = json.load(f)["modeles"]
    return ventes.appliquer(fiches, conf or DEFAUT)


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
