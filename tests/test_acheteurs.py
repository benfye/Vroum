import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site"))
import acheteurs as A  # noqa: E402

import datetime  # noqa: E402

AUJ = datetime.date(2026, 12, 10)
TAUX = {"EUR": 1.0, "GBP": 1.2}
BASE = {"id": "z", "titre": "t", "source": "s", "url": "https://e.x/1", "pays": "FR", "date": "2026-06-01",
        "modeles": ["Mazda MX-5"], "budget": [None, 5000], "devise": "EUR", "detail": "d", "verifie": "x"}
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
        d = {"id": "z", "titre": "WTB <MX5>", "source": "s", "url": "https://e.x/1", "pays": "FR",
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
        for i in range(6):  # aucune voiture cachée pour de bon : la première en vedette, les autres en liste
            self.assertIn(f'data-offre="{i}"', carte)

    def test_resume(self):
        dems = [{"modeles": ["Mazda MX-5"], "budget": [None, 3500], "devise": "EUR", "verifie": "x"},
                {"modeles": ["Mercedes 190"], "budget": None, "verifie": None}]
        self.assertEqual(A.resume(dems, OFFRES),
                         "2 demandes, dont 1 avec au moins une voiture de ta base dans le budget. 1 sur 2 vérifiées à la main.")

    def test_saisie_fautive_ne_fait_pas_tomber_la_page(self):
        cas = [dict(BASE, pays=None), {k: v for k, v in BASE.items() if k != "pays"}, dict(BASE, pays="US"),
               dict(BASE, date="24/04/2026"), dict(BASE, date="2099-01-01"), dict(BASE, date=None), dict(BASE, budget=12000),
               dict(BASE, budget="cher"), dict(BASE, budget=[10000, None]), dict(BASE, budget=[None, None]),
               dict(BASE, devise="USD"), dict(BASE, devise=None), dict(BASE, annees=[1994, 1989]),
               dict(BASE, annees="1990"), dict(BASE, titre="<script>x</script>"),
               dict(BASE, modeles=None), dict(BASE, url="javascript:alert(1)"), dict(BASE, titre=""), "pas un objet", {}]
        bonnes, rejets = A.preparer(cas, TAUX, AUJ)
        self.assertEqual(len(bonnes), 15)
        self.assertEqual(sum(r.startswith("manque") for _, r in rejets), 5)  # sans modèle, lien non https, sans titre, pas un objet, vide
        self.assertEqual(len(A.recentes(bonnes)), 12)  # date illisible, future ou absente : non retenue...
        self.assertEqual(sum("date absente" in r for _, r in rejets[:]), 3)  # ...mais dite
        page = "".join(A._carte(d, OFFRES) for d in A.ordre(A.recentes(bonnes), OFFRES))  # 20 cas, aucun plantage
        self.assertNotIn("javascript:", page)
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;", page)

    def test_devise_inconnue_pas_convertie(self):
        self.assertIsNone(A.budget_eur({"budget": [10000, 14000], "devise": "USD"}, TAUX))
        d = A.preparer([dict(BASE, devise="USD")], TAUX, AUJ)[0][0]
        carte = A._carte(d, OFFRES)
        self.assertIn("Budget en USD : devise non convertie", carte)
        self.assertNotIn("ac-e", carte)  # aucun écart chiffré sur un budget qu'on ne sait pas convertir

    def test_volant_a_droite_baisse_le_budget_en_france(self):
        from vroum_lib.config import DEFAUT
        dec = DEFAUT["decote_conduite_droite"]  # même constante que la revente
        d = dict(BASE, budget=[None, 4000])
        r = {x["id"]: x for x in A.correspondances(d, OFFRES, TAUX)}
        self.assertEqual(r["a"]["ecart"], round(4000 * (1 - dec)) - 3000)  # volant à droite, rendue en France
        self.assertEqual(r["c"]["ecart"], 0)                                # volant à gauche : budget entier
        self.assertEqual(A.decote_volant({"pays": "GB"}, OFFRES[0]), 0)     # acheteur anglais : pas de décote
        self.assertIn("budget compté 3\u202f000 €", A._ligne(r["a"]))
        carte = A._carte(dict(BASE, budget=[None, 4000]), OFFRES)
        self.assertIn("à proposer 3\u202f000 € au plus (4\u202f000 € volant à gauche)", carte)  # plafond écrit, pas à calculer

    def test_rendu_hors_de_france_pas_invente(self):
        d = dict(BASE, pays="ES", budget=[None, 9000])
        r = A.correspondances(d, [dict(OFFRES[0], travaux=2000)], TAUX)[0]  # voiture au Royaume-Uni, acheteur en Espagne
        self.assertIsNone(r["ecart"])
        l = A._ligne(r)
        self.assertIn("rendu chez lui non calculé", l)
        self.assertIn("+ travaux estimés 2\u202f000 €", l)
        self.assertNotIn("ac-e", l)

    def test_vert_seulement_si_le_budget_tient_travaux_compris(self):
        offres = [dict(OFFRES[2], travaux=1500), dict(OFFRES[2], id="e", cout=3000, travaux=500)]
        d = dict(BASE, budget=[None, 4500])
        r = {x["id"]: x for x in A.correspondances(d, offres, TAUX)}
        self.assertEqual(r["c"]["ecart"], 500)            # l'écart reste avant travaux (règle du projet)
        self.assertIn('class="ac-e juste"', A._ligne(r["c"]))  # 500 € de reste, 1 500 € de travaux : pas de vert
        self.assertIn('class="ac-e pos"', A._ligne(r["e"]))
        self.assertIn("2 voitures dans son budget avant travaux, 1 travaux compris", A._carte(d, offres))

    def test_saisies_fautives_du_second_regard(self):
        cas = [dict(BASE, special=123), dict(BASE, special=["a"]), dict(BASE, budget=float("inf")),
               dict(BASE, budget=[9000, 7000]), dict(BASE, pays="fr"), dict(BASE, pays="DE"), dict(BASE, date="2026-05-01T10:00:00"),
               dict(BASE, annees=["1989", "1997"]), dict(BASE, devise="gbp"), dict(BASE, budget=9), dict(BASE, budget=9000000)]
        bonnes, rejets = A.preparer(cas, TAUX, AUJ)
        self.assertEqual(len(bonnes), 11)
        page = [A._carte(d, OFFRES) for d in bonnes]  # aucun plantage
        self.assertIsNone(bonnes[2]["budget"])
        self.assertEqual(bonnes[3]["budget"], [7000, 9000])       # bornes remises dans l'ordre
        self.assertEqual(bonnes[4]["pays"], "FR")
        self.assertIn("rendu chez lui non calculé", page[5])        # acheteur en Allemagne : rien de comparé, et c'est dit
        self.assertNotIn("Aucune dans son budget", page[5])
        self.assertEqual(bonnes[6]["date"], "2026-05-01")          # date avec heure : gardée
        self.assertEqual(bonnes[7]["annees"], [1989, 1997])
        self.assertEqual(A.budget_eur(bonnes[8], TAUX), (None, 6000))
        self.assertIn("Budget invraisemblable", page[9])
        self.assertIn("Budget invraisemblable", page[10])
        self.assertNotIn("ac-e", page[10])

    def test_seulement_france_et_belgique(self):
        dems = [dict(BASE, pays=p) for p in ("FR", "BE", "GB", "ES")]
        self.assertEqual([d["pays"] for d in A.cibles(dems)], ["FR", "BE"])
        page = A.section([dict(BASE, id="gb", pays="GB")], OFFRES)
        self.assertNotIn('class="demande"', page)
        self.assertIn("Aucune demande publique", page)

    def test_belge_ecart_de_marche_france_belgique(self):
        o = [dict(OFFRES[2], revente=5000)]  # rendue 4 000 €, vaut 5 000 € en France
        d = dict(BASE, pays="BE", budget=[None, 6000])
        r = A.correspondances(d, o, TAUX)[0]
        self.assertEqual(r["ecart"], 2000)             # chiffré pour un acheteur belge
        self.assertEqual(A.marche_be(r), (2000, 1000, 1000))
        carte = A._carte(d, o)
        self.assertIn("Vendue à lui (Belgique) +2\u202f000 €", carte)
        self.assertIn("mieux en Belgique, à lui (+1\u202f000 €)", carte)
        self.assertNotIn('class="marche"', A._carte(dict(d, pays="FR"), o))  # seulement pour un Belge

    def test_non_datee_montree_avec_mention(self):
        d = dict(BASE, pays="BE", date=None, date_inconnue=True)
        bonnes, rejets = A.preparer([d, dict(BASE, date=None)], TAUX, AUJ)
        self.assertEqual(len(A.recentes(bonnes)), 1)          # sans le drapeau, une demande sans date reste cachée
        self.assertEqual(len(rejets), 1)
        self.assertIn("Date inconnue", A._carte(bonnes[0], OFFRES))

    def test_donnees_sans_coordonnees(self):
        import re
        for d in A.charger(os.path.join(os.path.dirname(A.__file__), "acheteurs.jsonl")):
            texte = " ".join(str(v) for v in d.values())
            self.assertIsNone(re.search(r"@|\+?\d[\d .]{8,}\d", texte), d["id"])
            self.assertTrue(d["url"].startswith("https://"))


if __name__ == "__main__":
    unittest.main()
