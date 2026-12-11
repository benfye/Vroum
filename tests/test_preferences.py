"""Préférences de recherche (vroum_lib/preferences.py, issue #111)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
from vroum_lib import ebay, preferences  # noqa: E402
from vroum_lib.config import DEFAUT, charger_fiches  # noqa: E402


class Validation(unittest.TestCase):
    def test_fichier_du_depot_valide_et_complet(self):
        p = preferences.charger()
        self.assertEqual(set(p), set(preferences.DEFAUT))
        ids = {f["id"] for f in charger_fiches()}
        self.assertFalse(set(p["modeles"]) - ids, "modèle inconnu dans data/preferences.json")

    def test_fichier_absent_donne_les_valeurs_par_defaut(self):
        self.assertEqual(preferences.charger("/n/existe/pas.json"), preferences.DEFAUT)

    def test_valeurs_lues_depuis_un_formulaire(self):
        p = preferences.valider({"budget_max_eur": "7500", "km_max": "", "pays": ["fr", "de", "FR"], "marge_min_eur": 1500.4})
        self.assertEqual((p["budget_max_eur"], p["km_max"], p["pays"], p["marge_min_eur"]), (7500, None, ["FR", "DE"], 1500))

    def test_refus_explicites(self):
        for brut in ({"budget_max_eur": "beaucoup"}, {"annee_min": 2000, "annee_max": 1990}, {"pays": ["US"]},
                     {"pays": []}, {"budget_max_eur": None}, {"budget": 5000}, {"km_max": -1}):
            with self.subTest(brut=brut), self.assertRaises(ValueError):
                preferences.valider(brut)

    def test_ecrit_puis_relu(self):
        with tempfile.TemporaryDirectory() as d:
            chemin = os.path.join(d, "p.json")
            with open(chemin, "w", encoding="utf-8") as f:
                json.dump({"budget_max_eur": 6000, "modeles": ["honda-prelude"]}, f)
            self.assertEqual(preferences.charger(chemin)["modeles"], ["honda-prelude"])


class Ecarts(unittest.TestCase):
    P = preferences.valider({"budget_max_eur": 8000, "annee_min": 1985, "annee_max": 2000, "pays": ["FR", "GB"],
                             "modeles": ["bmw-e30"], "km_max": 200000, "marge_min_eur": 1000})
    BONNE = {"prix_eur": 7000, "annee": 1990, "pays": "GB", "modele_id": "bmw-e30", "km": 150000, "marge": 2000}

    def test_annonce_dans_les_clous(self):
        self.assertEqual(preferences.ecarts(self.BONNE, self.P), [])

    def test_chaque_critere_ecarte_seul(self):
        for champ, valeur in (("prix_eur", 8001), ("annee", 1984), ("annee", 2001), ("pays", "ES"),
                              ("modele_id", "golf-2"), ("km", 200001), ("marge", 999)):
            with self.subTest(champ=champ, valeur=valeur):
                self.assertEqual(len(preferences.ecarts(dict(self.BONNE, **{champ: valeur}), self.P)), 1)

    def test_pays_hors_collecte_garde(self):
        self.assertEqual(preferences.ecarts(dict(self.BONNE, pays="PT"), self.P), [])

    def test_bornes_incluses(self):
        a = dict(self.BONNE, prix_eur=8000, annee=1985, km=200000, marge=1000)
        self.assertEqual(preferences.ecarts(a, self.P), [])

    def test_information_absente_n_ecarte_pas(self):
        a = dict(self.BONNE, annee=None, km=None)
        del a["marge"]
        self.assertEqual(preferences.ecarts(a, self.P), [])

    def test_sans_limite(self):
        p = preferences.valider({})
        self.assertEqual(preferences.ecarts(dict(self.BONNE, km=890000, marge=-5000, modele_id="golf-2"), p), [])


class MemeRegleDansLeNavigateur(unittest.TestCase):
    """site/preferences.js doit écarter exactement les mêmes annonces que vroum_lib/preferences.py."""

    @unittest.skipUnless(shutil.which("node"), "node absent : filtre du navigateur non testé ici")
    def test_js_identique_a_python(self):
        P = Ecarts.P
        cas = [Ecarts.BONNE] + [dict(Ecarts.BONNE, **{c: v}) for c, v in (
            ("prix_eur", 8001), ("prix_eur", 8000), ("annee", 1984), ("annee", None), ("pays", "ES"), ("pays", "PT"),
            ("modele_id", "golf-2"), ("km", 200001), ("km", None), ("marge", 999), ("marge", None))]
        reglages = [P, preferences.valider({}), preferences.valider({"pays": ["DE"], "km_max": 100000})]
        attendu = [[len(preferences.ecarts(a, p)) for a in cas] for p in reglages]
        script = ("const P=require(process.argv[1]);const d=JSON.parse(require('fs').readFileSync(0,'utf8'));"
                  "console.log(JSON.stringify(d.r.map(p=>d.c.map(a=>P.ecarts(a,p,d.poss).length))))")
        r = subprocess.run(["node", "-e", script, os.path.join(RACINE, "site", "preferences.js")], capture_output=True, text=True,
                           input=json.dumps({"r": reglages, "c": cas, "poss": preferences.PAYS_POSSIBLES}), timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), attendu)

    def test_fichier_enregistre_relu_par_python(self):
        if not shutil.which("node"):
            self.skipTest("node absent")
        p = preferences.valider({"budget_max_eur": 6500, "pays": ["FR", "IT"], "km_max": 180000})
        r = subprocess.run(["node", "-e", "const P=require(process.argv[1]);process.stdout.write(P.fichier(JSON.parse(process.argv[2])))",
                            os.path.join(RACINE, "site", "preferences.js"), json.dumps(p)], capture_output=True, text=True, timeout=30)
        self.assertEqual(preferences.valider(json.loads(r.stdout)), p)


class Page(unittest.TestCase):
    def test_tableau_porte_le_panneau_et_les_filtres(self):
        sys.path.insert(0, os.path.join(RACINE, "site"))
        import tableau
        from vroum_lib.config import charger_config
        conf = charger_config()
        fiches = charger_fiches(conf)
        devant, reste, ec = tableau.preparer(tableau.build.charger_annonces(), fiches, conf, tableau.releve_precedent(), tableau.releve_courant())
        with open(os.path.join(RACINE, "site", "tableau_page.html"), encoding="utf-8") as f:
            page = tableau.rendre(devant, reste, ec, conf, "x", f.read(), fiches)
        self.assertIn('id="prefs"', page)
        self.assertEqual(page.count("<article"), page.count("<article class=\"carte") , "chaque carte porte ses données de filtre")
        self.assertEqual(page.count("data-prefs="), page.count("<article") + page.count('<li data-prefs'))
        self.assertIn("Prefs.installer(document", page)
        self.assertNotIn("__PREFS", page)


class Collecte(unittest.TestCase):
    def test_pays_vers_marches_et_fourchette_de_prix(self):
        conf = json.loads(json.dumps(DEFAUT))
        conf["preferences"] = preferences.valider({"budget_max_eur": 5850, "pays": ["GB", "DE"]})
        self.assertEqual(preferences.marches_ebay(conf["preferences"]), ["EBAY_GB", "EBAY_DE"])
        # 5 850 € / 1,17 = 5 000 £ ; 1 500 € / 1,17 = 1 282 £
        self.assertEqual(ebay.filtre_prix("EBAY_GB", conf), "price:[1282..5000],priceCurrency:GBP")
        self.assertEqual(ebay.filtre_prix("EBAY_DE", conf), "price:[1500..5850],priceCurrency:EUR")

    def test_collecte_ecarte_hors_preferences(self):
        conf = json.loads(json.dumps(DEFAUT))
        conf["ebay"].update(client_id="x", client_secret="y", details_max_par_lancement=0)
        conf["preferences"] = preferences.valider({"pays": ["FR"], "annee_max": 1995, "modeles": ["honda-prelude"]})
        appels = []

        def faux(url, headers, data=None):
            if "oauth2/token" in url:
                return {"access_token": "t"}
            appels.append((headers["X-EBAY-C-MARKETPLACE-ID"], url))
            return {"itemSummaries": [
                {"itemId": "v1|1|0", "title": "Honda Prelude 2.2 VTi 1994", "itemWebUrl": "https://www.ebay.fr/itm/1",
                 "price": {"value": "7000", "currency": "EUR"}},
                {"itemId": "v1|2|0", "title": "Honda Prelude 2.2 VTi 1998", "itemWebUrl": "https://www.ebay.fr/itm/2",
                 "price": {"value": "7000", "currency": "EUR"}}]}

        from vroum_lib import db
        with tempfile.TemporaryDirectory() as d:
            con = db.connecter(os.path.join(d, "t.db"))
            vrai, ebay._requete = ebay._requete, faux
            try:
                stats = ebay.collecter(con, charger_fiches(), conf, log=lambda *_: None)
            finally:
                ebay._requete = vrai
            urls = [r[0] for r in con.execute("SELECT url FROM annonces")]
            con.close()
        self.assertEqual({m for m, _ in appels}, {"EBAY_FR"})
        self.assertEqual(len(appels), 1, "un seul modèle retenu, un seul pays : une seule recherche")
        self.assertEqual((stats["gardees"], stats["hors_preferences"]), (1, 1))
        self.assertEqual(urls, ["https://www.ebay.fr/itm/1"])


if __name__ == "__main__":
    unittest.main()
