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
        page = '<html><body><main></main><!--ACHETEURS--></body></html>'
        d = {"id": "z", "titre": "WTB <MX5>", "source": "s", "url": "https://e.x/1", "pays": "GB",
             "date": "2026-01-02", "modeles": ["Mazda MX-5"], "budget": None, "detail": "d", "verifie": "x"}
        out = A.fusion(page, [d], OFFRES)
        self.assertIn('id="acheteurs"', out)
        self.assertIn("WTB &lt;MX5&gt;", out)  # texte des forums échappé
        self.assertIn('data-offre="a"', out)  # lien vers la voiture de la base
        self.assertIn('href="https://e.x/1"', out)  # lien vers le post
        self.assertNotIn("<!--ACHETEURS-->", out)
        with self.assertRaises(ValueError):
            A.fusion("<html></html>", [d], OFFRES)

    def test_meme_pays_sans_import(self):
        o = [{"id": "u", "titre": "t", "modele": "Mazda MX-5", "annee": 1990, "pays": "GB", "prix_eur": 2500, "cout": 5000}]
        r = A.correspondances({"modeles": ["Mazda MX-5"], "pays": "GB", "budget": [None, 3000], "devise": "EUR"}, o, TAUX)
        self.assertEqual(r[0]["ecart"], 500)
        self.assertTrue(r[0]["sur_place"])
        r = A.correspondances({"modeles": ["Mazda MX-5"], "pays": "FR", "budget": [None, 3000], "devise": "EUR"}, o, TAUX)
        self.assertEqual(r[0]["ecart"], -2000)

    def test_seulement_2026(self):
        dems = [{"date": "2025-12-31"}, {"date": "2026-01-01"}, {"date": None}]
        self.assertEqual(A.recentes(dems), [{"date": "2026-01-01"}])

    def test_page_prevoit_emplacement(self):
        with open(os.path.join(os.path.dirname(A.__file__), "page.html"), encoding="utf-8") as f:
            self.assertIn(A.REPERE, f.read())

    def test_ligne_lien_et_pays_en_clair(self):
        offres = [dict(OFFRES[0], url="https://e.x/a"), dict(OFFRES[2], url="javascript:alert(1)")]
        d = {"modeles": ["Mazda MX-5"], "budget": [None, 3500], "devise": "EUR"}
        l = [A._ligne(r) for r in A.correspondances(d, offres, TAUX)]
        self.assertIn('<a href="https://e.x/a"', l[0])  # titre cliquable vers l'annonce
        self.assertIn("Royaume-Uni · volant à droite", l[0])
        self.assertIn('class="ac-e pos">+500', l[0])
        self.assertNotIn("<a ", l[1])  # lien qui n'est pas en https : pas de lien

    def test_ligne_sans_budget_sans_chiffre(self):
        r = A.correspondances({"modeles": ["Mercedes 190"], "budget": None}, OFFRES, TAUX)[0]
        self.assertNotIn("ac-e", A._ligne(r))  # pas d'écart inventé, et la ligne garde sa mise en forme

    def test_pluriel_et_reste_depliable(self):
        self.assertEqual(A.pluriel(1, "voiture"), "1 voiture")
        self.assertEqual(A.pluriel(6, "voiture"), "6 voitures")
        offres = [dict(OFFRES[0], id=str(i)) for i in range(6)]
        d = {"id": "z", "titre": "t", "source": "s", "url": "https://e.x/1", "pays": "GB", "date": "2026-01-02",
             "modeles": ["Mazda MX-5"], "budget": None, "detail": "d", "verifie": "x"}
        carte = A._carte(d, offres)
        self.assertIn("<summary>Voir 2 autres voitures</summary>", carte)
        self.assertEqual(carte.count("<li>"), 6)  # aucune voiture cachée pour de bon

    def test_resume(self):
        dems = [{"modeles": ["Mazda MX-5"], "budget": [None, 3500], "devise": "EUR", "verifie": "x"},
                {"modeles": ["Mercedes 190"], "budget": None, "verifie": None}]
        self.assertEqual(A.resume(dems, OFFRES),
                         "2 demandes, dont 1 avec au moins une voiture de ta base dans le budget. 1 sur 2 vérifiées à la main.")

    def test_donnees_sans_coordonnees(self):
        import re
        for d in A.charger(os.path.join(os.path.dirname(A.__file__), "acheteurs.jsonl")):
            texte = " ".join(str(v) for v in d.values())
            self.assertIsNone(re.search(r"@|\+?\d[\d .]{8,}\d", texte), d["id"])
            self.assertTrue(d["url"].startswith("https://"))


if __name__ == "__main__":
    unittest.main()
