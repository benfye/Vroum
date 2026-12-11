"""Onglet Enchères (issue #180) : lots à venir chiffrés comme les annonces, enchère max, page publique."""
import importlib.util
import json
import os
import sys
import unittest
from datetime import date

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
sys.path.insert(0, os.path.join(RACINE, "site"))

from vroum_lib import encheres, offres, priorite  # noqa: E402
from vroum_lib.config import DEFAUT, charger_fiches  # noqa: E402

FICHES = charger_fiches()
CONF = json.loads(json.dumps(DEFAUT))
AUJ = date(2026, 12, 11)


def charger_page():
    spec = importlib.util.spec_from_file_location("vroum_site_encheres_tests", os.path.join(RACINE, "site", "encheres.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


PAGE = charger_page()


def lot(**champs):
    base = {"id": "AN-1", "url": "https://angliacarauctions.co.uk/auctions/x/1-1995-mercedes-w124-e280-estate",
            "titre": "1995 Mercedes W124 E280 Estate", "spec": "2799cc · 174,919 miles · Automatic · RHD", "annee": 1995,
            "devise": "GBP", "estimation": [2500, 3500], "enchere": None, "lieu": "King's Lynn", "pays": "GB",
            "date": "2027-01-30", "date_fin": "2027-01-31"}
    base.update(champs)
    return base


class ChiffrageLot(unittest.TestCase):
    def test_chiffre_a_l_estimation_basse_comme_une_annonce(self):
        o = encheres.evaluer_lot(lot(), FICHES, CONF, AUJ)
        a = offres.evaluer(dict(lot(), prix=2500), FICHES, CONF)
        self.assertEqual((o["base"], o["marge"], o["cout"]), ("estimation", a["marge"], a["cout"]))
        self.assertGreater(o["frais"]["encheres"], 0)  # prime acheteur Anglia comptée
        self.assertEqual(o["maison"], "Anglia Car Auctions")
        self.assertEqual(o["jours"], 50)

    def test_enchere_en_cours_prioritaire(self):
        o = encheres.evaluer_lot(lot(enchere=3000), FICHES, CONF, AUJ)
        self.assertEqual((o["base"], o["prix"]), ("enchere", 3000))

    def test_enchere_max_est_le_prix_max_de_a_appeler(self):
        o = encheres.evaluer_lot(lot(), FICHES, CONF, AUJ)
        self.assertEqual(o["plafond"], priorite.prix_max(lot(), FICHES, CONF))
        self.assertIsNotNone(o["plafond"])
        # au plafond, le bénéfice couvre encore la réserve ; un peu au-dessus, plus
        self.assertGreaterEqual(offres.evaluer(dict(lot(), prix=o["plafond"]), FICHES, CONF)["net"], 0)
        self.assertLess(offres.evaluer(dict(lot(), prix=o["plafond"] + 50), FICHES, CONF)["net"], 0)

    def test_sans_estimation_chiffre_au_plafond(self):
        o = encheres.evaluer_lot(lot(estimation=None), FICHES, CONF, AUJ)
        self.assertEqual((o["base"], o["prix"]), ("plafond", o["plafond"]))

    def test_estimation_basse_sous_le_plancher_prend_la_haute(self):
        o = encheres.evaluer_lot(lot(estimation=[500, 2000]), FICHES, CONF, AUJ)
        self.assertEqual((o["base"], o["prix"]), ("estimation", 2000))

    def test_vente_passee_ecartee(self):
        with self.assertRaisesRegex(offres.AnnonceEcartee, "terminée"):
            encheres.evaluer_lot(lot(date="2026-12-01", date_fin="2026-12-02"), FICHES, CONF, AUJ)

    def test_dernier_jour_encore_montre(self):
        self.assertEqual(encheres.evaluer_lot(lot(date="2026-12-10", date_fin="2026-12-11"), FICHES, CONF, AUJ)["jours"], -1)

    def test_estimation_illisible(self):
        with self.assertRaisesRegex(offres.AnnonceEcartee, "estimation"):
            encheres.evaluer_lot(lot(estimation=[3500, 2500]), FICHES, CONF, AUJ)

    def test_budget_et_doublon(self):
        out, ec = encheres.evaluer_tous([lot(), lot(), lot(id="AN-2", estimation=[9000, 10000])], FICHES, CONF, 9000, AUJ)
        self.assertEqual([o["id"] for o in out], ["AN-1"])
        self.assertEqual(len(ec), 2)


class PageEncheres(unittest.TestCase):
    def test_lots_du_depot_lisibles(self):
        lots = PAGE.charger_lots()
        self.assertTrue(lots)
        out, ecartes = encheres.evaluer_tous(lots, FICHES, CONF, 9000, AUJ)
        self.assertTrue(out)
        self.assertFalse([r for _, r in ecartes if "illisible" in r or "imprévue" in r])

    def test_page_remplie_et_liee(self):
        out, _ = encheres.evaluer_tous([lot()], FICHES, CONF, 9000, AUJ)
        with open(os.path.join(RACINE, "site", "encheres_page.html"), encoding="utf-8") as f:
            html = PAGE.rendre(out, CONF, f.read(), AUJ)
        self.assertNotRegex(html.split("<script>")[0], r"__[A-Z]+__")
        self.assertIn("Enchère max", html)
        self.assertIn("sam. 30 et dim. 31 janv. 2027", html)
        for nom in ("page.html", "tableau_page.html", "gestion_page.html", "dossiers_page.html"):
            with open(os.path.join(RACINE, "site", nom), encoding="utf-8") as f:
                self.assertIn('href="encheres.html"', f.read(), nom)


if __name__ == "__main__":
    unittest.main()
