import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site"))
import acheteurs as A  # noqa: E402

TAUX = {"EUR": 1.0, "GBP": 1.2}
OFFRES = [
    {"id": "a", "titre": "1990 MX-5", "modele": "Mazda MX-5", "annee": 1990, "pays": "GB", "cout": 3000, "volant": "droite"},
    {"id": "b", "titre": "1996 MX-5", "modele": "Mazda MX-5", "annee": 1996, "pays": "GB", "cout": 2000, "volant": "droite"},
    {"id": "c", "titre": "1991 MX-5", "modele": "Mazda MX-5", "annee": 1991, "pays": "FR", "cout": 4000, "volant": "gauche"},
    {"id": "d", "titre": "1988 190E", "modele": "Mercedes 190", "annee": 1988, "pays": "FR", "cout": 5000, "volant": "gauche"},
]


class Acheteurs(unittest.TestCase):
    def test_budget_converti(self):
        self.assertEqual(A.budget_eur({"budget": [2500, 3000], "devise": "GBP"}, TAUX), (3000, 3600))
        self.assertEqual(A.budget_eur({"budget": [None, 3000], "devise": "GBP"}, TAUX), (None, 3600))
        self.assertIsNone(A.budget_eur({"budget": None}, TAUX))

    def test_correspondances_annees_et_ecart(self):
        d = {"modeles": ["Mazda MX-5"], "annees": [1989, 1994], "budget": [2500, 3000], "devise": "GBP"}
        r = A.correspondances(d, OFFRES, TAUX)
        self.assertEqual([x["id"] for x in r], ["a", "c"])  # 1996 écartée, la plus proche du budget d'abord
        self.assertEqual(r[0]["ecart"], 600)
        self.assertTrue(r[0]["dans_budget"])
        self.assertFalse(r[1]["dans_budget"])

    def test_version_speciale_sans_correspondance(self):
        d = {"modeles": ["Mercedes 190"], "special": "2.5-16", "budget": None}
        self.assertEqual(A.correspondances(d, OFFRES, TAUX), [])

    def test_sans_budget(self):
        r = A.correspondances({"modeles": ["Mercedes 190"], "budget": None}, OFFRES, TAUX)
        self.assertEqual(len(r), 1)
        self.assertIsNone(r[0]["ecart"])

    def test_fusion_ajoute_onglet(self):
        page = '<html><head></head><body><div class="brand">Vroum</div><h1>x</h1><main id="main"></main></body></html>'
        out = A.fusion(page, [{"id": "z", "titre": "WTB <MX5>", "source": "s", "url": "https://e.x/1", "pays": "GB",
                              "date": "2025-01-02", "modeles": ["Mazda MX-5"], "budget": None, "detail": "d", "verifie": "x"}], OFFRES)
        self.assertIn('data-t="acheteurs"', out)
        self.assertIn('id="acheteurs" hidden', out)
        self.assertIn("WTB &lt;MX5&gt;", out)  # texte des forums échappé

    def test_donnees_sans_coordonnees(self):
        import re
        for d in A.charger(os.path.join(os.path.dirname(A.__file__), "acheteurs.jsonl")):
            texte = " ".join(str(v) for v in d.values())
            self.assertIsNone(re.search(r"@|\+?\d[\d .]{8,}\d", texte), d["id"])
            self.assertTrue(d["url"].startswith("https://"))


if __name__ == "__main__":
    unittest.main()
