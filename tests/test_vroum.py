import json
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
            if f["prix_repere"]:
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


if __name__ == "__main__":
    unittest.main()
