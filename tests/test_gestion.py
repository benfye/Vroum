"""Tableau de bord de gestion : calculs (node tests/gestion_test.js), page générée, contrôle avant publication."""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
sys.path.insert(0, os.path.join(RACINE, "site"))

import gestion  # noqa: E402
from vroum_lib.config import charger_config, charger_fiches  # noqa: E402

_spec = importlib.util.spec_from_file_location("verifier_public", os.path.join(RACINE, "site", "verifier_public.py"))
verifier = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(verifier)


class Calculs(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "node absent : calculs de gestion non testés ici")
    def test_calculs_de_gestion(self):
        r = subprocess.run(["node", os.path.join(RACINE, "tests", "gestion_test.js")], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    @unittest.skipUnless(shutil.which("node"), "node absent : micro-animations non testées ici")
    def test_calculs_de_mouvement(self):
        r = subprocess.run(["node", os.path.join(RACINE, "tests", "mouvement_test.js")], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jointes = gestion.offres_jointes(gestion.build.charger_annonces(), charger_fiches(), charger_config(None))
        cls.page = gestion.rendre(cls.jointes, "10 décembre 2026")

    def test_gabarit_rempli_et_scripts_joints(self):
        self.assertIsNone(re.search(r"__[A-Z]+__", self.page.split("<script>")[0]))
        self.assertIn("const Gestion =", self.page)
        self.assertIn("vroum-gestion-v1", self.page)

    def test_annonces_jointes_reduites_au_necessaire(self):
        self.assertTrue(self.jointes)
        for o in self.jointes:
            self.assertEqual(set(o), set(gestion.CHAMPS))
        self.assertNotIn("data:image/", self.page)

    def test_une_annonce_ne_peut_pas_fermer_le_script(self):
        page = gestion.rendre([dict(self.jointes[0], titre="</script><script>alert(1)</script>")], "x")
        self.assertEqual(page.count("</script>"), 1)

    def test_aucune_donnee_de_gestion_dans_la_page(self):
        donnees = json.loads(re.search(r"const OFFRES = (\[.*?\]);\n", self.page, re.S).group(1))
        for o in donnees:
            self.assertNotIn("depenses", o)
            self.assertNotIn("journal", o)

    def test_la_page_dit_ou_restent_les_donnees(self):
        self.assertIn("restent dans ce navigateur", self.page)

    def test_lisible_d_un_coup_d_oeil(self):
        """Issue #104 : lien d'évitement, chaque tuile chiffrée mène à une partie qui existe."""
        self.assertIn('<a class="saut" href="#essentiel">', self.page)
        self.assertIn('<main id="essentiel"', self.page)
        with open(os.path.join(RACINE, "site", "gestion_ui.js"), encoding="utf-8") as f:
            ui = f.read()
        cibles = set(re.findall(r'"([a-z0-9-]+)"', re.search(r"CIBLES_TUILES = \[(.*?)\]", ui).group(1)))
        self.assertEqual(cibles, {"titre-etapes", "r3", "titre-afaire"})
        self.assertIn('<a class="tuile', ui)
        for c in cibles:
            self.assertIn('id="%s"' % c, self.page)
        # La pastille des retards reste cachée quand il n'y en a pas (le CSS ne doit pas écraser hidden).
        self.assertIn("#badge-retard[hidden]{display:none}", self.page)

class Accueil(unittest.TestCase):
    def test_l_accueil_mene_au_tableau_de_bord(self):
        with open(os.path.join(RACINE, "site", "page.html"), encoding="utf-8") as f:
            page = f.read()
        for cible in ("gestion.html", "tableau.html"):
            self.assertIn('href="%s"' % cible, page)

    def test_la_liste_d_onglets_ne_contient_que_des_onglets(self):
        """Motif ARIA : un role=tablist ne contient que des role=tab ; les liens vers les autres pages restent à côté."""
        with open(os.path.join(RACINE, "site", "page.html"), encoding="utf-8") as f:
            page = f.read()
        liste = re.search(r'role="tablist"[^>]*>(.*?)</div>', page, re.S).group(1)
        self.assertNotIn("<a ", liste)
        self.assertEqual(len(re.findall(r"<button\b", liste)), len(re.findall(r'role="tab"', liste)))


class Publication(unittest.TestCase):
    def dossier(self, **pages):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        base = '<html><head>\n<meta name="robots" content="noindex,nofollow"></head><body>' + '"marge": 1 ' * 5 + "x" * 6000 + "</body></html>"
        for nom, contenu in dict({"index.html": base, "robots.txt": "User-agent: *\nDisallow: /\n"}, **pages).items():
            with open(os.path.join(d, nom), "w", encoding="utf-8") as f:
                f.write(contenu)
        return d

    def test_pages_du_tableau_de_bord_acceptees(self):
        noindex = '<head>\n<meta name="robots" content="noindex,nofollow">'
        d = self.dossier(**{"gestion.html": self.page_gestion().replace("<head>", noindex, 1), "tableau.html": noindex + "<body>ok</body>"})
        self.assertEqual(verifier.defauts(d), [])

    def page_gestion(self):
        return gestion.rendre(gestion.offres_jointes(gestion.build.charger_annonces(), charger_fiches(), charger_config(None)), "x")

    def test_refus_sans_noindex_ou_avec_donnees_de_gestion(self):
        d = self.dossier(**{"gestion.html": '<head></head><script>const X = {"depenses": []}</script>'})
        defauts = " | ".join(verifier.defauts(d))
        self.assertIn("gestion.html : balise noindex absente", defauts)
        self.assertIn("données de gestion", defauts)

    def test_refus_de_coordonnees_dans_une_page_du_tableau(self):
        d = self.dossier(**{"tableau.html": '<head>\n<meta name="robots" content="noindex"></head>appeler le 06 12 34 56 78'})
        self.assertTrue(any("tableau.html : coordonnées" in x for x in verifier.defauts(d)))


if __name__ == "__main__":
    unittest.main()
