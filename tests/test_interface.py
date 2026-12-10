"""Gabarit de la page « Meilleures offres » : les emplacements que build.py et l'affichage attendent."""
import os
import re
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _gabarit():
    with open(os.path.join(RACINE, "site", "page.html"), encoding="utf-8") as f:
        return f.read()


class TestGabarit(unittest.TestCase):
    def test_emplacements(self):
        page = _gabarit()
        for repere in ("__DATA__", "__MAJ__", "__PLAFOND__", "__TAUX__", "<!--ACHETEURS-->",
                       'id="tuiles"', 'id="marche"', 'id="filtres"', 'id="tri"', 'id="main"'):
            self.assertIn(repere, page)

    def test_aucun_montant_en_dur(self):
        # Les montants viennent des données : aucun nombre d'au moins deux chiffres suivi de € ou de £ dans le gabarit.
        self.assertIsNone(re.search(r"\d{2}[\d  ]*\s?[€£]", _gabarit()))

    def test_page_generee_sans_emplacement_oublie(self):
        index = os.path.join(RACINE, "site", "index.html")
        with open(index, encoding="utf-8") as f:
            self.assertIsNone(re.search(r"__[A-Z]+__", f.read()))


if __name__ == "__main__":
    unittest.main()
