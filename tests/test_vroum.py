import importlib.util
import json
from datetime import date
import os
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import glob
from datetime import date

from vroum_lib import db, espagne, extract, mot, offres, preferences, quotidien, score, signaux, ventes  # noqa: E402
from vroum_lib.config import DEFAUT, charger_config, charger_fiches  # noqa: E402
from vroum_lib.importers import depuis_capture, garder, normaliser_annonce  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FICHES = charger_fiches()
CONF = json.loads(json.dumps(DEFAUT))


class Extraction(unittest.TestCase):
    def test_km(self):
        self.assertEqual(extract.parse_km("168 000 km")[0], 168000)
        self.assertEqual(extract.parse_km("168.000 kms")[0], 168000)
        self.assertEqual(extract.parse_km("73,000 miles")[0], 117482)
        self.assertEqual(extract.parse_km("only 85k miles")[0], 136794)
        self.assertEqual(extract.parse_km("190000 kilómetros")[0], 190000)

    def test_annee_prix(self):
        self.assertEqual(extract.parse_annee("Mise en circulation : 03/1991"), 1991)
        self.assertEqual(extract.parse_prix("Prix : 6 900 €"), (6900.0, "EUR"))
        self.assertEqual(extract.parse_prix("£3,950 ono"), (3950.0, "GBP"))

    def test_modeles(self):
        cas = {"Honda Prelude 2.2 VTi 4WS": ("honda-prelude", "vtec"), "Mercedes-Benz 190E 2.5-16": ("mercedes-190", "16v"),
               "BMW 325i E30 cabriolet": ("bmw-e30", "325i"), "Mazda Eunos Roadster": ("mazda-mx5-na", None),
               "Peugeot 205 GTI 1.9": ("peugeot-205-gti", "1.9"), "Renault Clio Williams": ("renault-clio-sport", "williams"),
               "Mercedes E 320 W124 coupé": ("mercedes-w124", "coupe-cabrio"), "Peugeot 205 Junior": (None, None)}
        for titre, (mid, ver) in cas.items():
            f, v = extract.detecter_modele(titre, FICHES)
            self.assertEqual(f["id"] if f else None, mid, titre)
            self.assertEqual(v["cle"] if v else None, ver, titre)

    def test_titres_modeles(self):
        """Chaque titre d'annonce de tests/titres_modeles.json arrive sur la fiche et la version attendues (pièges compris)."""
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "titres_modeles.json"), encoding="utf-8") as fic:
            cas = json.load(fic)
        self.assertGreater(len(cas), 700)
        for titre, mid, ver in cas:
            f, v = extract.detecter_modele(titre, FICHES)
            self.assertEqual((f["id"] if f else None, v["cle"] if v else None), (mid, ver), titre)

    def test_fiches_completes(self):
        """Schéma des fiches : ids uniques, regex valides, sources https, « autre » en dernier."""
        import re
        obligatoires = {"id", "nom", "motifs", "annees", "generations", "versions", "demande", "provision_eur", "prix_repere",
                        "problemes", "rouille", "a_verifier", "sources", "recherche"}
        ids = [f["id"] for f in FICHES]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ids[-1], "autre")
        for f in FICHES:
            self.assertFalse(obligatoires - set(f), f["id"])
            for m in f["motifs"] + [v["motif"] for v in f["versions"]]:
                re.compile(m)
                self.assertEqual(m, extract.normaliser(m), f"{f['id']} : motif {m!r} non normalisé (minuscules, sans accent)")
            self.assertLessEqual(f["annees"][0], f["annees"][1], f["id"])
            self.assertIn(f["demande"], (1, 2, 3, 4, 5), f["id"])
            for p in f["problemes"]:
                self.assertIn(p["gravite"], ("critique", "important", "mineur"), f["id"])
            if f["prix_repere"] and "versions" not in f["prix_repere"]:  # écrit à la main (pas calculé depuis data/ventes)
                self.assertTrue(f["prix_repere"]["source"].startswith("https://"), f["id"])
                self.assertIn(f["prix_repere"]["devise"], ("EUR", "GBP"), f["id"])
            if f["id"] != "autre":
                self.assertGreaterEqual(len(f["sources"]), 2, f["id"])
                self.assertTrue(all(u.startswith("https://") for u in f["sources"]), f["id"])
                self.assertGreaterEqual(len(f["problemes"]), 3, f["id"])
                self.assertTrue(f["rouille"] and f["a_verifier"], f["id"])

    def test_carrosseries(self):
        cas = {"Peugeot 306 Cabriolet 2.0 16V": "cabriolet", "Peugeot 306 S16 3 portes": "berline", "BMW 328i E36 Touring": "break",
               "BMW 318is E36 coupé": "coupe", "BMW 325i E36 convertible": "cabriolet", "BMW 316ti E36 Compact": "compact",
               "Mercedes 300 CE W124": "coupe", "Mercedes 300 TE W124": "break", "Mercedes E 220 cabriolet W124": "cabriolet",
               "Mercedes 230 E W124": "berline", "Mercedes SL 500 R129": "cabriolet", "Honda Prelude 2.2 VTi": None}
        for titre, attendu in cas.items():
            f, _ = extract.detecter_modele(titre, FICHES)
            self.assertIsNotNone(f, titre)
            self.assertEqual(extract.detecter_carrosserie(titre, f), attendu, titre)

    def test_pieces_exclues(self):
        a = normaliser_annonce({"url": "https://www.ebay.fr/itm/1", "titre": "Phare avant Honda Prelude 1994", "prix": 2000}, FICHES, CONF)
        self.assertFalse(garder(a, CONF)[0])


class Signaux(unittest.TestCase):
    def codes(self, desc, **kw):
        a = {"titre": "Honda Prelude", "description": desc, "annee": 1994, "km": 150000, **kw}
        return {x["code"] for x in signaux.analyser(a)[0]}

    def test_negation(self):
        self.assertNotIn("rouille", self.codes("Aucune rouille, jamais accidentée, pas de rouille"))
        self.assertIn("rouille", self.codes("Un peu de rouille sur les arches"))
        self.assertNotIn("accident", self.codes("no accidents, never crashed"))

    def test_arnaques(self):
        self.assertIn("vendeur-absent", self.codes("Je suis actuellement à l'étranger, livraison par transporteur"))
        self.assertIn("paiement-douteux", self.codes("Paiement par mandat cash uniquement"))
        self.assertIn("epave-ou-categorie", self.codes("Cat S repaired, drives fine"))
        self.assertIn("sans-papiers", self.codes("Export only, no V5"))
        self.assertNotIn("gage-opposition", self.codes("Véhicule non gagé, CT ok"))

    def test_prix_irreel(self):
        a = {"titre": "Honda Prelude", "description": "x" * 200, "annee": 1994, "km": 150000, "prix_eur": 3200}
        codes = {x["code"] for x in signaux.analyser(a, None, 8000)[0]}
        self.assertIn("prix-tres-bas", codes)


class MOT(unittest.TestCase):
    def test_compteur_recule(self):
        data = {"make": "HONDA", "motTests": [
            {"completedDate": "2019-05-01", "testResult": "PASSED", "odometerValue": "90000", "odometerUnit": "MI", "odometerResultType": "READ"},
            {"completedDate": "2021-05-01", "testResult": "PASSED", "odometerValue": "62000", "odometerUnit": "MI", "odometerResultType": "READ",
             "defects": [{"text": "Sill corroded", "type": "ADVISORY"}]},
            {"completedDate": "2022-05-01", "testResult": "FAILED", "odometerValue": "63000", "odometerUnit": "MI", "odometerResultType": "READ",
             "defects": [{"text": "Excessively corroded sill", "type": "MAJOR"}]}]}
        res, alertes = mot.analyser_historique(data, {"km": 80000})
        codes = {x["code"] for x in alertes}
        self.assertIn("mot-km-recule", codes)
        self.assertIn("mot-rouille", codes)
        self.assertIn("mot-km-annonce", codes)


class Chaine(unittest.TestCase):
    def test_capture_et_score(self):
        conf = dict(CONF, base=os.path.join(tempfile.mkdtemp(), "t.db"))
        con = db.connecter(conf["base"])
        capture = {"url": "https://www.leboncoin.fr/ad/voitures/1", "titre": "Annonce", "texte": "Bel état, factures. " * 10,
                   "jsonld": [json.dumps({"@type": "Car", "name": "Honda Prelude 2.2 VTEC", "vehicleModelDate": "1994",
                                          "mileageFromOdometer": {"value": "150000", "unitCode": "KMT"},
                                          "offers": {"price": "6500", "priceCurrency": "EUR"}})]}
        a = depuis_capture(capture, FICHES, conf)
        self.assertEqual((a["modele_id"], a["annee"], a["km"], a["prix_eur"], a["pays"]), ("honda-prelude", 1994, 150000, 6500, "FR"))
        db.enregistrer(con, a)
        uk = normaliser_annonce({"url": "https://www.ebay.co.uk/itm/2", "titre": "1993 Honda Prelude 2.2 VTEC", "prix": 5000,
                                 "description": "1993, 80,000 miles, full service history " * 5}, FICHES, conf)
        self.assertEqual((uk["devise"], uk["conduite"]), ("GBP", "droite"))
        db.enregistrer(con, uk)
        score.evaluer_tout(con, FICHES, conf)
        r = db.lignes(con, "url=?", (uk["url"],))[0]
        detail = json.loads(r["detail_cout"])
        self.assertIn("5,5", detail["note_taxes"])  # plus de 30 ans en 2026 : régime collection
        self.assertEqual(detail["adaptation_conduite_droite"], 300)
        # 9 CV par défaut, plus de 10 ans : 9 x 55,40 / 2 + 13,76 = 263 ; FFVE véhicule importé 90
        self.assertEqual((detail["immatriculation"], detail["homologation"]), (263, 90))
        self.assertNotIn("note_tva_revente", detail)  # particulier par défaut
        conf["statut_acheteur"] = "societe"
        score.evaluer_tout(con, FICHES, conf)
        s = db.lignes(con, "url=?", (uk["url"],))[0]
        ds = json.loads(s["detail_cout"])
        self.assertEqual(ds["taxes_import"], 0)       # collection : TVA d'import déduite
        self.assertIn("société", ds["note_tva_revente"])
        if r["marge_eur"] is not None:                # la TVA de revente sort de la marge
            tva = score.tva_revente(dict(s, _alertes=[]), s["valeur_marche_eur"], conf)[0]
            immo = score.immobilisation(next((f for f in FICHES if f["id"] == s["modele_id"]), {}), conf)["cout"]  # #163
            self.assertEqual(s["marge_eur"], round(s["valeur_marche_eur"] - s["cout_rendu_eur"] - tva - immo))
        self.assertEqual(detail["controle_technique"], 80)  # MOT anglais non accepté

    def test_frais_import_sources_officielles(self):
        conf = dict(json.loads(json.dumps(DEFAUT)), tarif_cheval_fiscal_eur=60.0)
        self.assertEqual(score.frais_carte_grise(7, 30, conf), 224)   # 7 x 60 / 2 + 13,76
        self.assertEqual(score.frais_carte_grise(7, 9, conf), 434)    # moins de 10 ans : plein tarif
        conf["tarif_cheval_fiscal_eur"] = 54.95                       # Île-de-France 2026
        self.assertEqual(score.frais_carte_grise(7, 30, conf), 206)
        conf["frais_immatriculation_eur"] = 350                       # forfait manuel prioritaire
        self.assertEqual(score.frais_carte_grise(7, 30, conf), 350)
        with open(os.path.join(os.path.dirname(__file__), "..", "config.example.json"), encoding="utf-8") as f:
            exemple = json.load(f)
        for cle, valeur in DEFAUT.items():  # une seule valeur par constante
            if cle not in ("ebay", "dvsa"):
                self.assertEqual(exemple.get(cle), valeur, cle)

    def _cout(self, conf=None, **kw):
        a = {"prix_eur": 10000, "_alertes": [], **kw}
        conf = dict(json.loads(json.dumps(DEFAUT)), tarif_cheval_fiscal_eur=60.0, **(conf or {}))  # 60 : plafond légal
        return score.cout_rendu(a, {"provision_eur": 0}, conf)

    def test_tarif_cheval_fiscal_par_defaut(self):
        self.assertEqual(DEFAUT["tarif_cheval_fiscal_eur"], 55.4)  # moyenne métropolitaine 2026
        self.assertEqual(score.frais_carte_grise(9, 30, DEFAUT), 263)  # 9 x 55,40 / 2 + 13,76

    def test_statut_societe(self):
        an = date.today().year
        soc = {"statut_acheteur": "societe"}
        _, d = self._cout(soc, pays="GB", annee=an - 31)
        self.assertEqual(d["taxes_import"], 0)                 # collection : pas de droits, TVA déduite
        _, d = self._cout(soc, pays="GB", annee=an - 20)
        self.assertEqual(d["taxes_import"], 1120)              # 10 % de droits seulement
        self.assertIn("déduite", d["note_taxes"])
        conf = dict(json.loads(json.dumps(DEFAUT)), **soc)
        gb_coll = {"prix_eur": 10000, "pays": "GB", "annee": an - 31}
        self.assertEqual(score.tva_revente(gb_coll, 21100, conf)[0], 1100)        # 5,5 % sur tout le prix
        self.assertEqual(score.tva_revente(dict(gb_coll, annee=an - 20), 12000, conf)[0], 2000)  # 20 % sur tout le prix
        es = {"prix_eur": 6000, "pays": "ES", "annee": an - 31}
        self.assertEqual(score.tva_revente(es, 12000, conf)[0], 1000)             # 20 % sur la marge de 6 000
        self.assertEqual(score.tva_revente(es, 5000, conf)[0], 0)                 # pas de marge, pas de TVA
        self.assertEqual(score.tva_revente(gb_coll, 21100, DEFAUT), (0, None))    # particulier : rien
        self.assertEqual(score.tva_revente({"pays": "ES"}, 12000, conf), (0, None))  # prix d'achat inconnu
        modif = dict(gb_coll, _alertes=[{"code": "modifiee"}])
        self.assertEqual(score.tva_revente(modif, 12000, conf)[0], 2000)          # modifiée : plus de 5,5 %

    def test_import_espagne(self):
        total, d = self._cout(prix_eur=8000, pays="ES", annee=date.today().year - 31)
        self.assertNotIn("taxes_import", d)          # Union européenne : pas de douane
        self.assertEqual(d["controle_technique"], 80) # ITV non prouvée de moins de 4 mois : CT français compté (F34300)
        self.assertEqual(d["demarches_espagne"], 9)
        self.assertEqual((d["immatriculation"], d["homologation"]), (284, 90))
        self.assertEqual(total, 8000 + 900 + 80 + 9 + 284 + 90)

    def test_import_uk_plus_de_30_ans(self):
        total, d = self._cout(pays="GB", annee=date.today().year - 31)
        self.assertEqual(d["taxes_import"], round(11200 * 0.055))  # 616, droits exonérés
        self.assertNotIn("attention", d["note_taxes"])
        self.assertEqual(total, 10000 + 1200 + 616 + 284 + 90 + 80)

    def test_import_uk_moins_de_30_ans(self):
        total, d = self._cout(pays="GB", annee=date.today().year - 20, cv=10)
        self.assertEqual(d["taxes_import"], round(11200 * 0.10 + 11200 * 1.10 * 0.20))  # 10 % puis 20 % : 3 584
        self.assertIn("10 % de droits + 20 % de TVA", d["note_taxes"])
        self.assertEqual(d["immatriculation"], 314)  # 10 x 60 / 2 + 13,76
        self.assertEqual(total, 10000 + 1200 + 3584 + 314 + 250 + 80)  # 250 : certificat de conformité

    def test_import_uk_cas_limites(self):
        an = date.today().year
        _, d = self._cout(pays="GB", annee=an - 30)  # 30 ans dans l'année : taux collection, avec alerte
        self.assertEqual(d["taxes_import"], 616)
        self.assertIn("attention", d["note_taxes"])
        _, d = self._cout(pays="GB", annee=an - 35, _alertes=[{"code": "modifiee"}])
        self.assertEqual(d["taxes_import"], 3584)    # modifiée : plus de taux collection
        self.assertEqual(d["homologation"], 250)     # ni d'attestation FFVE
        _, d = self._cout(pays="GB", annee=2016)
        self.assertIn("malus", d["note_malus"])      # 2015 ou après : malus possible, signalé
        self.assertEqual(d["immatriculation"], 284)  # 10 ans tout juste : demi-tarif


def _vente(prix, pays="FR", conduite="gauche", version="base", devise="EUR", date="2025-05-01", atypique=False):
    return {"modele_id": "m", "version_cle": version, "prix": prix, "devise": devise, "pays": pays,
            "conduite": conduite, "date_vente": date, "atypique": atypique}


class VentesReelles(unittest.TestCase):
    FICHE = {"id": "m", "versions": [{"cle": "sport", "bonus": 0.5}, {"cle": "course", "bonus": 4.0}]}

    def test_mediane_france_d_abord(self):
        v = [_vente(8000), _vente(9000), _vente(10000), _vente(3000, pays="GB", conduite="droite", devise="GBP")]
        r = ventes.repere(self.FICHE, v, CONF)
        self.assertEqual((r["valeur"], r["n"], r["niveau"], r["melange"]), (9000, 3, "France", False))

    def test_conduite_a_droite_ramenee_a_gauche(self):
        # 6 000 £ à droite = 6 000 × 1,17 / (1 − 0,25) = 9 360 € à gauche
        v = [_vente(6000, pays="GB", conduite="droite", devise="GBP")] * 3
        r = ventes.repere(self.FICHE, v, CONF)
        self.assertEqual((r["valeur"], r["niveau"]), (9360, "dont Royaume-Uni"))

    def test_ecartees_du_calcul(self):
        v = [_vente(8000), _vente(9000), _vente(50000, atypique=True), _vente(9500, date="2021-06-01"), _vente(9000, devise="USD")]
        self.assertIsNone(ventes.repere(self.FICHE, v, CONF))  # 2 ventes utiles seulement : pas de repère

    def test_version_propre_et_melange(self):
        v = [_vente(15000, version="sport")] * 3 + [_vente(90000, version="course")] * 2
        r = ventes.repere(self.FICHE, v, CONF)
        self.assertEqual((r["valeur"], r["melange"]), (10000, True))  # 15 000 / 1,5 ; « course » jamais mélangée
        self.assertEqual(r["versions"]["sport"]["valeur"], 15000)
        fiche = dict(self.FICHE, prix_repere=r)
        self.assertEqual(ventes.valeur_repere(fiche, "sport")[0], 15000)   # ventes de la version
        self.assertEqual(ventes.valeur_repere(fiche, "course")[0], 90000)  # 2 ventes de la version : préférées à base × écart
        self.assertTrue(r["versions"]["course"]["fragile"])
        sans = dict(self.FICHE, prix_repere=ventes.repere(self.FICHE, v[:3], CONF))
        self.assertEqual(ventes.valeur_repere(sans, "course")[0], 50000)  # aucune vente « course » : base × écart de version

    def test_ventes_de_la_version_avant_repere_fr_extrapole(self):
        fiche = dict(self.FICHE, repere_fr={"valeur": 8000, "note": "guide"})
        fiche["prix_repere"] = ventes.repere(fiche, [_vente(9000)] * 3 + [_vente(90000, version="course")], CONF)
        self.assertEqual(score.repere(fiche, None, CONF), (8000, "guide"))        # base fragile : repere_fr d'abord
        self.assertEqual(score.repere(fiche, "sport", CONF)[0], 12000)            # pas de vente « sport » : repere_fr × 1,5
        self.assertEqual(score.repere(fiche, "course", CONF)[0], 90000)           # une vente réelle bat 8 000 × 5

    def test_fenetre_glissante(self):
        from datetime import date
        v = [_vente(9000, date="2023-06-01")] * 3
        self.assertIsNotNone(ventes.repere(self.FICHE, v, CONF, aujourdhui=date(2026, 12, 10)))
        self.assertIsNone(ventes.repere(self.FICHE, v, CONF, aujourdhui=date(2027, 1, 1)))

    def test_ligne_mal_saisie(self):
        bonne = {"modele_id": "m", "version_cle": "base", "prix": "9000", "devise": "EUR", "frais": "inclus", "date_vente": "2025-05",
                 "type": "enchere", "pays": "FR", "conduite": "gauche", "maison": "Osenat", "url": "https://x.invalid/1",
                 "verifie": "page", "atypique": "non", "km": "120000"}
        self.assertEqual(ventes.lire_vente(dict(bonne), 2)["km"], 120000)
        directe = ventes.lire_vente(dict(bonne, url="", maison="vente directe", km=""), 2)
        self.assertIsNone(directe["km"])
        for champ, valeur in (("conduite", "Gauche"), ("devise", "eur"), ("pays", "France"), ("km", "120 000"), ("prix", "9 000 €"),
                              ("date_vente", "2999-01-01"), ("date_vente", "12/05/2025"), ("frais", "oui"), ("url", "")):
            with self.assertRaisesRegex(ValueError, "ligne 7 : " + ("prix ou km" if champ in ("km", "prix") else champ)):
                ventes.lire_vente(dict(bonne, **{champ: valeur}), 7)

    def test_revente_depuis_les_ventes(self):
        fiche = dict(self.FICHE, prix_repere=ventes.repere(self.FICHE, [_vente(9000)] * 3, CONF))
        valeur, base = score.valeur_marche({"id": 1, "modele_id": "m"}, [], fiche, CONF)
        self.assertEqual(valeur, 9000)  # prix conclus : pas de décote de négociation
        self.assertEqual(base, "repère de la fiche modèle (médiane de 3 ventes réelles de la version de base "
                               "(France, de 9 000 à 9 000 €) · " + ventes.FRAGILE + ")")

    def test_revente_ajustee_du_kilometrage(self):
        v = [dict(_vente(p), km=k) for p, k in ((8000, 150000), (10000, 100000), (12000, 50000))]
        fiche = dict(self.FICHE, prix_repere=ventes.repere(self.FICHE, v, CONF))
        self.assertEqual((fiche["prix_repere"]["mini"], fiche["prix_repere"]["maxi"], fiche["prix_repere"]["km_median"]), (8000, 12000, 100000))
        cible = {"id": 1, "modele_id": "m", "km": 200000}
        valeur, base = score.valeur_marche(cible, [], fiche, CONF)
        self.assertEqual(valeur, 8500)  # 10 000 × 0,85 (deux fois le km médian : −15 %)
        self.assertIn("ajustée du kilométrage (médiane des ventes : 100 000 km)", base)
        self.assertEqual(score.valeur_marche({"id": 1, "modele_id": "m"}, [], fiche, CONF)[0], 10000)  # km inconnu : pas d'ajustement

    def test_ecart_estime_reel(self):
        # une vente de côté, estimée par les autres : 3 ventes à 9 000 et une à 12 000
        v = [_vente(9000)] * 4 + [_vente(12000)]
        e = sorted(ventes.controle([self.FICHE], CONF, v))
        self.assertEqual(len(e), 5)
        self.assertEqual((e[0], e[-1]), (-0.25, 0))  # la vente à 12 000 est estimée 9 000 : −25 %
        self.assertIn("5 ventes · écart médian 0% · biais médian +0%", ventes.resume(e))
        # sur le vrai fichier : garde-fou contre une dégradation du calcul
        from statistics import median
        e = ventes.controle(FICHES, CONF)
        self.assertLessEqual(median(abs(x) for x in e), 0.29)   # 27 % mesuré le 10/12/2026
        self.assertLessEqual(abs(median(e)), 0.05)              # biais médian −2 % mesuré le 10/12/2026

    def test_repere_fragile_jamais_a_creuser(self):
        def verdict(n_ventes):
            conf = dict(CONF, base=os.path.join(tempfile.mkdtemp(), "t.db"))
            con = db.connecter(conf["base"])
            fiche = {"id": "m", "nom": "M", "motifs": ["zzmodele"], "annees": [1985, 2005], "versions": [], "demande": 3, "provision_eur": 0}
            fiche["prix_repere"] = ventes.repere(fiche, [_vente(20000)] * n_ventes, CONF)
            a = normaliser_annonce({"url": "https://x.invalid/1", "titre": "zzmodele 1994 150000 km", "prix": 9000, "pays": "FR",
                                    "description": "1994, 150 000 km, factures, bel état d'origine " * 3}, [fiche], conf)
            db.enregistrer(con, a)
            score.evaluer_tout(con, [fiche], conf)
            r = db.lignes(con)[0]
            con.close()
            return r["score_opportunite"], r["verdict"], fiche["prix_repere"]["fragile"]
        self.assertEqual(verdict(3), (59, "neutre", True))      # 3 ventes : plafonné sous le seuil « à creuser »
        self.assertEqual(verdict(5), (70, "a-creuser", False))  # 5 ventes françaises : plafond habituel des repères

    def test_fichier_des_ventes(self):
        lignes = ventes.charger_ventes()
        self.assertGreaterEqual(len(lignes), 250)
        cles = {f["id"]: {"base"} | {v["cle"] for v in f["versions"]} for f in FICHES}
        for v in lignes:
            self.assertIn(v["version_cle"], cles[v["modele_id"]], v["url"])
            self.assertNotIn("leboncoin", v["url"])
            self.assertRegex(v["date_vente"], r"^20\d\d(-\d\d){0,2}$")
            self.assertIn(v["type"], ("enchere", "annonce_vendue"))
            self.assertIn(v["verifie"], ("page", "extrait"))
            self.assertGreater(v["prix"], 0)
        self.assertGreaterEqual(sum(1 for f in FICHES if f["prix_repere"]), 27)
        cles_ventes = [(v["modele_id"], v["prix"], v["date_vente"], v["maison"]) for v in lignes]
        self.assertEqual(len(cles_ventes), len(set(cles_ventes)), "même vente saisie deux fois")
class Site(unittest.TestCase):
    """Le site « Meilleures offres » passe par vroum_lib : mêmes chiffres, une seule source."""
    GB = {"id": "x1", "url": "https://exemple.test/x1", "titre": "1995 Honda Prelude S", "spec": "2300cc · 88,500 miles · Manual · RHD",
          "prix": 6850, "devise": "GBP", "lieu": "Dunstable", "pays": "GB"}

    def test_meme_cout_que_score(self):
        o = offres.evaluer(self.GB, FICHES, CONF)
        fiche = next(f for f in FICHES if f["id"] == "honda-prelude")
        a = {"prix_eur": score.en_eur(6850, "GBP", CONF), "pays": "GB", "annee": 1995, "conduite": "droite"}
        total, detail = score.cout_rendu(a, fiche, CONF)
        self.assertEqual(o["cout"], total - detail["provision_remise_en_etat"])
        self.assertEqual(o["travaux"], fiche["provision_eur"])
        self.assertEqual(o["marche"], score.repere(fiche, None, CONF)[0])
        self.assertEqual(sum(c or 0 for _, _, c in o["etapes"]), o["cout"] - o["prix_eur"])

    def test_taux_et_frais_viennent_de_la_config(self):
        conf = json.loads(json.dumps(CONF))
        conf["taux_change"]["GBP"] = 1.25
        conf["frais_immatriculation_eur"] = 500
        o = offres.evaluer(self.GB, FICHES, conf)
        self.assertEqual(o["prix_eur"], round(6850 * 1.25))
        self.assertEqual(o["etapes"][-1][2], 500)

    def test_statut_societe_sur_le_site(self):
        part = offres.evaluer(self.GB, FICHES, CONF)
        soc = offres.evaluer(self.GB, FICHES, dict(json.loads(json.dumps(CONF)), statut_acheteur="societe"))
        voiture = {"prix_eur": soc["prix_eur"], "pays": "GB", "annee": self.GB.get("annee") or 1995}
        tva = score.tva_revente(voiture, soc["revente"], dict(CONF, statut_acheteur="societe"))[0]
        self.assertLess(soc["cout"], part["cout"])                       # TVA d'import déduite
        self.assertEqual(soc["marge"], soc["revente"] - soc["cout"] - tva - soc["immo"]["cout"])  # TVA de revente retirée
        self.assertTrue(any("Société" in t for _, t in soc["raisons"]))
        self.assertFalse(any("Société" in t for _, t in part["raisons"]))

    def test_modele_inconnu_ecarte_sans_planter(self):
        inconnue = dict(self.GB, id="x2", titre="1991 Trabant 601")
        with self.assertRaises(offres.AnnonceEcartee):
            offres.evaluer(inconnue, FICHES, CONF)
        build = _charger_build()
        out, ecartees = build.construire([self.GB, inconnue, dict(self.GB, id="x3", titre="Honda Prelude sans année")], FICHES, CONF)
        self.assertEqual([o["id"] for o in out], ["x1"])
        self.assertEqual([t for t, _ in ecartees], ["1991 Trabant 601", "Honda Prelude sans année"])

    def test_versions_et_fiches_du_site(self):
        cas = {"1992 Mercedes 190 D 2.5 (W201) · Diesel": ("mercedes-190", 8500), "1984 Mercedes 190 D (W201) · Diesel": ("mercedes-190", 7000),
               "1987 Mercedes 190 E 2.0": ("mercedes-190", 8000), "Mazda MX-5 Mk2 1.8": ("mazda-mx5-nb", 5000),
               "1990 Mazda MX-5 NA Mk1": ("mazda-mx5-na", 7500), "1988 Toyota Supra MK3 3.0i": ("toyota-supra-mk3", 12000),
               "Mercedes 190 E 2.0, peinture d'origine": ("mercedes-190", 8000),
               # JDM des années 90 (#181) : une GTS-t ne prend pas la cote d'une GT-R, une S14 pas celle d'une S13
               "Nissan Skyline R33 GTS-T 2.5 turbo": ("nissan-skyline", 27000), "Nissan Skyline R32 GT-R": ("nissan-skyline", 50000),
               "Nissan 200SX S13 1.8 Turbo": ("nissan-200sx", 19000), "Nissan 200 SX S14a 2.0 turbo": ("nissan-200sx", 26000),
               "Mitsubishi FTO GR V6": ("mitsubishi-fto", 5000), "Toyota Starlet GT Turbo EP82": ("toyota-starlet-gt", 6000)}
        for titre, (mid, valeur) in cas.items():
            f, v = extract.detecter_modele(titre, FICHES)
            self.assertEqual(f["id"], mid, titre)
            self.assertEqual(score.repere(f, v["cle"] if v else None, CONF)[0], valeur, titre)

    def test_repere_fr_seulement_si_revente_en_france(self):
        fiche = next(f for f in FICHES if f["id"] == "honda-prelude")
        ailleurs = dict(CONF, marche_revente="GB")
        self.assertEqual(score.repere(fiche, None, CONF), (8500, fiche["repere_fr"]["note"]))
        # hors de France : repère calé sur les ventes réelles (data/ventes/ventes.csv), sans décote : prix conclus
        self.assertEqual(score.repere(fiche, None, ailleurs)[0], fiche["prix_repere"]["valeur"])

    def test_aucune_constante_en_dur_dans_build(self):
        with open(os.path.join(RACINE, "site", "build.py"), encoding="utf-8") as f:
            source = f.read()
        self.assertIsNone(re.search(r"(?<![\w.])\d{3,}|\d[.,]\d", source), "site/build.py ne doit définir aucun chiffre")
        with open(os.path.join(RACINE, "site", "page.html"), encoding="utf-8") as f:
            self.assertNotIn("9 000", f.read())

    def test_date_du_releve(self):
        build = _charger_build()
        self.assertEqual(build.date_releve([{"releve": "2026-12-01"}, {"releve": "2026-12-10"}, {}]), "10 décembre 2026")
        self.assertIsNone(build.date_releve([{}]))

    def test_site_entier(self):
        build = _charger_build()
        out, ecartees = build.construire(build.charger_annonces(), FICHES, CONF)
        self.assertEqual(ecartees, [])
        self.assertTrue(out and all(o["prix_eur"] <= preferences.charger()["budget_max_eur"] for o in out))


def _charger_build():
    spec = importlib.util.spec_from_file_location("vroum_site_build", os.path.join(RACINE, "site", "build.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class Quotidien(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.conf = json.loads(json.dumps(DEFAUT))
        self.conf["classicdriver"]["actif"] = False  # pas de réseau dans les tests
        self.conf["releves"] = os.path.join(self.tmp.name, "releves")
        os.makedirs(self.conf["releves"])
        self.con = db.connecter(os.path.join(self.tmp.name, "t.db"))

    def tearDown(self):
        self.con.close()
        self.tmp.cleanup()

    def _releve(self, nom, lignes_csv):
        with open(os.path.join(self.conf["releves"], nom), "w", encoding="utf-8") as f:
            f.write("url,titre,prix,devise,pays,annee,km,description\n" + "\n".join(lignes_csv) + "\n")

    def _faux_ebay(self, prix, erreurs=0):
        def collecteur(con, fiches, conf, modeles, log):
            a = normaliser_annonce({"url": "https://www.ebay.fr/itm/1", "source": "ebay", "pays": "FR", "prix": prix,
                                    "devise": "EUR", "titre": "Honda Prelude 2.2 VTi 1994 150000 km"}, fiches, conf)
            _, etat = db.enregistrer(con, a)
            return {"vues": 1, "gardees": 1, "nouvelles": etat == "nouvelle", "baisses": etat == "baisse", "erreurs": erreurs}
        return collecteur

    def test_releve_importe_une_seule_fois_et_note(self):
        self._releve("a.csv", ["https://x.invalid/1,Honda Prelude 2.2 VTi 1994,6900,EUR,FR,1994,168000,factures"])
        b1 = quotidien.lancer(self.con, FICHES, self.conf, log=lambda *_: None)
        self.assertEqual(b1["ebay_etat"][:11], "non branché")
        self.assertEqual(len(b1["nouvelles"]), 1)
        self.assertIsNotNone(b1["nouvelles"][0]["cout_rendu_eur"])  # notée avant d'être annoncée
        self.assertIn("x.invalid/1", quotidien.rapport_md(b1, self.conf))
        b2 = quotidien.lancer(self.con, FICHES, self.conf, log=lambda *_: None)
        self.assertEqual((b2["releves"], b2["nouvelles"]), ([], []))

    def test_baisse_de_prix_et_disparition(self):
        self.conf["ebay"].update(client_id="x", client_secret="y")
        calme = lambda *_: None  # noqa: E731
        b = quotidien.lancer(self.con, FICHES, self.conf, calme, self._faux_ebay(7000))
        self.assertEqual((len(b["nouvelles"]), b["ebay_etat"]), (1, "ok"))
        b = quotidien.lancer(self.con, FICHES, self.conf, calme, self._faux_ebay(6500))
        self.assertEqual(len(b["nouvelles"]), 0)
        self.assertEqual([(a["prix"], avant) for a, avant in b["baisses"]], [(6500.0, 7000.0)])
        self.assertIn("-7%", quotidien.rapport_md(b, self.conf))
        # non revue depuis longtemps : inactive, sauf si une recherche a échoué ce jour-là
        vide = lambda con, fiches, conf, modeles, log: {"vues": 0, "gardees": 0, "erreurs": 1}  # noqa: E731
        self.con.execute("UPDATE annonces SET derniere_vue='2000-01-01T00:00:00'")
        self.assertEqual(quotidien.lancer(self.con, FICHES, self.conf, calme, vide)["desactivees"], 0)
        vide = lambda con, fiches, conf, modeles, log: {"vues": 0, "gardees": 0, "erreurs": 0}  # noqa: E731
        # non revue depuis plus de 7 jours : supprimée (licence eBay), et non plus seulement inactive
        self.assertEqual(quotidien.lancer(self.con, FICHES, self.conf, calme, vide)["supprimees"], 1)
        self.assertEqual(self.con.execute("SELECT COUNT(*) FROM annonces").fetchone()[0], 0)

    def test_cles_depuis_environnement(self):
        os.environ.update(EBAY_CLIENT_ID="id-env", EBAY_CLIENT_SECRET="secret-env", VROUM_BASE="/tmp/v.db")
        try:
            conf = charger_config(os.path.join(self.tmp.name, "absent.json"))
        finally:
            for k in ("EBAY_CLIENT_ID", "EBAY_CLIENT_SECRET", "VROUM_BASE"):
                del os.environ[k]
        self.assertEqual((conf["ebay"]["client_id"], conf["ebay"]["client_secret"], conf["base"]), ("id-env", "secret-env", "/tmp/v.db"))


class Espagne(unittest.TestCase):
    def test_fiches(self):
        """Une page de test par site : prix comptant, année, km, conduite, modèle, lieu, vendeur."""
        chemins = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "es", "*.json")))
        self.assertGreaterEqual(len(chemins), 8)
        for chemin in chemins:
            with open(chemin, encoding="utf-8") as f:
                cas = json.load(f)
            nom, attendu = os.path.basename(chemin), cas["attendu"]
            a = depuis_capture(cas["capture"], FICHES, CONF)
            self.assertEqual(a["pays"], "ES", nom)
            if attendu.get("refusee"):
                self.assertFalse(garder(a, CONF)[0], nom)
                continue
            self.assertTrue(garder(a, CONF)[0], nom)
            self.assertEqual(a["devise"], "EUR", nom)
            for champ in ("prix", "annee", "km", "conduite", "modele_id", "localisation", "vendeur_type"):
                self.assertEqual(a.get(champ), attendu[champ], f"{nom} : {champ}")
            self.assertEqual(espagne.zone_transport(a.get("localisation")), attendu["zone"], nom)

    def test_coches_com_garde_identifiant(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "es", "coches.com.json"), encoding="utf-8") as f:
            a = depuis_capture(json.load(f)["capture"], FICHES, CONF)
        self.assertIn("?id=3K7LiBkoqT8I", a["url"])

    def test_type_page(self):
        cas = {"https://www.coches.net/bmw-325i-1989-en-barcelona-61234567-covo.aspx": "fiche",
               "https://www.coches.net/bmw/serie-3/segunda-mano/barcelona/": "liste",
               "https://www.milanuncios.com/coches-de-segunda-mano/bmw-635-csi.htm": "liste",
               "https://www.milanuncios.com/porsche-de-segunda-mano/porsche-911-carrera-596857883.htm": "fiche",
               "https://es.wallapop.com/item/bmw-530d-xdrive-1329775021": "fiche",
               "https://es.wallapop.com/coches-segunda-mano/bmw-e92": "liste",
               "https://www.autoscout24.es/lst/bmw/m3/ve_e30": "liste",
               "https://www.coches.com/coches-segunda-mano/audi-a4-en-ourense.htm": "liste",
               "https://www.autocasion.com/coches-segunda-mano/bmw-serie-1-ocasion/116d-8-ref20399160": "fiche",
               "https://www.motor.es/segunda-mano/bmw/serie-4": "liste",
               "https://www.coches.net/clasicos/": "liste",
               "https://www.milanuncios.com/coches-clasicos/": "liste",
               "https://www.coches.net.evil.fr/x-61234567-covo.aspx": None,
               "https://www.leboncoin.fr/ad/voitures/1": None}
        for url, attendu in cas.items():
            self.assertEqual(espagne.type_page(url), attendu, url)

    def test_prix_comptant(self):
        t = extract.normaliser
        cas = {"Financiado 19.790 € Contado 21.990 €": (21990, True),
               "Precio de venta nuevo* 32.800 € Resérvalo por 99€ 6000 €": (6000, False),
               "Antes 45.490 € ahora € 17.900": (17900, False),
               "por 6.000 EUR en Torrent": (6000, False),
               "Reserva online por 300 €\nPrecio 9.000 €": (9000, False),
               "Gastados 3.000 € en facturas. Lo vendo por 7.500 €": (7500, False),
               "9.900 € financiado\n10.900 €": (10900, False),
               "24.500 € Financiado 22.900 €": (24500, False),
               "7.500,00 €": (7500, False),
               "Cuota de 199 €/mes. Precio 12.500€": (12500, False),
               "Lo vendo por 3.500 euros negociables": (3500, False),
               "Precio: 5.000": (5000, False),
               "Motor 2.500 cc, 170 cv, 180.000 km": (None, False)}
        for texte, attendu in cas.items():
            self.assertEqual(espagne.lire_prix(t(texte)), attendu, texte)

    def test_contado_prime_sur_donnees_cachees(self):
        capture = {"url": "https://www.coches.net/honda-prelude-22-vtec-1994-en-madrid-61000001-covo.aspx", "titre": "Honda Prelude 2.2 VTEC",
                   "texte": "Honda Prelude 2.2 VTEC\nPrecio al contado 10.900 €\nFinanciado 9.900 €\nAño 1994\nKilómetros 150.000 km",
                   "jsonld": [json.dumps({"@type": "Car", "name": "Honda Prelude 2.2 VTEC", "offers": {"price": "9900", "priceCurrency": "EUR"}})]}
        self.assertEqual(depuis_capture(capture, FICHES, CONF)["prix"], 10900)
        capture["texte"] = "Honda Prelude 2.2 VTEC\nAño 1994\nKilómetros 150.000 km"
        capture["jsonld"] = [json.dumps({"@type": "Car", "name": "Honda Prelude 2.2 VTEC", "offers": {"price": "10.900", "priceCurrency": "EUR"}})]
        self.assertEqual(depuis_capture(capture, FICHES, CONF)["prix"], 10900)

    def test_annee_km_texte_libre(self):
        t = extract.normaliser
        annees = {"Publicado el 03/2005. Honda Prelude 1994": 1994, "Taller desde 1990. Prelude de 1996": 1996,
                  "Prelude del 94 en buen estado": 1994, "ITV hasta 2027, coche de 1991": 1991}
        for texte, attendu in annees.items():
            self.assertEqual(espagne.lire_annee(t(texte)), attendu, texte)
        kms = {"Distribución cambiada a los 150.000 km. Tiene 172.000 km": 172000, "Motor nuevo con 20.000 km. 285.000 km de carrocería": 285000,
               "180mil km": 180000, "180 mil km": 180000, "km reales 200.000": 200000, "185 000 km": 185000, "85.000 millas": 136794,
               "1995 259.000 km Gasolina": 259000, "Garantía de 20.000 km. Marca 90.000 km": 90000}
        for texte, attendu in kms.items():
            self.assertEqual(espagne.lire_km(t(texte)), attendu, texte)

    def test_alertes_espagne(self):
        def codes(desc, **kw):
            return {x["code"] for x in espagne.alertes({"titre": "Honda Prelude", "description": desc, **kw})}
        self.assertIn("es-precinto", codes("Coche precintado por Hacienda"))
        self.assertIn("es-pour-pieces", codes("Solo para despiece"))
        self.assertIn("es-km-non-reels", codes("Los km no son reales, marcador parado"))
        self.assertIn("es-baja", codes("Está dado de baja temporal"))
        self.assertIn("es-importee", codes("Importado de Alemania en 2015"))
        self.assertIn("es-historico", codes("Con matrícula histórica"))
        self.assertIn("es-prix-ambigu", codes("9.900 €\n9.000 €"))
        self.assertIn("es-ceuta-melilla", codes("", localisation="Melilla"))
        self.assertEqual(codes("Coche en buen estado, 6.000 €"), {"es-informe-dgt"})
        self.assertNotIn("es-precinto", codes("Sin precinto ni embargo"))

    def test_itv(self):
        t = extract.normaliser
        self.assertEqual(espagne.lire_itv(t("ITV en vigor hasta octubre de 2027")), {"etat": "valide", "echeance": (2027, 10)})
        self.assertEqual(espagne.lire_itv(t("ITV hasta 05/2027")), {"etat": "valide", "echeance": (2027, 5)})
        self.assertEqual(espagne.lire_itv(t("Se vende sin ITV"))["etat"], "absente")
        self.assertEqual(espagne.lire_itv(t("ITV recién pasada"))["etat"], "recente")
        self.assertIsNone(espagne.lire_itv(t("Coche en buen estado")))
        for texte in ("no tiene la itv pasada", "le falta pasar la itv", "ITV vencida"):
            self.assertEqual(espagne.lire_itv(t(texte))["etat"], "absente", texte)
        self.assertEqual(espagne.lire_itv(t("Próxima ITV: 09/2027"))["echeance"], (2027, 9))
        self.assertEqual(espagne.lire_itv(t("ITV hasta 12/26"))["echeance"], (2026, 12))

    def test_zones(self):
        cas = {"Barcelona": "nord-est", "Marbella (Málaga)": "sud", "ES-46183 l' Eliana": "nord-est", "Bilbao": "nord", "Madrid": "centre",
               "Vigo": "nord-ouest", "Palma de Mallorca": "baleares", "Las Palmas": "canaries", "Torrent": "nord-est", "Palma": "baleares", "Jerez": "sud",
               "28001 Madrid": "centre", "Getafe": "centre", "Bretagne": None, "": None}
        for lieu, zone in cas.items():
            self.assertEqual(espagne.zone_transport(lieu), zone, lieu)

    def test_couts(self):
        jour = date(2026, 12, 10)
        base = {"titre": "BMW 325i E30", "prix_eur": 20000, "annee": 1990}
        # ITV jusqu'en octobre 2027 : passée en octobre 2026, moins de 6 mois, reconnue en France
        d = espagne.couts(dict(base, localisation="Barcelona", description="ITV hasta octubre de 2027"), CONF, 900, jour)
        self.assertEqual((d["transport"], d["demarches_espagne"]), (775, 9))
        self.assertNotIn("controle_technique", d)
        # ITV jusqu'en mars 2027 : passée en mars 2026, trop ancienne
        d = espagne.couts(dict(base, localisation="Sevilla", description="ITV hasta marzo de 2027"), CONF, 900, jour)
        self.assertEqual((d["transport"], d["controle_technique"]), (1075, 80))
        # province inconnue : forfait Espagne ; Canaries : TVA à l'importation
        d = espagne.couts(dict(base, localisation="Villanueva", description=""), CONF, 900, jour)
        self.assertEqual((d["transport"], d["controle_technique"]), (900, 80))
        # matrícula histórica : l'ITV n'est plus annuelle, on ne déduit pas son âge de l'échéance
        d = espagne.couts(dict(base, localisation="Barcelona", description="Matrícula histórica, ITV hasta octubre de 2027"), CONF, 900, jour)
        self.assertEqual(d["controle_technique"], 80)
        # Ceuta et Melilla : forfait et message dédié, pas celui d'une zone inconnue
        d = espagne.couts(dict(base, localisation="Melilla", description=""), CONF, 900, jour)
        self.assertIn("Melilla", d["note_transport"])
        d = espagne.couts(dict(base, localisation="Las Palmas", description=""), CONF, 900, jour)
        self.assertEqual(d["taxes_import"], round((20000 + 2475) * 0.20))

    def test_cout_rendu_espagne(self):
        a = {"prix_eur": 20000, "pays": "ES", "annee": 1990, "conduite": "gauche", "localisation": "Madrid", "titre": "BMW 325i", "description": "", "_alertes": []}
        total, detail = score.cout_rendu(a, None, CONF)
        self.assertEqual(detail["transport"], 875)
        self.assertNotIn("taxes_import", detail)
        self.assertEqual(total, 20000 + 875 + 9 + 80 + detail["immatriculation"] + detail["homologation"] + 2000)
        # hors Espagne, rien ne change
        _, fr = score.cout_rendu(dict(a, pays="FR"), None, CONF)
        self.assertNotIn("demarches_espagne", fr)


if __name__ == "__main__":
    unittest.main()
