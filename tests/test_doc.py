"""La doc dit-elle encore ce que fait le code ?

Règle `coffre/regles/doc-verifiee-par-test.md` : un chiffre, une commande ou un fichier cité
dans la doc est vérifié ici. Si un test échoue, corrige la doc, pas le test.
"""
import json
import os
import re
import subprocess
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = ["README.md", "CLAUDE.md", "PROJET.md", "COORDINATION.md"]
REGLES = sorted("coffre/regles/" + f for f in os.listdir(os.path.join(RACINE, "coffre", "regles")) if f.endswith(".md"))


def lire(nom):
    with open(os.path.join(RACINE, nom), encoding="utf-8") as f:
        return f.read()


class DocEtCode(unittest.TestCase):
    def test_readme_cite_toutes_les_commandes(self):
        aide = subprocess.run([sys.executable, os.path.join(RACINE, "vroum.py"), "--help"],
                              capture_output=True, text=True, check=True).stdout
        commandes = re.search(r"\{([a-z,_-]+)\}", aide).group(1).split(",")
        self.assertGreaterEqual(len(commandes), 8)
        ligne = next(l for l in lire("README.md").splitlines() if l.startswith("- `vroum.py`"))
        for c in commandes:
            self.assertTrue("`%s`" % c in ligne, "commande absente de la ligne `vroum.py` du README : " + c)

    def test_readme_donne_le_bon_nombre_de_fiches(self):
        with open(os.path.join(RACINE, "data", "modeles.json"), encoding="utf-8") as f:
            n = len(json.load(f)["modeles"])
        annonces = re.findall(r"(\d+) (?:modèles\)|fiches fiabilité)", lire("README.md"))
        self.assertTrue(annonces, "le README ne donne plus le nombre de fiches")
        for a in annonces:
            self.assertEqual(int(a), n, "le README annonce %s fiches, data/modeles.json en a %d" % (a, n))

    def test_readme_cite_chaque_module(self):
        readme = lire("README.md")
        for nom in sorted(os.listdir(os.path.join(RACINE, "vroum_lib"))):
            if nom.endswith(".py") and nom != "__init__.py":
                self.assertTrue("`%s`" % nom in readme, "module absent du README : vroum_lib/" + nom)

    def test_commande_de_tests_complete(self):
        for nom in DOCS:
            for ligne in lire(nom).splitlines():
                if "unittest" in ligne and "test_doc.py" not in ligne:
                    self.assertTrue("discover -s tests" in ligne,
                                    "%s cite une commande de tests partielle : %s" % (nom, ligne.strip()[:90]))

    def test_chemins_cites_existent(self):
        """Tout chemin du dépôt écrit entre accents graves dans la doc doit exister."""
        dossiers = ("vroum_lib/", "site/", "data/", "docs/", "tests/", "scripts/", "web/", "coffre/",
                    "amelioration/", "outputs/", "exemples/", "recherche/", ".github/", ".claude/")
        crees_plus_tard = ("amelioration/methodes/", "amelioration/retours/", "site/photos/",
                           "data/releves/", "outputs/")
        for nom in DOCS + REGLES + ["amelioration/journal.md"]:
            for chemin in re.findall(r"`([A-Za-z0-9_./-]+)`", lire(nom)):
                if not chemin.startswith(dossiers) or "<" in chemin or "*" in chemin:
                    continue
                if chemin in crees_plus_tard or "AAAA" in chemin:
                    continue
                self.assertTrue(os.path.exists(os.path.join(RACINE, chemin)),
                                "%s cite `%s`, qui n'existe pas" % (nom, chemin))

    def test_journal_garde_ses_six_rubriques(self):
        titres = [l for l in lire("amelioration/journal.md").splitlines() if l.startswith("## ")]
        self.assertEqual(titres, ["## Essais", "## Échecs", "## Calibrage", "## Règles", "## Prompts", "## Décisions"],
                         "amelioration/journal.md : une entrée va dans sa rubrique, pas sous un nouveau titre")

    def test_profil_cible_identique_partout(self):
        """CLAUDE.md et les agents renvoient à `profil_cible` : l'exemple de réglage doit donner les mêmes seuils."""
        from vroum_lib.config import DEFAUT
        with open(os.path.join(RACINE, "config.example.json"), encoding="utf-8") as f:
            exemple = json.load(f)["profil_cible"]
        self.assertEqual(exemple, DEFAUT["profil_cible"], "config.example.json et vroum_lib/config.py divergent sur profil_cible")
        self.assertTrue("`profil_cible`" in lire("CLAUDE.md"))

    def test_valeurs_citees_dans_le_readme(self):
        with open(os.path.join(RACINE, "config.example.json"), encoding="utf-8") as f:
            conf = json.load(f)
        readme = lire("README.md")
        for cle, texte in (("decote_negociation", "0,92"), ("prix_min_eur", "1 500 €"),
                           ("frais_homologation_eur", "250 €"), ("adaptation_conduite_droite_eur", "300 €")):
            ligne = next(l for l in readme.splitlines() if l.startswith("| %s |" % cle))
            attendu = str(conf[cle]).replace(".", ",") if isinstance(conf[cle], float) else "{:,} €".format(conf[cle]).replace(",", " ")
            self.assertEqual(attendu, texte, "config.example.json a changé pour " + cle)
            self.assertTrue(texte in ligne, "le README ne donne plus %s pour %s" % (texte, cle))

    def test_nombres_du_readme(self):
        import csv
        readme = lire("README.md")
        with open(os.path.join(RACINE, "data", "ventes", "ventes.csv"), encoding="utf-8") as f:
            ventes = sum(1 for _ in csv.DictReader(f))
        self.assertTrue("%d ventes conclues" % ventes in readme, "le README ne donne plus le bon nombre de ventes (%d)" % ventes)
        sys.path.insert(0, RACINE)
        from vroum_lib import preferences
        from vroum_lib.config import DEFAUT
        plafond = "{:,} €".format(preferences.charger()["budget_max_eur"]).replace(",", " ")
        self.assertTrue("à moins de " + plafond in readme, "le README ne donne plus le plafond du site (%s)" % plafond)
        self.assertTrue("127.0.0.1:%d" % DEFAUT["port"] in readme, "le README ne donne plus le bon port")

    def test_regles_du_journal_renvoient_a_un_fichier(self):
        for chemin in re.findall(r"coffre/regles/[a-z0-9-]+\.md", lire("amelioration/journal.md")):
            self.assertTrue(os.path.exists(os.path.join(RACINE, chemin)), "le journal cite %s, qui n'existe pas" % chemin)


if __name__ == "__main__":
    unittest.main()
