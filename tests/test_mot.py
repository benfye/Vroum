"""Analyse de l'historique MOT : chaque alerte est expliquée et citée. Aucun appel réseau."""
import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import mot  # noqa: E402

JOUR = date(2026, 12, 10)


def test(jour, miles, resultat="PASSED", defauts=(), unite="MI", lecture="READ"):
    return {"completedDate": jour + "T10:00:00.000Z", "testResult": resultat, "odometerValue": str(miles), "odometerUnit": unite,
            "odometerResultType": lecture, "defects": [{"text": t, "type": ty, "dangerous": ty == "DANGEROUS"} for t, ty in defauts]}


def analyser(tests, annonce=None, **vehicule):
    res, alertes = mot.analyser_historique({"make": "HONDA", "model": "PRELUDE", "motTests": tests, **vehicule}, annonce, aujourdhui=JOUR)
    return res, {a["code"]: a for a in alertes}


class Compteur(unittest.TestCase):
    def test_historique_propre(self):
        res, alertes = analyser([test("2020-05-01", 60000), test("2021-05-01", 62000), test("2022-05-01", 64000)], {"km": 104000, "titre": "Honda Prelude"})
        self.assertEqual(alertes, {})
        self.assertEqual(res["releves"][-1], ("2022-05-01", 102998))

    def test_vrai_recul_bloquant(self):
        _, alertes = analyser([test("2019-05-01", 90000), test("2021-05-01", 62000), test("2022-05-01", 63000)])
        a = alertes["mot-km-recule"]
        self.assertEqual((a["gravite"], a["poids"]), ("bloquant", 60))
        self.assertIn("2019-05-01", a["message"])
        self.assertIn("2021-05-01", a["message"])

    def test_recul_apres_progression_plausible_reste_bloquant(self):
        """50 000 puis 90 000 en deux ans (plausible) puis 62 000 : ce n'est pas une faute de frappe."""
        _, alertes = analyser([test("2017-05-01", 50000), test("2019-05-01", 90000), test("2021-05-01", 62000), test("2022-05-01", 63000)])
        self.assertIn("mot-km-recule", alertes)
        self.assertNotIn("mot-km-saisie", alertes)

    def test_faute_de_frappe_haute(self):
        """62 000, 162 000, 64 000 : un chiffre en trop au milieu, pas un compteur trafiqué."""
        _, alertes = analyser([test("2020-05-01", 62000), test("2021-05-01", 162000), test("2022-05-01", 64000)])
        self.assertNotIn("mot-km-recule", alertes)
        self.assertEqual((alertes["mot-km-saisie"]["gravite"], alertes["mot-km-saisie"]["poids"]), ("faible", 5))

    def test_faute_de_frappe_basse(self):
        _, alertes = analyser([test("2020-05-01", 60000), test("2021-05-01", 6200), test("2022-05-01", 64000)])
        self.assertNotIn("mot-km-recule", alertes)
        self.assertIn("mot-km-saisie", alertes)

    def test_tour_de_compteur_cinq_chiffres(self):
        _, alertes = analyser([test("2019-05-01", 97000), test("2020-05-01", 1500), test("2021-05-01", 4000)])
        self.assertNotIn("mot-km-recule", alertes)
        self.assertIn("100 000", alertes["mot-km-tour-compteur"]["message"])

    def test_changement_d_unite(self):
        _, alertes = analyser([test("2020-05-01", 60000), test("2021-05-01", 99000, unite="KM")])
        self.assertIn("mot-unite-change", alertes)
        self.assertNotIn("mot-km-recule", alertes)

    def test_compteur_illisible(self):
        _, alertes = analyser([test("2020-05-01", 60000), test("2021-05-01", 0, lecture="UNREADABLE")])
        self.assertIn("1 contrôle", alertes["mot-km-illisible"]["message"])


class Rouille(unittest.TestCase):
    def test_tuyaux_de_frein_ne_sont_pas_la_caisse(self):
        banal = [("Brake pipe corroded, covered in grease", "ADVISORY")]
        _, alertes = analyser([test("2020-05-01", 60000, defauts=banal), test("2021-05-01", 61000, defauts=banal)])
        self.assertNotIn("mot-rouille", alertes)
        _, alertes = analyser([test("2020-05-01", 60000, defauts=banal), test("2021-05-01", 61000, defauts=banal), test("2022-05-01", 62000, defauts=banal)])
        self.assertEqual(alertes["mot-corrosion-usure"]["poids"], 5)

    def test_caisse_en_echec_suffit(self):
        _, alertes = analyser([test("2022-05-01", 62000, "FAILED", [("Offside sill excessively corroded", "MAJOR")]), test("2022-05-20", 62010)])
        a = alertes["mot-rouille"]
        self.assertEqual((a["gravite"], a["poids"]), ("fort", 25))
        self.assertIn("Offside sill", a["message"])
        self.assertIn("2022-05-01", a["message"])

    def test_une_seule_remarque_de_caisse_ne_suffit_pas(self):
        _, alertes = analyser([test("2021-05-01", 61000, defauts=[("Subframe corroded but not seriously weakened", "ADVISORY")]), test("2022-05-01", 62000)])
        self.assertNotIn("mot-rouille", alertes)

    def test_ancienne_api_rfr_and_comments(self):
        t = test("2022-05-01", 62000, "FAILED")
        del t["defects"]
        t["rfrAndComments"] = [{"text": "Nearside rear suspension component mounting prescribed area is excessively corroded", "type": "FAIL", "dangerous": False}]
        t["completedDate"] = "2022.05.01 09:33:08"
        _, alertes = analyser([t])
        self.assertIn("mot-rouille", alertes)


class EtatRecent(unittest.TestCase):
    def test_dangereux_ancien_ne_pese_pas(self):
        vieux = [("Tyre tread depth below requirements", "DANGEROUS")]
        res, alertes = analyser([test("2012-05-01", 40000, "FAILED", vieux), test("2012-05-03", 40010), test("2021-05-01", 61000), test("2022-05-01", 62000)])
        self.assertNotIn("mot-dangereux", alertes)
        self.assertTrue(any("plus anciens" in r for r in res["resume"]))

    def test_dangereux_recent(self):
        _, alertes = analyser([test("2021-05-01", 61000), test("2022-05-01", 62000, "FAILED", [("Brake disc fractured", "DANGEROUS")])])
        self.assertIn("Brake disc fractured", alertes["mot-dangereux"]["message"])
        self.assertIn("Brake disc fractured", alertes["mot-dernier-echec"]["message"])

    def test_trou_dans_l_historique(self):
        res, _ = analyser([test("2015-05-01", 60000), test("2019-06-01", 60500)])
        self.assertTrue(any("Pas de MOT entre 2015-05-01 et 2019-06-01" in r for r in res["resume"]))


class CroisementAnnonce(unittest.TestCase):
    TESTS = [test("2021-05-01", 61000), test("2022-05-01", 62000)]

    def test_annonce_sous_le_mot(self):
        _, alertes = analyser(self.TESTS, {"km": 80000, "titre": "Honda Prelude"})
        self.assertEqual(alertes["mot-km-annonce"]["gravite"], "bloquant")

    def test_miles_pris_pour_des_km(self):
        _, alertes = analyser(self.TESTS, {"km": 62500, "titre": "Honda Prelude"})
        self.assertNotIn("mot-km-annonce", alertes)
        a = alertes["mot-km-unite"]
        self.assertEqual((a["gravite"], a["poids"]), ("fort", 30))
        self.assertIn("62 000 miles", a["message"])

    def test_plaque_d_une_autre_voiture(self):
        _, alertes = analyser(self.TESTS, {"km": 100000, "titre": "Mazda MX-5 1.6"})
        self.assertIn("HONDA PRELUDE", alertes["mot-identite"]["message"])
        _, alertes = analyser(self.TESTS, {"km": 100000, "titre": "1994 Honda Prelude 2.3"})
        self.assertNotIn("mot-identite", alertes)

    def test_alias_de_marque(self):
        res, alertes = mot.analyser_historique({"make": "MERCEDES-BENZ", "model": "190", "motTests": self.TESTS}, {"km": 100000, "titre": "Mercedes 190E 2.0"}, aujourdhui=JOUR)
        self.assertNotIn("mot-identite", {a["code"] for a in alertes})

    def test_import_immatricule_tard(self):
        _, alertes = analyser(self.TESTS, manufactureDate="1996-06-30", registrationDate="2003-09-01")
        self.assertIn("1996", alertes["mot-import"]["message"])
        self.assertIn("2003", alertes["mot-import"]["message"])
        _, alertes = analyser(self.TESTS, manufactureDate="1996-06-30", registrationDate="1996-08-01")
        self.assertNotIn("mot-import", alertes)

    def test_aucun_controle(self):
        _, alertes = analyser([], {"annee": 1996, "titre": "Honda Prelude"})
        self.assertIn("mot-aucun", alertes)
        res, alertes = analyser([], {"annee": 1984, "titre": "Honda Prelude"})
        self.assertNotIn("mot-aucun", alertes)
        self.assertTrue(any("40 ans" in r for r in res["resume"]))

    def test_chaque_alerte_s_explique(self):
        _, alertes = analyser([test("2019-05-01", 90000), test("2021-05-01", 62000, "FAILED", [("Sill excessively corroded", "MAJOR")])], {"km": 50000, "titre": "Mazda MX-5"})
        self.assertGreaterEqual(len(alertes), 4)
        for a in alertes.values():
            self.assertGreaterEqual(len(a["message"]), 40, a["code"])


if __name__ == "__main__":
    unittest.main()
