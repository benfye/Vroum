"""Allemagne comme pays d'achat (issue #193) : transport sourcé, pas de douane, marché eBay.de."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import config, extract, preferences, score  # noqa: E402


def conf():
    c = config.charger_config(os.path.join(os.path.dirname(__file__), "absent.json"))
    c["statut_acheteur"] = "particulier"
    return c


class TestAllemagne(unittest.TestCase):
    def test_transport_900_et_pas_de_douane(self):
        c = conf()
        self.assertEqual(c["transport_eur"]["DE"], 900)
        _, d = score.cout_rendu({"prix_eur": 5000, "pays": "DE", "annee": 1992},
                                {"id": "x", "provision_eur": 2000, "cv": 9}, c)
        self.assertEqual(d["transport"], 900)
        self.assertNotIn("taxes_import", d)  # UE : pas de douane

    def test_ebay_de_et_url(self):
        self.assertEqual(preferences.MARCHE_EBAY["DE"], "EBAY_DE")
        self.assertIn("DE", preferences.DEFAUT["pays"])
        self.assertEqual(extract.pays_depuis_url("https://www.ebay.de/itm/1"), "DE")


if __name__ == "__main__":
    unittest.main()
