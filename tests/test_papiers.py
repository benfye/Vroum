"""Assistant papiers et loi (issue #59) : data/papiers.json contrôlé, page de gestion qui l'embarque."""
import copy
import os
import re
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
sys.path.insert(0, os.path.join(RACINE, "site"))

from vroum_lib import papiers  # noqa: E402


class Donnees(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = papiers.charger()

    def test_fichier_sans_defaut(self):
        self.assertEqual(papiers.controler(self.d), [])

    def test_etapes_de_la_page_de_gestion(self):
        with open(os.path.join(RACINE, "site", "gestion.js"), encoding="utf-8") as f:
            etapes_js = re.findall(r'\["([a-z-]+)", "', f.read().split("const CATEGORIES")[0])
        self.assertTrue(set(papiers.ETAPES) <= set(etapes_js), etapes_js)

    def test_chaque_source_sert_et_chaque_origine_est_couverte(self):
        utilisees = {e[k] for e in self.d["demarches"] + self.d["regles"] for k in ("source", "voir") if e.get(k)}
        self.assertEqual(utilisees, set(self.d["sources"]))
        for o in papiers.ORIGINES:
            etapes = {e["etape"] for e in self.d["demarches"] if o in e["origines"]}
            self.assertTrue({"achetee", "papiers", "vendue"} <= etapes, o)

    def test_demarches_attendues(self):   # la liste de fye et du coordinateur (11/12/2026)
        ids = {e["id"] for e in self.d["demarches"] + self.d["regles"]}
        for i in ("quitus", "douane-gb", "conformite", "ct-import", "carte-grise", "w-garage", "cession-vente",
                  "garantie-particulier", "garantie-pro", "tva-marge", "habituel", "registre-achat", "ffve"):
            self.assertIn(i, ids)

    def test_ce_qui_demande_un_pro_est_signale(self):
        for i in ("tva-marge", "tva-gb", "habituel", "origine-gb"):
            e = next(x for x in self.d["demarches"] + self.d["regles"] if x["id"] == i)
            self.assertTrue(e.get("pro"), i)

    def test_controle_trouve_les_defauts(self):
        d = copy.deepcopy(self.d)
        d["sources"]["blog"] = {"titre": "Un blog", "url": "https://exemple.com/a", "date": "2026-01-01"}
        d["demarches"][0]["etape"] = "inconnue"
        d["demarches"][1]["source"] = None
        d["demarches"][2]["origines"] = ["US"]
        d["demarches"].append(dict(d["demarches"][3]))
        d["regles"][0]["texte"] = "Une bonne affaire."
        d["demarches"][4]["source"] = "ffve"
        defauts = " | ".join(papiers.controler(d))
        for attendu in ("hors des sites officiels", "étape inconnue", "vérifiée sans source", "origines", "en double", "promet", "non officielle"):
            self.assertIn(attendu, defauts)

    def test_origine(self):
        ue = self.d["pays_ue"]
        self.assertEqual([papiers.origine(p, ue) for p in ("FR", "gb", "UK", "ES", "DE", "BE", "autre", None)],
                         ["FR", "GB", "GB", "UE", "UE", "UE", None, None])


class Page(unittest.TestCase):
    def test_gestion_embarque_les_papiers(self):
        import gestion
        page = gestion.rendre([], "11 décembre 2026", {}, gestion.donnees_papiers({"statut_acheteur": "societe"}))
        self.assertIn('id="r5"', page)
        self.assertIn('"statut_defaut": "societe"', page)
        self.assertIn("douane-gb", page)
        self.assertIsNone(re.search(r"__[A-Z]+__", page.split("<script>")[0]))


if __name__ == "__main__":
    unittest.main()
