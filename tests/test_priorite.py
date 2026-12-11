"""Tableau de bord : classement de priorité, prix d'achat maximum, écarts entre relevés, page générée."""
import os
import re
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
sys.path.insert(0, os.path.join(RACINE, "site"))

import tableau  # noqa: E402
from vroum_lib import offres, priorite  # noqa: E402
from vroum_lib.config import charger_config, charger_fiches  # noqa: E402


def offre(**k):
    base = dict(id="a", titre="Voiture", url="https://exemple.test/a", cout=8000, net=2000, marge=4000, source="Capcar : repère",
                raisons=[("+", "Prix d'achat 30 % sous le marché")])
    base.update(k)
    return base


class Priorite(unittest.TestCase):
    def test_plein_pot(self):
        p = priorite.priorite(offre(), nouvelle=True)
        self.assertEqual(p["total"], 100)
        self.assertEqual([x[1] for x in p["parts"]], [50, 15, 25, 10])

    def test_marge_proportionnelle_et_bornee(self):
        self.assertEqual(priorite.priorite(offre(net=1000))["parts"][0][1], 25)   # 12,5 % du coût = moitié des points
        self.assertEqual(priorite.priorite(offre(net=-500))["parts"][0][1], 0)
        self.assertEqual(priorite.priorite(offre(net=9000))["parts"][0][1], 50)
        self.assertEqual(priorite.priorite(offre(cout=0))["parts"][0][1], 0)

    def test_revente_estimee_sans_points_de_confiance(self):
        self.assertEqual(priorite.priorite(offre(source="estimation prudente, sans source"))["parts"][1][1], 0)

    def test_risque_la_ligne_de_prix_ne_compte_pas(self):
        o = offre(raisons=[("-", "Prix d'achat 5 % au-dessus du marché"), ("-", "Volant à droite"), ("!", "Kilométrage non indiqué"), ("+", "Carnet")])
        self.assertEqual(priorite.risques(o), [("-", "Volant à droite"), ("!", "Kilométrage non indiqué")])
        self.assertEqual(priorite.priorite(o)["parts"][2][1], 25 - 4 - 6)

    def test_risque_jamais_negatif(self):
        o = offre(raisons=[("+", "prix")] + [("!", f"alerte {i}") for i in range(9)])
        self.assertEqual(priorite.priorite(o)["parts"][2][1], 0)

    def test_classer_ecarte_les_offres_sans_benefice(self):
        sure_mais_chere = offre(id="chere", marge=-500, net=-2500)
        rentable_risquee = offre(id="risquee", marge=300, net=-1700, source="estimation", raisons=[("+", "prix"), ("!", "a"), ("!", "b"), ("!", "c")])
        devant, reste = priorite.classer([sure_mais_chere, rentable_risquee])
        self.assertEqual([o["id"] for o in devant], ["risquee"])
        self.assertEqual([o["id"] for o in reste], ["chere"])

    def test_classer_celles_qui_couvrent_la_reserve_passent_devant(self):
        fraiche = offre(id="fraiche", marge=300, net=-100)      # 40 points sans bénéfice net, mais nouvelle
        solide = offre(id="solide", net=80, source="estimation", raisons=[("+", "prix")] + [("!", "x")] * 5)
        devant, _ = priorite.classer([fraiche, solide], {"nouvelles": ["fraiche"]})
        self.assertEqual([(o["id"], o["palier"]) for o in devant], [("solide", "appeler"), ("fraiche", "si-saine")])

    def test_classer_ignore_un_id_en_double(self):
        devant, reste = priorite.classer([offre(), offre()])
        self.assertEqual(len(devant) + len(reste), 1)

    def test_classer_cinq_au_plus_et_ordre(self):
        L = [offre(id=str(i), net=i * 100) for i in range(8)]
        devant, reste = priorite.classer(L)
        self.assertEqual([o["id"] for o in devant], ["7", "6", "5", "4", "3"])
        self.assertEqual(len(reste), 3)

    def test_classer_signale_une_annonce_pas_revue(self):
        devant, _ = priorite.classer([offre()], {"disparues": ["a"]})
        self.assertIn(("!", priorite.PAS_REVUE), devant[0]["raisons"])
        self.assertEqual(devant[0]["priorite"]["parts"][2][1], 25 - 6)

    def test_classer_ne_modifie_pas_ses_entrees(self):
        o = offre()
        priorite.classer([o], {"disparues": ["a"]})
        self.assertNotIn("priorite", o)
        self.assertEqual(len(o["raisons"]), 1)


class Changements(unittest.TestCase):
    def test_ecarts(self):
        avant = [dict(id="1", prix=5000, devise="GBP"), dict(id="2", prix=4000, devise="EUR"), dict(id="3", prix=3000, devise="EUR"),
                 dict(id="5", prix=100, devise="GBP")]
        apres = [dict(id="1", prix=4500, devise="GBP"), dict(id="2", prix=4200, devise="EUR"), dict(id="4", prix=1, devise="EUR"),
                 dict(id="5", prix=90, devise="EUR")]
        e = priorite.changements(avant, apres)
        self.assertEqual(e["nouvelles"], ["4"])
        self.assertEqual(e["disparues"], ["3"])
        self.assertEqual(e["baisses"], [{"id": "1", "avant": 5000, "apres": 4500}])
        self.assertEqual(e["hausses"], [{"id": "2", "avant": 4000, "apres": 4200}])   # « 5 » change de devise : pas comparé

    def test_devise_sans_casse(self):
        e = priorite.changements([dict(id="1", prix=5000, devise="gbp")], [dict(id="1", prix=4000, devise="GBP")])
        self.assertEqual(len(e["baisses"]), 1)

    def test_releves_vides(self):
        self.assertEqual(priorite.changements([], []), {"nouvelles": [], "disparues": [], "baisses": [], "hausses": []})


class PrixMax(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conf, cls.fiches = charger_config(None), charger_fiches()
        cls.a = dict(id="x", url="https://exemple.test/x", titre="1990 Mazda MX-5 NA Mk1", spec="1600cc · 80,000 miles · Manual · RHD",
                     prix=3000, devise="GBP", pays="GB")

    def test_le_prix_max_laisse_la_reserve_intacte(self):
        m = priorite.prix_max(self.a, self.fiches, self.conf)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(offres.evaluer(dict(self.a, prix=m), self.fiches, self.conf)["net"], 0)
        self.assertLess(offres.evaluer(dict(self.a, prix=m + 20), self.fiches, self.conf)["net"], 0)

    def test_objectif_plus_haut_prix_plus_bas(self):
        self.assertLess(priorite.prix_max(self.a, self.fiches, self.conf, 1500), priorite.prix_max(self.a, self.fiches, self.conf))

    def test_annonce_non_chiffrable_ou_sans_prix(self):
        self.assertIsNone(priorite.prix_max(dict(self.a, titre="Voiture inconnue"), self.fiches, self.conf))
        self.assertIsNotNone(priorite.prix_max(dict(self.a, prix=None), self.fiches, self.conf))

    def test_prix_nul_ecarte(self):
        for prix in (0, None, -5):
            with self.assertRaises(offres.AnnonceEcartee):
                offres.evaluer(dict(self.a, prix=prix), self.fiches, self.conf)

    def test_objectif_inatteignable(self):
        self.assertIsNone(priorite.prix_max(self.a, self.fiches, self.conf, 10 ** 6))


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conf, fiches = charger_config(None), charger_fiches()
        annonces = tableau.build.charger_annonces()
        cls.devant, cls.reste, cls.ecarts = tableau.preparer(annonces, fiches, cls.conf, tableau.releve_precedent(), tableau.releve_courant())
        with open(os.path.join(RACINE, "site", "tableau_page.html"), encoding="utf-8") as f:
            cls.page = tableau.rendre(cls.devant, cls.reste, cls.ecarts, cls.conf, "10 décembre 2026", f.read())

    def test_tout_est_remplace(self):
        self.assertIsNone(re.search(r"__[A-Z]+__", self.page))
        self.assertIn("Les mots de cette page", self.page)

    def test_chaque_mise_en_avant_a_ses_risques_et_son_benefice(self):
        self.assertTrue(self.devant)
        self.assertEqual(self.page.count('<article class="carte '), len(self.devant))
        self.assertEqual(self.page.count("<h4>Risques</h4>"), len(self.devant))
        for o in self.devant:
            self.assertGreaterEqual(o["marge"], 0)
            self.assertIn("prix_max", o)

    def test_rien_de_prive_ni_photo(self):
        self.assertNotIn("data:image/", self.page)
        corps = self.page.split("<body>")[1].lower()
        for mot in ("@", "tel:", "mailto:"):
            self.assertNotIn(mot, corps)
        for o in self.devant:   # la commune du vendeur reste sur l'annonce d'origine, pas ici
            if o.get("lieu"):
                self.assertNotIn(o["lieu"].lower(), corps)

    def test_texte_d_annonce_echappe(self):
        o = dict(self.devant[0], titre='<script>alert(1)</script>', url='https://exemple.test/"><b>')
        h = tableau.carte(1, o)
        self.assertNotIn("<script>", h)
        self.assertNotIn('exemple.test/"', h)

    def test_un_titre_ne_peut_pas_detourner_le_gabarit(self):
        o = dict(self.devant[0], titre="Voiture __TAUX__")
        with open(os.path.join(RACINE, "site", "tableau_page.html"), encoding="utf-8") as f:
            page = tableau.rendre([o], [], self.ecarts, self.conf, "x", f.read())
        self.assertIn("Voiture __TAUX__", page)

    def test_rabais_irrealiste_signale(self):
        o = dict(self.devant[0], prix=3000, devise="GBP", prix_max=2000)
        self.assertIn("peu réaliste", tableau.phrase_prix_max(o))
        self.assertNotIn("peu réaliste", tableau.phrase_prix_max(dict(o, prix_max=2800)))

    def test_papiers_selon_le_pays(self):
        self.assertIn("V5C", tableau.a_faire(dict(self.devant[0], pays="GB")))
        self.assertIn("non-gage", tableau.a_faire(dict(self.devant[0], pays="FR")))

    def test_lien_non_http_non_cliquable(self):
        self.assertNotIn("<a ", tableau.lien(dict(titre="x", url="javascript:alert(1)")))


if __name__ == "__main__":
    unittest.main()
