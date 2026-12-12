"""Chargement de la configuration et des fiches modèles."""
import json
import os
import re
import urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAUT = {
    "base": "vroum.db",
    "marche_revente": "FR",
    # KRW : taux de référence BCE du 10/12/2026 (1 EUR = 1 435,29 KRW, publié par la Banca d'Italia), mis à jour par maj_taux_bce.
    # JPY : taux de référence BCE du 11/12/2026 (1 EUR = 174,42 JPY), mis à jour par maj_taux_bce.
    "taux_change": {"EUR": 1.0, "GBP": 1.17, "KRW": 0.000697, "JPY": 0.005733},
    "taux_auto_bce": True,
    # --- Coût rendu en France : chaque frais a sa source et sa date (vérifié le 10/12/2026) ---
    # Transport : devis de marché, pas de barème officiel. NON VÉRIFIÉ, à remplacer par tes devis.
    # Corée du Sud (KR) : bateau jusqu'à Anvers ou Bremerhaven puis camion, détail et sources dans docs/baremes-import.md.
    # Allemagne (DE) : camion 400 à 900 € entre l'Allemagne et la France (motorsactu.com, 12/05/2026), haut de fourchette.
    # Belgique (BE) 600 €, Pays-Bas (NL) 800 €, Italie (IT) 1 100 € : estimations NON VÉRIFIÉES calées sur cette fourchette
    # et sur la distance (Bruxelles-Paris 300 km, Amsterdam-Paris 500 km, Milan-Paris 850 km), détail dans docs/baremes-import.md.
    "transport_eur": {"FR": 250, "ES": 900, "GB": 1200, "KR": 3700, "JP": 3000, "DE": 900, "BE": 600, "NL": 800, "IT": 1100,
                      "autre": 1500},
    # Pays hors Union européenne : douane, 846 A et contrôle technique français. Tout autre pays non UE est écarté.
    # Japon (JP) : enchères via un exportateur, bateau jusqu'à Anvers, Bremerhaven ou Le Havre (docs/baremes-import.md).
    "pays_tiers": ["GB", "KR", "JP"],
    # Corée du Sud, voiture de moins de 30 ans : un modèle du marché coréen n'a pas de certificat de conformité
    # européen, il faut une réception à titre isolé (Dreal, service-public F20992, 30/09/2026). Prix : NON VÉRIFIÉ
    # (essais de pollution et de bruit, rapport de laboratoire), ordre de grandeur pris prudent.
    "frais_reception_isolee_eur": 3000,
    "pays_sans_coc": ["KR", "JP"],
    # Accord UE-Corée (2011) : droits nuls sur une voiture fabriquée en Corée SI l'exportateur signe une déclaration
    # d'origine (tout exportateur jusqu'à 6 000 EUR, au-delà exportateur agréé : trade.ec.europa.eu, Access2Markets,
    # lu le 12/12/2026). Sans cette preuve, 10 % : c'est le défaut, par prudence. Champ « origine_preferentielle » de l'annonce.
    "droits_douane_preferentiel": 0.0,
    # Espagne : sources et niveau de confiance de chaque chiffre dans vroum_lib/espagne.py (SOURCES)
    "espagne": {
        "transport_zone_eur": {"nord-est": 775, "nord": 775, "centre": 875, "sud": 1075, "nord-ouest": 1075,
                               "baleares": 1375, "canaries": 2475},
        "controle_technique_fr_eur": 80,
        "informe_dgt_eur": 8.67,
        "canaries_tva_import": 0.20,
    },
    # Carte grise = tarif régional x chevaux fiscaux (+ taxes fixes). Tarif plafonné à 60 EUR/CV par la loi
    # (CIBS art. L. 421-42, BOFiP BOI-AIS-MOB-10-20-30 § 130). Défaut = moyenne métropolitaine 2026 : 55,40 EUR
    # (relevé Que Choisir du 30/01/2026, NON OFFICIEL ; de 42 en Hauts-de-France à 60 dans 7 régions).
    # Décision de fye (10/12/2026) : la région importe peu, garder un défaut réglable.
    "tarif_cheval_fiscal_eur": 55.4,
    # Demi-tarif régional si la 1re immatriculation (même à l'étranger) a 10 ans ou plus :
    # CIBS art. L. 421-45, BOFiP BOI-AIS-MOB-10-20-30 § 160.
    "age_demi_tarif_carte_grise": 10,
    # Chevaux fiscaux pris quand ni l'annonce ni la fiche modèle ne les donnent : HYPOTHÈSE (youngtimer 7 à 11 CV).
    "cv_fiscaux_defaut": 9,
    # Taxe fixe 11 EUR + redevance d'acheminement 2,76 EUR : service-public F19211, vérifiée le 08/09/2026.
    "taxes_fixes_carte_grise_eur": 13.76,
    # Forfait manuel : s'il est renseigné, il remplace le calcul ci-dessus.
    "frais_immatriculation_eur": None,
    # Malus CO2 : nul pour un véhicule immatriculé pour la 1re fois avant le 1er janvier 2015 (et décote de 100 %
    # à partir de 181 mois) : fiche service-public F35947, mise à jour du 21/02/2026. Aucun malus compté.
    "annee_fin_exoneration_malus": 2015,
    # Attestation FFVE pour un véhicule importé ou sans carte grise française : 90 EUR TTC depuis le 01/10/2026
    # (75 EUR seulement avec carte grise française, en ligne). Source : ffve.org, « Ce qui change au 1er octobre », 08/09/2026.
    "frais_ffve_eur": 90,
    # Certificat de conformité (hors collection) : prix fixé par chaque constructeur, 250 EUR est NON VÉRIFIÉ.
    "frais_homologation_eur": 250,
    # Contrôle technique : à faire en France sauf s'il a été fait dans un pays de l'UE (fiche service-public
    # « Peut-on faire le contrôle technique à l'étranger ? », 29/04/2026) : le MOT anglais ne vaut donc pas.
    # Exigé pour la carte grise collection des voitures de 1960 ou après (service-public F1925, 19/06/2026).
    # Prix libre : 80 EUR est un ordre de grandeur NON VÉRIFIÉ. Le délai « moins de 6 mois » n'a pas pu être confirmé.
    "frais_controle_technique_eur": 80,
    "pays_ct_a_refaire": ["GB", "KR", "JP"],
    # Volant à droite : l'immatriculation ne peut pas être refusée (réponse ministérielle, JO du 06/02/2007, QE 112864).
    # Aucun barème : 300 EUR (phares pour la circulation à droite) est un devis NON VÉRIFIÉ.
    "adaptation_conduite_droite_eur": 300,
    "decote_conduite_droite": 0.25,
    "decote_negociation": 0.92,
    # Statut de l'acheteur (décision de fye, 10/12/2026 : les deux options) : "particulier" ou "societe".
    # Société assujettie à la TVA : la TVA d'import se déduit (BOFiP BOI-TVA-SECT-90-20-20 § 370, 14/05/2025),
    # mais un bien importé ne peut jamais être revendu sous le régime de la marge (§ 90) : TVA due sur tout le
    # prix de vente (§ 360), à 5,5 % pour un objet de collection (BOI-TVA-SECT-90-40 § 1, 14/05/2025), sinon 20 %.
    # Voiture achetée à un particulier en France ou dans l'UE : TVA sur la marge seulement (CGI art. 297 A),
    # HYPOTHÈSE : le vendeur n'est pas assujetti. À faire confirmer par ton comptable.
    # Option pour la marge sur un objet de collection importé soi-même : supprimée pour les imports depuis le
    # 1er janvier 2025 (BOI-TVA-SECT-90-20-20 § 370, 14/05/2025 : l'option de l'art. 297 B ne vaut qu'avant 2025).
    # Sous la marge, le taux est 20 % (5,5 % exclu, BOI-TVA-SECT-90-40 § 70). Le site affiche toujours le cas société.
    "statut_acheteur": "particulier",
    "tva_revente_normale": 0.20,
    # Collection en douane (position 9705) : plus de 30 ans, caractéristiques d'origine conservées ET modèle dont la
    # production a cessé (réponse ministérielle, JO du 13/08/2013, QE 27094). Droits de douane exonérés, TVA à 5,5 %
    # (CGI art. 278-0 bis, I ; BOFiP BOI-TVA-SECT-90-40 § 20, 14/05/2025). C'est la douane qui tranche, au cas par cas.
    "age_collection": 30,
    "taxe_import_collection": 0.055,
    # Hors collection, pays tiers : 10 % de droits sur les voitures puis 20 % de TVA (douane.gouv.fr, « Achat d'un
    # véhicule à l'étranger », mise à jour du 05/02/2021). Droits réduits ou nuls seulement avec une preuve d'origine
    # préférentielle (voiture fabriquée au Royaume-Uni ou dans l'UE) : non appliqué ici, par prudence.
    # Assiette : valeur en douane + frais accessoires dont le transport (CGI art. 292).
    "droits_douane_normal": 0.10,
    "tva_import_normale": 0.20,
    "comparables_min": 4,
    "prix_min_eur": 1500,
    # Profil d'annonce que fye veut voir en premier (10/12/2026 : « pas ou peu de frais à prévoir, bon véhicule,
    # grosse marge »). Il n'a donné aucun chiffre : ces seuils sont des hypothèses à faire valider par lui.
    # marge_min_eur : bénéfice avant travaux ; reserve_travaux_max_eur : provision de remise en état de la fiche
    # (la médiane des 37 fiches est 2 000 €) ; risque_max : même seuil que le verdict « à creuser » de score.py.
    "profil_cible": {"marge_min_eur": 2000, "reserve_travaux_max_eur": 2000, "risque_max": 30},
    # Coût d'immobilisation (audit du 11/12/2026, point 18, issue #163) : la voiture coûte tant qu'elle n'est pas
    # revendue. mois_vente : délai entre l'arrivée en France et la vente, 3 mois par défaut (NON VÉRIFIÉ : aucune vente
    # faite ; une fiche modèle peut donner son propre « mois_vente »). cout_mois_eur : assurance d'une voiture de
    # collection, environ 300 €/an, soit 25 €/mois (ordre de grandeur NON VÉRIFIÉ, à remplacer par un devis) ; garage
    # à soi, donc pas de stockage compté. Déduit du bénéfice, car c'est une dépense sûre, pas une précaution.
    "immobilisation": {"mois_vente": 3, "cout_mois_eur": 25},
    # Enchères UK à petits prix (audit du 11/12/2026, point 6) : prime acheteur ajoutée au prix d'adjudication.
    # Lue le 11/12/2026 sur la page de chaque maison. Pas d'API ni de flux : les lots s'ajoutent à la main
    # (marque-page ou CSV), comme Car & Classic. TVA britannique comptée sur la prime (prudent : non récupérée).
    "primes_encheres": {
        "angliacarauctions.co.uk": {"nom": "Anglia Car Auctions", "taux": 0.06, "min_gbp": 120, "tva": 0.20,
                                    "source": "angliacarauctions.co.uk/classic/buying-a-classic, lu le 11/12/2026"},
        "swva.co.uk": {"nom": "South Western Vehicle Auctions", "taux": 0.10, "min_gbp": 150, "tva": 0.20,
                       "source": "swva.co.uk/classic-buying-a-classic, lu le 11/12/2026"},
        # Petites ventes régionales et enchères en ligne (recherche/sources-niche.md, issue #179).
        "mathewsons.co.uk": {"nom": "Mathewsons (Yorkshire)", "paliers": [[2000, 0.10], [20000, 0.075]],
                             "taux_au_dela": 0.05, "tva": 0.20,
                             "source": "mathewsons.co.uk/how-to-buy, lu le 11/12/2026 (TVA sur la commission seulement)"},
        "catawiki.com": {"nom": "Catawiki", "taux": 0.09, "fixe_eur": 3, "tva": 0,
                         "source": "catawiki.com, aide « What is the buyer protection fee », lue le 11/12/2026 ; "
                                   "taux voitures non vérifié à part, livraison en plus"},
    },
    # Marchés eBay interrogés : ceux des pays retenus dans data/preferences.json (vroum_lib/preferences.py).
    "ebay": {"client_id": "", "client_secret": "",
             "category_ids": {"EBAY_FR": "", "EBAY_GB": "", "EBAY_ES": ""},
             "max_par_recherche": 100, "details_max_par_lancement": 60,
             "jours_avant_inactive": 3, "purger_disparues": True, "jours_avant_purge": 7},
    # API publique de Classic Driver (vroum_lib/classicdriver.py) : une recherche par pays des préférences.
    # Leur page pour les développeurs demande moins d'une requête par seconde et pas d'extraction en masse.
    "classicdriver": {"actif": False, "pages_max": 4, "pause_s": 1.1},
    "releves": "data/releves",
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
    # Les secrets et le chemin de la base peuvent venir de l'environnement (tâche programmée, sans config.json).
    env = os.environ
    conf["base"] = env.get("VROUM_BASE") or conf["base"]
    conf["ebay"]["client_id"] = env.get("EBAY_CLIENT_ID") or conf["ebay"]["client_id"]
    conf["ebay"]["client_secret"] = env.get("EBAY_CLIENT_SECRET") or conf["ebay"]["client_secret"]
    from . import preferences  # import tardif : preferences lit RACINE dans ce module
    conf["preferences"] = preferences.charger(conf.get("fichier_preferences"))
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
    """Taux GBP, KRW et JPY du jour depuis la BCE (source officielle, gratuite). Silencieux si hors ligne."""
    if not conf.get("taux_auto_bce"):
        return conf
    try:
        with urllib.request.urlopen("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml", timeout=10) as r:
            xml = r.read().decode()
        for devise, chiffres in (("GBP", 4), ("KRW", 7), ("JPY", 6)):
            m = re.search(r"currency='" + devise + r"' rate='([\d.]+)'", xml)
            if m:
                conf["taux_change"][devise] = round(1 / float(m.group(1)), chiffres)  # 1 unité = x EUR
    except Exception:
        pass
    return conf
