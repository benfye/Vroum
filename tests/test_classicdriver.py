"""Source Classic Driver (vroum_lib/classicdriver.py, issue #124) : réponses de l'API simulées, aucun appel réseau."""
import json
import os
import sys
import tempfile
import unittest
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vroum_lib import classicdriver, db, preferences, quotidien  # noqa: E402
from vroum_lib.config import DEFAUT, charger_fiches  # noqa: E402

FICHES = charger_fiches()


def item(nid, titre, montant=6500, devise="EUR", pays="DE", annee=1990, km=150000, unite="kilometer", prix=None, **kw):
    d = {"nid": nid, "alias": f"car/x/y/{annee}/{nid}", "seller_type": "Dealer", "country": pays, "title": titre,
         "price": prix if prix is not None else [{"type": "fixed", "string": "Listing price", "amount": montant, "currency": devise}],
         "sold": False, "mileage": {"quantity": km, "unit": unite}, "manufactured_year": annee,
         "img": "https://www.classicdriver.com/sites/default/files/x.jpg"}
    d.update(kw)
    return d


class Conversion(unittest.TestCase):
    def test_prix_fixe_et_adresse(self):
        b = classicdriver.vers_brut(item(1109963, "1990 BMW 325i (E30)"))
        self.assertEqual((b["url"], b["prix"], b["devise"], b["km"], b["pays"], b["vendeur_type"]),
                         ("https://www.classicdriver.com/en/car/x/y/1990/1109963", 6500, "EUR", 150000, "DE", "pro"))
        self.assertNotIn("image_url", b, "les photos du site ne sont pas reprises")

    def test_miles_convertis(self):
        b = classicdriver.vers_brut(item(2, "1994 Honda Prelude", km=50000, unite="mile"))
        self.assertEqual((b["km"], b["km_unite"]), (80467, "miles"))

    def test_estimation_prix_sur_demande_et_vendue_ecartees(self):
        self.assertIsNone(classicdriver.vers_brut(item(3, "x", prix=[{"type": "range", "low": 5000, "high": 7000, "currency": "EUR"}])))
        self.assertIsNone(classicdriver.vers_brut(item(4, "x", prix=[{"type": "string", "string": "P.O.R."}])))
        self.assertIsNone(classicdriver.vers_brut(item(5, "x", sold=True)))

    def test_parametres_suivent_les_preferences(self):
        conf = json.loads(json.dumps(DEFAUT))
        prefs = preferences.valider({"budget_max_eur": 7000, "annee_min": 1980, "annee_max": 1999, "km_max": 200000})
        p = classicdriver.parametres("BE", prefs, conf, 50)
        self.assertEqual((p["location"], p["price_max"], p["price_min"], p["year_min"], p["year_max"], p["mileage_max"], p["offset"], p["nit"]),
                         ("BE", 7000, conf["prix_min_eur"], 1980, 1999, 200000, 50, 50))


class PaysDepuisAdresse(unittest.TestCase):
    def test_nouveaux_pays(self):
        from vroum_lib import extract
        for url, pays in (("https://www.kleinanzeigen.de/s-anzeige/x/1", "DE"), ("https://www.2ememain.be/v/x", "BE"),
                          ("https://www.marktplaats.nl/v/x", "NL"), ("https://www.subito.it/auto/x.htm", "IT"),
                          ("https://www.classicdriver.com/en/car/x/1", None)):
            self.assertEqual(extract.pays_depuis_url(url), pays, url)


class Collecte(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.con = db.connecter(os.path.join(self.tmp.name, "t.db"))
        self.conf = json.loads(json.dumps(DEFAUT))
        self.conf["classicdriver"].update(pause_s=0, actif=True)  # source coupée par défaut depuis le 11/12/2026
        self.conf["preferences"] = preferences.valider({"pays": ["DE", "FR"], "annee_max": 2000})
        self.appels = []

    def tearDown(self):
        self.con.close()
        self.tmp.cleanup()

    def _faux(self, pages):
        def faux(url):
            q = dict(urllib.parse.parse_qsl(url.split("?", 1)[1]))
            self.appels.append(q)
            return pages.get((q["location"], int(q["offset"])), {"count": 0, "items": []})
        return faux

    def _collecter(self, pages):
        vrai, classicdriver._requete = classicdriver._requete, self._faux(pages)
        try:
            return classicdriver.collecter(self.con, FICHES, self.conf, log=lambda *_: None)
        finally:
            classicdriver._requete = vrai

    def test_tri_des_resultats(self):
        de = [item(1, "1990 BMW 325i Cabriolet (E30)"),
              item(2, "1991 BMW 318i (E30)", devise="CHF"),             # devise sans taux : écartée
              item(3, "1965 Ford Mustang Fastback", annee=1965),        # hors de nos modèles ou années
              item(4, "1992 Honda Prelude", prix=[{"type": "string", "string": "P.O.R."}]),
              item(5, "1999 Mercedes-Benz SL 500 (R129)", annee=2003)]  # après annee_max
        stats = self._collecter({("DE", 0): {"count": 5, "items": de}})
        self.assertEqual([q["location"] for q in self.appels], ["DE", "FR"])
        self.assertEqual((stats["vues"], stats["gardees"], stats["devise_inconnue"], stats["sans_prix"]), (5, 1, 1, 1))
        self.assertEqual(stats["hors_modeles"] + stats["hors_preferences"], 2)
        urls = [r[0] for r in self.con.execute("SELECT url FROM annonces WHERE source='classicdriver'")]
        self.assertEqual(urls, ["https://www.classicdriver.com/en/car/x/y/1990/1"])

    def test_pagination_bornee(self):
        plein = {"count": 500, "items": [item(i, "1990 BMW 325i (E30)") for i in range(50)]}
        self.conf["preferences"] = preferences.valider({"pays": ["DE"]})
        self._collecter({("DE", o): plein for o in range(0, 500, 50)})
        self.assertEqual(len(self.appels), self.conf["classicdriver"]["pages_max"])

    def test_erreur_reseau_compte_sans_tout_arreter(self):
        def panne(url):
            raise classicdriver.ErreurClassicDriver("HTTP 403")
        vrai, classicdriver._requete = classicdriver._requete, panne
        try:
            stats = classicdriver.collecter(self.con, FICHES, self.conf, log=lambda *_: None)
        finally:
            classicdriver._requete = vrai
        self.assertEqual(stats["erreurs"], 2)

    def test_blocage_cloudflare_arrete_les_autres_pays(self):
        import email.message, io, urllib.error
        h = email.message.Message(); h["cf-mitigated"] = "challenge"
        def defi(req, timeout=None):
            raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", h, io.BytesIO(b""))
        self.conf["preferences"] = preferences.valider({"pays": ["FR", "GB", "DE"]})
        vrai, classicdriver.urllib.request.urlopen = classicdriver.urllib.request.urlopen, defi
        try:
            stats = classicdriver.collecter(self.con, FICHES, self.conf, log=lambda *_: None)
        finally:
            classicdriver.urllib.request.urlopen = vrai
        self.assertEqual(stats["erreurs"], 1)
        self.assertIn("Cloudflare", stats["blocage"])
        b = quotidien.lancer(self.con, FICHES, self.conf, lambda *_: None, collecteur_cd=lambda *a: stats)
        self.assertIn("bloqué par Cloudflare", quotidien.rapport_md(b, self.conf))

    def test_export_csv_relu_par_l_import(self):
        items = [{"nid": 1, "alias": "/cars/a", "title": "1990 Peugeot 205 GTI 1.9", "country": "FR", "manufactured_year": 1990,
                  "price": [{"type": "fixed", "amount": 9000, "currency": "EUR"}], "mileage": {"quantity": 120000, "unit": "km"}},
                 {"nid": 2, "alias": "/cars/b", "title": "1990 Tracteur inconnu", "country": "FR",
                  "price": [{"type": "fixed", "amount": 9000, "currency": "EUR"}]}]
        self.conf["preferences"] = preferences.valider({"pays": ["FR"]})
        vrai, classicdriver._requete = classicdriver._requete, lambda url: {"items": items, "count": 2}
        chemin = os.path.join(self.tmp.name, "releves", "cd.csv")
        try:
            st = classicdriver.exporter_csv(chemin, FICHES, self.conf, log=lambda *_: None)
        finally:
            classicdriver._requete = vrai
        self.assertEqual((st["vues"], st["hors_modeles"]), (2, 1))
        from vroum_lib.importers import importer_csv
        n, _ = importer_csv(self.con, chemin, FICHES, self.conf)
        self.assertEqual((n, st["gardees"]), (1, 1))
        ligne = self.con.execute("SELECT url, prix FROM annonces").fetchone()
        self.assertEqual(tuple(ligne), ("https://www.classicdriver.com/en/cars/a", 9000))

    def test_passe_du_jour_et_rapport(self):
        self.conf["releves"] = os.path.join(self.tmp.name, "releves")
        os.makedirs(self.conf["releves"])

        def faux_cd(con, fiches, conf, log):
            return dict(vues=3, gardees=1, nouvelles=1, baisses=0, erreurs=0, sans_prix=1, devise_inconnue=0, hors_modeles=1, hors_preferences=0)
        b = quotidien.lancer(self.con, FICHES, self.conf, lambda *_: None, collecteur_cd=faux_cd)
        self.assertEqual((b["classicdriver_etat"], b["etat"]), ("ok", "ok"))
        self.assertIn("Classic Driver : ok (3 résultats vus, 1 gardés", quotidien.rapport_md(b, self.conf))


class SourceCoupee(unittest.TestCase):
    def test_desactivee_par_defaut(self):
        # Cloudflare bloque tout client automatique, cloud comme PC (#130, #132) : fye a choisi d'abandonner la source.
        self.assertFalse(DEFAUT["classicdriver"]["actif"])


if __name__ == "__main__":
    unittest.main()
