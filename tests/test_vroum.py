import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import db, extract, mot, score, signaux, ventes  # noqa: E402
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
        self.assertEqual(ventes.valeur_repere(fiche, "course")[0], 50000)  # base × écart de version

    def test_revente_depuis_les_ventes(self):
        fiche = dict(self.FICHE, prix_repere=ventes.repere(self.FICHE, [_vente(9000)] * 3, CONF))
        valeur, base = score.valeur_marche({"id": 1, "modele_id": "m"}, [], fiche, CONF)
        self.assertEqual(valeur, 8280)  # 9 000 × 0,92 : la décote de négociation reste appliquée
        self.assertEqual(base, "repère de la fiche modèle (médiane de 3 ventes réelles de la version de base (France))")

    def test_fichier_des_ventes(self):
        lignes = ventes.charger_ventes()
        self.assertGreaterEqual(len(lignes), 250)
        cles = {f["id"]: {"base"} | {v["cle"] for v in f["versions"]} for f in FICHES}
        for v in lignes:
            self.assertIn(v["version_cle"], cles[v["modele_id"]], v["url"])
            self.assertTrue(v["url"].startswith("http") and "leboncoin" not in v["url"], v["url"])
            self.assertRegex(v["date_vente"], r"^20\d\d(-\d\d){0,2}$")
            self.assertIn(v["type"], ("enchere", "annonce_vendue"))
            self.assertIn(v["verifie"], ("page", "extrait"))
            self.assertGreater(v["prix"], 0)
        self.assertGreaterEqual(sum(1 for f in FICHES if f["prix_repere"]), 27)


if __name__ == "__main__":
    unittest.main()
