"""Copie protégée sur Cloudflare (issue #173) : schéma D1, fonction /api/suivi, garde-fous du workflow."""
import os
import re
import shutil
import sqlite3
import subprocess
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lire(*chemin):
    with open(os.path.join(RACINE, *chemin), encoding="utf-8") as f:
        return f.read()


class TestCloudflare(unittest.TestCase):
    def test_schema_d1_valide_en_sqlite(self):
        db = sqlite3.connect(":memory:")
        db.executescript(lire("cloudflare", "schema.sql"))
        db.executescript(lire("cloudflare", "schema.sql"))  # relançable sans erreur
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertTrue({"documents", "historique"} <= tables)
        # Les tables utilisées par la fonction existent dans le schéma.
        for t in set(re.findall(r"(?:FROM|INTO)\s+(\w+)", lire("cloudflare", "functions", "api", "suivi.js"))):
            self.assertIn(t, tables)

    @unittest.skipUnless(shutil.which("node"), "node absent : fonction /api/suivi non testée ici")
    def test_fonction_suivi(self):
        r = subprocess.run(["node", os.path.join(RACINE, "tests", "suivi_test.mjs")], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_envoi_refuse_sans_access(self):
        wf = lire(".github", "workflows", "pages.yml")
        bloc = wf[wf.index("  cloudflare:"):]
        controle = bloc[bloc.index("id: reglages"):bloc.index("- uses: actions/checkout")]
        # « pret=1 » n'est écrit que dans le cas redirigé vers Access ; tout autre cas échoue.
        self.assertRegex(controle, r"cloudflareaccess\.com\*\)\s*echo \"pret=1\"")
        self.assertIn("exit 1", controle[controle.index("cloudflareaccess.com*)"):])
        envoi = bloc[bloc.index("name: Envoyer sur Cloudflare Pages"):]
        self.assertIn("if: steps.reglages.outputs.pret == '1'", envoi)

    def test_mise_en_route_sans_secret_dans_le_depot(self):
        wf = lire(".github", "workflows", "cloudflare-init.yml")
        self.assertIn("secrets.CLOUDFLARE_API_TOKEN", wf)
        self.assertIsNone(re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}", wf), "aucune adresse mail en dur")


if __name__ == "__main__":
    unittest.main()
