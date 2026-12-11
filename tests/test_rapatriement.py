"""Bulle « La ramener » : façons de rapatrier une voiture, coût et risque, conseil prix/sécurité (issue #145)."""
import json
import os
import re
import unittest

from vroum_lib import rapatriement as r

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Conseil(unittest.TestCase):
    def test_voiture_bon_marche_depuis_l_angleterre_on_va_la_chercher(self):
        o = r.options("GB", 1200, 3000)
        self.assertEqual(o[0]["nom"], "Aller la chercher")
        self.assertTrue(o[0]["conseil"]) ; self.assertEqual(sum(x["conseil"] for x in o), 1)

    def test_voiture_plus_chere_le_camion_l_emporte(self):
        o = r.options("GB", 1200, 9000)
        self.assertEqual(o[0]["nom"], "Camion porte-voitures")
        self.assertEqual(o[0]["cout"], 1200)  # même transport que le coût rendu

    def test_egalite_le_plus_sur_gagne(self):
        # 750 + 12 % de 5 000 = 1 350 = 1 200 + 3 % de 5 000
        self.assertEqual(r.options("GB", 1200, 5000)[0]["risque"], "faible")

    def test_agent_seulement_hors_union_europeenne(self):
        noms = lambda p: {x["nom"] for x in r.options(p, 900, 6000)}
        self.assertIn("Agent d'import", noms("GB"))
        self.assertNotIn("Agent d'import", noms("ES"))
        self.assertNotIn("Agent d'import", noms("FR"))

    def test_en_france_le_deplacement_compte_est_celui_d_aller_la_chercher(self):
        o = {x["nom"]: x for x in r.options("FR", 250, 5000)}
        self.assertEqual(o["Aller la chercher"]["cout"], 250)
        self.assertEqual(o["Camion porte-voitures"]["cout"], r.CAMION_FRANCE_EUR)

    def test_risques_connus(self):
        for p in ("GB", "ES", "FR", "autre"):
            for x in r.options(p, 1000, 6000):
                self.assertIn(x["risque"], r.RISQUE_PART)


class Site(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(RACINE, "site", "page.html"), encoding="utf-8") as f:
            self.page = f.read()

    def test_bulle_ouvrable_et_icone(self):
        self.assertIn('<details class="ramener">', self.page)
        self.assertIn('<symbol id="ic-camion"', self.page)
        self.assertIn("${ramener(a)}", self.page)

    def test_aucun_chiffre_de_cout_dans_la_page(self):
        bloc = self.page[self.page.index("const ramener="):self.page.index("const bulles=")]
        self.assertIsNone(re.search(r"\d{2,}", bloc))


class TvaSociete(unittest.TestCase):
    """Issue #157 : le site affiche toujours le cas société, avec son hypothèse de TVA."""
    def test_import_tva_sur_tout_le_prix_et_france_sur_la_marge(self):
        with open(os.path.join(RACINE, "site", "data.json"), encoding="utf-8") as f:
            offres = json.load(f)
        gb = [o for o in offres if o["pays"] == "GB" and o.get("societe")]
        fr = [o for o in offres if o["pays"] == "FR" and o.get("societe")]
        self.assertTrue(gb and fr)
        self.assertIn("tout le prix de revente", gb[0]["societe"]["note"])
        self.assertIn("sur la marge", fr[0]["societe"]["note"])
        self.assertTrue(any(r[1].startswith("En société : bénéfice") for r in gb[0]["raisons"]))
