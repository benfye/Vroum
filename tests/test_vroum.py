import json
from datetime import date
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import db, extract, mot, score, signaux  # noqa: E402
from vroum_lib.config import DEFAUT, charger_fiches  # noqa: E402
from vroum_lib.importers import depuis_capture, garder, normaliser_annonce  # noqa: E402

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
        # 9 CV par défaut, plus de 10 ans : 9 x 60 / 2 + 13,76 = 284 ; + FFVE véhicule importé 90
        self.assertEqual(detail["immatriculation"], 284 + 90)
        self.assertEqual(detail["controle_technique"], 80)  # MOT anglais non accepté

    def test_frais_import_sources_officielles(self):
        conf = json.loads(json.dumps(DEFAUT))
        self.assertEqual(score.frais_carte_grise(7, 30, conf), 224)   # 7 x 60 / 2 + 13,76
        self.assertEqual(score.frais_carte_grise(7, 9, conf), 434)    # moins de 10 ans : plein tarif
        conf["tarif_cheval_fiscal_eur"] = 54.95                       # Île-de-France 2026
        self.assertEqual(score.frais_carte_grise(7, 30, conf), 206)
        conf["frais_immatriculation_eur"] = 350                       # forfait manuel prioritaire
        self.assertEqual(score.frais_carte_grise(7, 30, conf), 350)
        conf = json.loads(json.dumps(DEFAUT))
        an = date.today().year
        es = {"prix_eur": 8000, "pays": "ES", "annee": an - 31, "_alertes": []}
        _, d = score.cout_rendu(es, {"provision_eur": 0}, conf)
        self.assertNotIn("taxes_import", d)          # Union européenne : pas de douane
        self.assertNotIn("controle_technique", d)    # contrôle fait dans l'UE accepté
        self.assertEqual(d["immatriculation"], 284 + 90)
        gb = {"prix_eur": 10000, "pays": "GB", "annee": an - 20, "cv": 10, "_alertes": []}
        total, d = score.cout_rendu(gb, {"provision_eur": 0}, conf)
        self.assertEqual(d["taxes_import"], round(11200 * 0.10 + 11200 * 1.10 * 0.20))  # 10 % puis 20 % : 3 584
        self.assertEqual(d["immatriculation"], 314)  # 10 x 60 / 2 + 13,76, pas de FFVE avant 30 ans
        self.assertEqual(total, 10000 + 1200 + 3584 + 314 + 80)
        with open(os.path.join(os.path.dirname(__file__), "..", "config.example.json"), encoding="utf-8") as f:
            exemple = json.load(f)
        for cle in ("frais_ffve_eur", "tarif_cheval_fiscal_eur", "frais_controle_technique_eur", "taxe_import_collection"):
            self.assertEqual(exemple[cle], DEFAUT[cle])  # une seule valeur par constante


if __name__ == "__main__":
    unittest.main()
