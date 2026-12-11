"""Constats d'Unslop Anything (issue #187) : champs étiquetés, focus visible, réglages du détecteur cohérents."""
import json
import os
import re
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _lire(*chemin):
    with open(os.path.join(RACINE, *chemin), encoding="utf-8") as f:
        return f.read()


class TestChampsEtiquetes(unittest.TestCase):
    """Un texte d'exemple (placeholder) disparaît à la saisie : chaque champ garde une vraie étiquette."""

    def test_chaque_champ_a_une_etiquette(self):
        page = _lire("web", "index.html")
        for balise in re.finditer(r"<(input|textarea)\b[^>]*\bplaceholder=[^>]*>", page):
            champ = balise.group(0)
            ident = re.search(r'\bid="([^"$]+)"', champ)
            avant = page[:balise.start()]
            dans_label = avant.rfind("<label") > avant.rfind("</label>")
            par_for = ident and f'<label for="{ident.group(1)}"' in page
            par_aria = "aria-label=" in champ
            self.assertTrue(dans_label or par_for or par_aria, f"champ sans étiquette : {champ[:80]}")

    def test_notes_et_immatriculation(self):
        page = _lire("web", "index.html")
        self.assertIn('<label for="p-notes">Notes</label>', page)
        self.assertRegex(page, r'<label>Immatriculation UK <input id="p-immat"')


class TestFocusVisible(unittest.TestCase):
    def test_liste_des_dossiers(self):
        self.assertIn(".liste a:focus-visible{outline:", _lire("web", "dossier.html"))


class TestReglagesDetecteur(unittest.TestCase):
    def test_chemins_ignores_existent_et_sont_generes(self):
        conf = json.loads(_lire(".unslop-anything", "config.json"))
        for chemin in conf["ignorePaths"]:
            self.assertTrue(os.path.isfile(os.path.join(RACINE, chemin)), chemin)
        chart = _lire(".unslop-anything", "chart.md")
        for regle in conf["ignoreRules"]:
            self.assertIn(f"- {regle} :", chart, f"règle ignorée sans raison écrite : {regle}")

    def test_skill_present(self):
        self.assertTrue(os.path.isfile(os.path.join(RACINE, ".claude", "skills", "unslop-anything", "SKILL.md")))
        self.assertTrue(os.path.isfile(os.path.join(RACINE, ".claude", "skills", "unslop-anything", "scripts", "detect.js")))


if __name__ == "__main__":
    unittest.main()
