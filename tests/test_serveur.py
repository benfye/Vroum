import csv
import io
import json
import os
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from datetime import date
from http.server import ThreadingHTTPServer
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import preferences, server  # noqa: E402
from vroum_lib.config import DEFAUT, charger_fiches  # noqa: E402
from vroum_lib.server import creer_handler  # noqa: E402

FICHES = charger_fiches()
CONF = json.loads(json.dumps(DEFAUT))

PRELUDE = {"url": "https://www.leboncoin.fr/ad/voitures/1", "titre": "Honda Prelude 2.2 VTEC", "prix": 6500,
           "annee": 1994, "km": 150000, "description": "Bel état, factures, entretien suivi. " * 8}
PRELUDE_CHERE = {"url": "https://www.leboncoin.fr/ad/voitures/2", "titre": "Honda Prelude 2.2 VTEC", "prix": 30000,
                 "annee": 1994, "km": 150000, "description": "Bel état, factures, entretien suivi. " * 8}
CAPTURE = {"url": "https://www.leboncoin.fr/ad/voitures/3", "titre": "Annonce", "texte": "Bel état, factures. " * 10,
           "jsonld": [json.dumps({"@type": "Car", "name": "Honda Prelude 2.2 VTEC", "vehicleModelDate": "1994",
                                  "mileageFromOdometer": {"value": "150000", "unitCode": "KMT"},
                                  "offers": {"price": "6500", "priceCurrency": "EUR"}})]}
HISTORIQUE_MOT = {"make": "HONDA", "model": "PRELUDE", "motTests": [
    {"completedDate": "2019-05-01", "testResult": "PASSED", "odometerValue": "90000", "odometerUnit": "MI",
     "odometerResultType": "READ"},
    {"completedDate": "2021-05-01", "testResult": "PASSED", "odometerValue": "62000", "odometerUnit": "MI",
     "odometerResultType": "READ"}]}


class DateFigee(date):
    @classmethod
    def today(cls):
        return cls(2026, 6, 1)


class Reponse:
    def __init__(self, r):
        self.code = r.status if hasattr(r, "status") else r.code
        self.entetes = r.headers
        self.octets = r.read()

    @property
    def texte(self):
        return self.octets.decode("utf-8")

    @property
    def json(self):
        return json.loads(self.texte)


class ServeurTest(unittest.TestCase):
    """Un vrai serveur sur un port libre et une base vide par test."""

    def setUp(self):
        for cible in ("vroum_lib.score.date", "vroum_lib.signaux.date"):
            p = mock.patch(cible, DateFigee)
            p.start()
            self.addCleanup(p.stop)
        self.dossier = tempfile.mkdtemp(prefix="vroum-test-")
        self.addCleanup(shutil.rmtree, self.dossier, True)
        self.conf = json.loads(json.dumps(CONF))
        self.conf["base"] = os.path.join(self.dossier, "t.db")
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), creer_handler(self.conf, FICHES))
        self.url = "http://127.0.0.1:%d" % self.srv.server_address[1]
        self.fil = threading.Thread(target=self.srv.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        self.fil.start()
        self.addCleanup(self._arreter)
        self.ouvreur = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _arreter(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.fil.join()

    def _requete(self, chemin, donnees=None):
        req = urllib.request.Request(self.url + chemin, data=donnees)
        if donnees is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with self.ouvreur.open(req, timeout=10) as r:
                return Reponse(r)
        except urllib.error.HTTPError as e:
            with e:
                return Reponse(e)

    def get(self, chemin):
        return self._requete(chemin)

    def post(self, chemin, corps):
        return self._requete(chemin, json.dumps(corps).encode("utf-8"))

    def post_brut(self, chemin, octets):
        return self._requete(chemin, octets)

    def refus(self, r, code):
        """Réponse d'erreur propre : code attendu, JSON avec un message non vide."""
        self.assertEqual(r.code, code, r.texte)
        self.assertIn("application/json", r.entetes["Content-Type"])
        self.assertEqual(list(r.json), ["erreur"])
        self.assertIsInstance(r.json["erreur"], str)
        self.assertTrue(r.json["erreur"].strip())
        return r.json["erreur"]

    def ajouter(self, annonce=PRELUDE):
        r = self.post("/api/manuel", annonce)
        self.assertEqual(r.code, 200, r.texte)
        return r.json["annonce"]["id"]


class Pages(ServeurTest):
    def test_accueil(self):
        for chemin in ("/", "/index.html"):
            r = self.get(chemin)
            self.assertEqual(r.code, 200, chemin)
            self.assertEqual(r.entetes["Content-Type"], "text/html; charset=utf-8")
            self.assertIn("<html", r.texte.lower())
        self.assertEqual(self.get("/").octets, self.get("/index.html").octets)

    def test_ajouter(self):
        r = self.get("/ajouter")
        self.assertEqual(r.code, 200)
        self.assertEqual(r.entetes["Content-Type"], "text/html; charset=utf-8")
        self.assertEqual(int(r.entetes["Content-Length"]), len(r.octets))

    def test_marque_page(self):
        r = self.get("/marque-page.js")
        self.assertEqual(r.code, 200)
        self.assertEqual(r.entetes["Content-Type"], "text/javascript; charset=utf-8")
        self.assertTrue(r.octets)

    def test_get_inconnu(self):
        r = self.get("/nimporte/quoi")
        self.assertEqual(r.code, 404)
        self.assertIn("application/json", r.entetes["Content-Type"])
        self.assertEqual(r.json, {"erreur": "introuvable"})

    def test_post_inconnu(self):
        r = self.post("/nimporte/quoi", {})
        self.assertEqual(r.code, 404)
        self.assertEqual(r.json, {"erreur": "introuvable"})


class Referentiel(ServeurTest):
    def test_modeles(self):
        r = self.get("/api/modeles")
        self.assertEqual(r.code, 200)
        self.assertEqual(r.entetes["Content-Type"], "application/json; charset=utf-8")
        self.assertEqual(r.json, FICHES)

    def test_liens_un_bloc_par_modele(self):
        blocs = self.get("/api/liens").json
        attendus = [f["id"] for f in FICHES if f["id"] != "autre"]
        self.assertEqual([b["modele"] for b in blocs], attendus)
        noms = {f["id"]: f["nom"] for f in FICHES}
        for b in blocs:
            self.assertEqual(b["nom"], noms[b["modele"]])
            # seulement les pays des préférences (data/preferences.json)
            pays = set(preferences.de_conf(self.conf)["pays"])
            self.assertEqual(len(b["liens"]), sum(p in pays for p, _, _ in server.LIENS), b["modele"])
            self.assertEqual({x["pays"] for x in b["liens"]}, pays)
            for lien in b["liens"]:
                self.assertTrue(lien["url"].startswith("https://"), lien)
                self.assertNotIn(" ", lien["url"])
                self.assertNotIn("(", lien["url"])

    def test_liens_nom_nettoye_et_encode(self):
        blocs = {b["modele"]: b for b in self.get("/api/liens").json}
        m190 = {x["site"]: x["url"] for x in blocs["mercedes-190"]["liens"]}
        self.assertEqual(blocs["mercedes-190"]["nom"], "Mercedes 190 (W201)")
        self.assertEqual(m190["leboncoin"], "https://www.leboncoin.fr/recherche?category=2&text=Mercedes%20190")
        self.assertEqual(m190["eBay.co.uk"], "https://www.ebay.co.uk/sch/i.html?_nkw=Mercedes%20190")
        crx = {x["site"]: x["url"] for x in blocs["honda-crx"]["liens"]}
        self.assertEqual(crx["Wallapop"], "https://es.wallapop.com/app/search?keywords=Honda%20CRX")
        serie3 = {x["site"]: x["url"] for x in blocs["bmw-e30"]["liens"]}
        self.assertEqual(serie3["Milanuncios"], "https://www.milanuncios.com/anuncios/?s=BMW%20S%C3%A9rie%203")


class Ajout(ServeurTest):
    def _verifier_evaluee(self, a):
        self.assertEqual(a["modele_id"], "honda-prelude")
        self.assertEqual((a["annee"], a["km"], a["prix_eur"], a["pays"]), (1994, 150000, 6500, "FR"))
        self.assertIn(a["verdict"], ("a-creuser", "neutre", "trop-cher", "prudence", "a-estimer", "ecarter"))
        self.assertIsInstance(a["score_opportunite"], (int, float))
        self.assertIsInstance(a["score_risque"], (int, float))
        self.assertIsInstance(a["alertes"], list)
        self.assertIsInstance(a["points_forts"], list)
        self.assertIsInstance(a["detail_cout"], dict)
        self.assertEqual(a["detail_cout"]["prix"], 6500)
        self.assertEqual(a["cout_rendu_eur"], sum(v for v in a["detail_cout"].values() if isinstance(v, (int, float))))
        immo = DEFAUT["immobilisation"]["mois_vente"] * DEFAUT["immobilisation"]["cout_mois_eur"]  # #163 (Prelude : délai par défaut)
        self.assertEqual(a["marge_eur"], a["valeur_marche_eur"] - a["cout_rendu_eur"] - immo)
        self.assertNotIn("description", a)

    def test_manuel_nouvelle_puis_maj(self):
        r = self.post("/api/manuel", PRELUDE)
        self.assertEqual(r.code, 200, r.texte)
        self.assertEqual(r.json["etat"], "nouvelle")
        self._verifier_evaluee(r.json["annonce"])
        r2 = self.post("/api/manuel", PRELUDE)
        self.assertEqual(r2.code, 200, r2.texte)
        self.assertEqual(r2.json["etat"], "maj")
        self.assertEqual(r2.json["annonce"]["id"], r.json["annonce"]["id"])
        self.assertEqual(len(self.get("/api/annonces").json), 1)

    def test_capture_nouvelle_puis_maj(self):
        r = self.post("/api/capture", CAPTURE)
        self.assertEqual(r.code, 200, r.texte)
        self.assertEqual(r.json["etat"], "nouvelle")
        self.assertEqual(r.json["annonce"]["titre"], "Honda Prelude 2.2 VTEC")
        self.assertEqual(r.json["annonce"]["source"], "leboncoin.fr")
        self._verifier_evaluee(r.json["annonce"])
        r2 = self.post("/api/capture", CAPTURE)
        self.assertEqual((r2.code, r2.json["etat"]), (200, "maj"))

    def test_baisse_de_prix(self):
        aid = self.ajouter()
        r = self.post("/api/manuel", dict(PRELUDE, prix=5900))
        self.assertEqual((r.code, r.json["etat"]), (200, "baisse"))
        hist = self.get("/api/annonce/%d" % aid).json["historique_prix"]
        self.assertEqual([h["prix"] for h in hist], [6500, 5900])

    def test_modele_non_reconnu(self):
        r = self.post("/api/manuel", {"url": "https://www.leboncoin.fr/ad/voitures/9", "titre": "Peugeot 205 Junior",
                                      "prix": 2500, "annee": 1990, "km": 120000})
        self.assertEqual(r.code, 422)
        self.assertEqual(r.json["erreur"], "modèle non reconnu")
        self.assertEqual(r.json["annonce"], {"titre": "Peugeot 205 Junior", "prix": 2500, "devise": "EUR",
                                             "annee": 1990, "km": 120000})
        self.assertEqual(r.json["modeles"], [{"id": f["id"], "nom": f["nom"]} for f in FICHES])
        self.assertEqual(self.get("/api/annonces").json, [])

    def test_piece_refusee(self):
        r = self.post("/api/manuel", {"url": "https://www.ebay.fr/itm/1", "titre": "Phare avant Honda Prelude 1994",
                                      "prix": 2000})
        self.assertEqual(r.code, 422)
        self.assertIn("pièce", r.json["erreur"])
        self.assertEqual(r.json["annonce"]["titre"], "Phare avant Honda Prelude 1994")
        self.assertTrue(r.json["modeles"])

    def test_prix_trop_bas(self):
        r = self.post("/api/manuel", dict(PRELUDE, prix=400))
        self.assertEqual(r.code, 422)
        self.assertIn("prix trop bas", r.json["erreur"])

    def test_capture_refusee(self):
        r = self.post("/api/capture", {"url": "https://www.leboncoin.fr/ad/voitures/8", "titre": "Peugeot 205 Junior",
                                       "texte": "Petite citadine, 2500 €"})
        self.assertEqual(r.code, 422)
        self.assertEqual(r.json["erreur"], "modèle non reconnu")
        self.assertEqual(r.json["annonce"]["titre"], "Peugeot 205 Junior")
        self.assertEqual(len(r.json["modeles"]), len(FICHES))

    def test_modele_fourni_par_le_client(self):
        brut = {"url": "https://www.leboncoin.fr/ad/voitures/9", "titre": "Peugeot 205 Junior", "prix": 2500,
                "annee": 1990, "km": 120000, "modele_id": "peugeot-205-gti"}
        r = self.post("/api/manuel", brut)
        self.assertEqual(r.code, 200, r.texte)
        self.assertEqual(r.json["annonce"]["modele_id"], "peugeot-205-gti")
        self.assertTrue(r.json["annonce"]["verdict"])

    def test_modele_detecte_prioritaire(self):
        r = self.post("/api/manuel", dict(PRELUDE, modele_id="peugeot-205-gti"))
        self.assertEqual(r.code, 200, r.texte)
        self.assertEqual(r.json["annonce"]["modele_id"], "honda-prelude")


class Consultation(ServeurTest):
    def test_liste_vide(self):
        r = self.get("/api/annonces")
        self.assertEqual((r.code, r.json), (200, []))

    def test_liste(self):
        self.ajouter()
        self.ajouter(PRELUDE_CHERE)
        lignes = self.get("/api/annonces").json
        self.assertEqual({a["url"] for a in lignes}, {PRELUDE["url"], PRELUDE_CHERE["url"]})
        for a in lignes:
            self.assertIsInstance(a["alertes"], list)
            self.assertIsInstance(a["points_forts"], list)
            self.assertIsInstance(a["detail_cout"], dict)
            self.assertNotIn("description", a)
            self.assertEqual(a["statut"], "nouvelle")

    def test_detail(self):
        aid = self.ajouter()
        r = self.get("/api/annonce/%d" % aid)
        self.assertEqual(r.code, 200)
        a = r.json
        self.assertEqual(a["id"], aid)
        self.assertEqual(a["description"], PRELUDE["description"])
        self.assertEqual(len(a["historique_prix"]), 1)
        self.assertEqual((a["historique_prix"][0]["prix"], a["historique_prix"][0]["devise"]), (6500, "EUR"))
        self.assertEqual(a["verifications"], [])
        self.assertIsInstance(a["alertes"], list)
        self.assertIsInstance(a["detail_cout"], dict)

    def test_detail_inconnu(self):
        r = self.get("/api/annonce/999")
        self.assertEqual(r.code, 404)
        self.assertEqual(r.json, {"erreur": "inconnue"})


class MiseAJour(ServeurTest):
    def test_statut_notes_km(self):
        aid = self.ajouter()
        r = self.post("/api/annonce/%d" % aid, {"statut": "suivie", "notes": "rappeler lundi", "km": 123456})
        self.assertEqual((r.code, r.json), (200, {"ok": True}))
        a = self.get("/api/annonce/%d" % aid).json
        self.assertEqual((a["statut"], a["notes"], a["km"]), ("suivie", "rappeler lundi", 123456))

    def test_ecartee_reevaluee(self):
        aid = self.ajouter()
        self.assertNotEqual(self.get("/api/annonce/%d" % aid).json["verdict"], "ecarter")
        self.assertEqual(self.post("/api/annonce/%d" % aid, {"statut": "ecartee"}).code, 200)
        a = self.get("/api/annonce/%d" % aid).json
        self.assertEqual((a["statut"], a["verdict"]), ("ecartee", "ecarter"))

    def test_champs_non_autorises_ignores(self):
        aid = self.ajouter()
        avant = self.get("/api/annonce/%d" % aid).json
        r = self.post("/api/annonce/%d" % aid, {"titre": "Piraté", "prix": 1, "url": "https://exemple.invalid/x",
                                                 "verdict": "a-creuser", "notes": "ok"})
        self.assertEqual(r.code, 200)
        apres = self.get("/api/annonce/%d" % aid).json
        self.assertEqual(apres["notes"], "ok")
        for champ in ("titre", "prix", "url", "verdict"):
            self.assertEqual(apres[champ], avant[champ], champ)

    def test_corps_sans_champ_utile(self):
        aid = self.ajouter()
        avant = self.get("/api/annonce/%d" % aid).json
        self.assertEqual(self.post("/api/annonce/%d" % aid, {"titre": "Piraté"}).json, {"ok": True})
        self.assertEqual(self.get("/api/annonce/%d" % aid).json, avant)


class EntreesInvalides(ServeurTest):
    """Issue 38 : toute entrée invalide reçoit une réponse JSON, rien n'est écrit, le serveur reste debout."""

    def _detail(self, aid):
        return self.get("/api/annonce/%d" % aid).json

    def test_nombres_en_texte_refuses(self):
        aid = self.ajouter()
        avant = self._detail(aid)
        for champ in ("km", "annee", "photos"):
            for valeur in ("beaucoup", "150 000 km", "", "12.5", 12.5, -3, True, [1], {"v": 1}):
                with self.subTest(champ=champ, valeur=valeur):
                    message = self.refus(self.post("/api/annonce/%d" % aid, {champ: valeur, "notes": "x"}), 400)
                    self.assertIn(champ, message)
                    self.assertEqual(self._detail(aid), avant)
        r = self.post("/api/annonce/%d" % aid, {"notes": "toujours debout"})
        self.assertEqual((r.code, r.json), (200, {"ok": True}))
        self.assertEqual(self.post("/api/manuel", PRELUDE_CHERE).code, 200)

    def test_nombres_acceptes(self):
        aid = self.ajouter()
        r = self.post("/api/annonce/%d" % aid, {"km": "123456", "annee": 1995, "photos": " 12 "})
        self.assertEqual((r.code, r.json), (200, {"ok": True}))
        a = self._detail(aid)
        self.assertEqual((a["km"], a["annee"], a["photos"]), (123456, 1995, 12))
        self.assertTrue(a["verdict"])

    def test_null_vide_le_champ(self):
        aid = self.ajouter()
        r = self.post("/api/annonce/%d" % aid, {"km": None, "annee": None, "photos": None, "notes": None})
        self.assertEqual((r.code, r.json), (200, {"ok": True}))
        a = self._detail(aid)
        self.assertEqual((a["km"], a["annee"], a["photos"], a["notes"]), (None, None, None, None))
        self.assertTrue(a["verdict"])

    def test_id_non_numerique(self):
        self.ajouter()
        for chemin in ("/api/annonce/abc", "/api/annonce/1/", "/api/annonce/", "/api/annonce/1.5", "/api/annonce/-1"):
            with self.subTest(get=chemin):
                self.refus(self.get(chemin), 404)
        for chemin in ("/api/annonce/abc", "/api/annonce/1/", "/api/mot/abc", "/api/mot/"):
            with self.subTest(post=chemin):
                self.refus(self.post(chemin, {"notes": "x"}), 404)
        self.assertEqual(self.get("/api/annonce/1").code, 200)

    def test_corps_json_invalide(self):
        aid = self.ajouter()
        avant = self._detail(aid)
        for chemin in ("/api/annonce/%d" % aid, "/api/manuel", "/api/capture", "/api/mot/%d" % aid):
            for octets in (b"{pas json", b"[]", b'"texte"', b"12", b"null", b"\xff\xfe"):
                with self.subTest(chemin=chemin, octets=octets):
                    self.refus(self.post_brut(chemin, octets), 400)
        self.assertEqual(self._detail(aid), avant)
        self.assertEqual(len(self.get("/api/annonces").json), 1)

    def test_url_absente(self):
        for chemin in ("/api/manuel", "/api/capture"):
            for corps in ({}, {"titre": "Honda Prelude 2.2 VTEC", "prix": 6500}, dict(PRELUDE, url=""),
                          dict(PRELUDE, url="   "), dict(PRELUDE, url=None), dict(PRELUDE, url=12)):
                with self.subTest(chemin=chemin, corps=corps):
                    self.assertIn("url", self.refus(self.post(chemin, corps), 400).lower())
        self.assertEqual(self.get("/api/annonces").json, [])

    def test_manuel_nombres_en_texte(self):
        """Refusée (422) ou comprise (200) selon la normalisation, mais toujours une réponse JSON."""
        for i, saisie in enumerate(({"prix": "6 500 €"}, {"annee": "mars 1994"}, {"km": "150 000 km"},
                                    {"photos": "douze"}, {"prix": [6500]}, {"titre": 12}, {"description": {"a": 1}})):
            with self.subTest(saisie=saisie):
                r = self.post("/api/manuel", dict(PRELUDE, url="https://www.leboncoin.fr/ad/voitures/5%d" % i, **saisie))
                self.assertIn(r.code, (200, 422), r.texte)
                self.assertIn("application/json", r.entetes["Content-Type"])
                if r.code == 422:
                    self.assertTrue(r.json["erreur"].strip())
                else:
                    self.assertTrue(r.json["annonce"]["verdict"])
        self.assertEqual(self.post("/api/manuel", PRELUDE).code, 200)
        self.assertEqual(self.get("/api/annonces").code, 200)

    def test_capture_mal_formee(self):
        for saisie in ({"texte": None}, {"texte": 12}, {"jsonld": "pas une liste"}, {"jsonld": [12]},
                       {"jsonld": [{"@type": "Car", "mileageFromOdometer": {"value": "beaucoup"}}]}):
            with self.subTest(saisie=saisie):
                r = self.post("/api/capture", dict(CAPTURE, **saisie))
                self.assertIn(r.code, (200, 422), r.texte)
                self.assertIn("application/json", r.entetes["Content-Type"])
        self.assertEqual(self.post("/api/capture", CAPTURE).code, 200)

    def test_erreur_de_normalisation(self):
        for chemin, cible, corps in (("/api/manuel", "vroum_lib.server.normaliser_annonce", PRELUDE),
                                     ("/api/capture", "vroum_lib.server.depuis_capture", CAPTURE)):
            for erreur in (ValueError("invalid literal for int()"), KeyError("url"), TypeError("float()")):
                with self.subTest(chemin=chemin, erreur=erreur):
                    with mock.patch(cible, side_effect=erreur) as faux:
                        r = self.post(chemin, corps)
                    faux.assert_called_once()
                    self.refus(r, 422)
        self.assertEqual(self.get("/api/annonces").json, [])

    def test_mot_id_inconnu(self):
        with mock.patch("vroum_lib.server.mot.historique") as faux:
            self.refus(self.post("/api/mot/999", {"immat": "K123ABC"}), 404)
        faux.assert_not_called()

    def test_mot_immat_invalide(self):
        aid = self.ajouter()
        with mock.patch("vroum_lib.server.mot.historique") as faux:
            self.refus(self.post("/api/mot/%d" % aid, {"immat": ["K123ABC"]}), 400)
        faux.assert_not_called()

    def test_mise_a_jour_id_inexistant(self):
        aid = self.ajouter()
        self.refus(self.post("/api/annonce/%d" % (aid + 1), {"notes": "x"}), 404)
        self.refus(self.post("/api/annonce/%d" % (aid + 1), {}), 404)
        self.assertIsNone(self._detail(aid)["notes"])

    def test_statut_hors_liste(self):
        aid = self.ajouter()
        for statut in ("vendue", "Suivie", "", None, 3, ["suivie"]):
            with self.subTest(statut=statut):
                self.refus(self.post("/api/annonce/%d" % aid, {"statut": statut, "notes": "x"}), 400)
        a = self._detail(aid)
        self.assertEqual((a["statut"], a["notes"]), ("nouvelle", None))
        for statut in ("suivie", "contactee", "achetee", "ecartee", "nouvelle"):
            self.assertEqual(self.post("/api/annonce/%d" % aid, {"statut": statut}).code, 200, statut)
            self.assertEqual(self._detail(aid)["statut"], statut)

    def test_texte_attendu(self):
        aid = self.ajouter()
        for champ in ("notes", "immat"):
            for valeur in (12, ["a"], {"a": 1}):
                with self.subTest(champ=champ, valeur=valeur):
                    self.assertIn(champ, self.refus(self.post("/api/annonce/%d" % aid, {champ: valeur}), 400))
        a = self._detail(aid)
        self.assertEqual((a["notes"], a["immat"]), (None, None))

    def test_modele_fourni_inconnu(self):
        brut = {"url": "https://www.leboncoin.fr/ad/voitures/9", "titre": "Peugeot 205 Junior", "prix": 2500,
                "annee": 1990, "km": 120000}
        for modele in ("inconnu-au-bataillon", "PEUGEOT-205-GTI", 12, ["peugeot-205-gti"], {"id": "peugeot-205-gti"}):
            with self.subTest(modele=modele):
                r = self.post("/api/manuel", dict(brut, modele_id=modele))
                self.assertEqual(r.code, 422, r.texte)
                self.assertEqual(r.json["erreur"], "modèle non reconnu")
                self.assertTrue(r.json["modeles"])
        self.assertEqual(self.get("/api/annonces").json, [])

    def test_exception_inattendue(self):
        aid = self.ajouter()
        with mock.patch("vroum_lib.server.db.lignes", side_effect=RuntimeError("disque plein")):
            for r in (self.get("/api/annonces"), self.get("/api/annonce/%d" % aid), self.get("/export.csv"),
                      self.post("/api/annonce/%d" % aid, {"notes": "x"}), self.post("/api/mot/%d" % aid, {})):
                self.assertIn("disque plein", self.refus(r, 500))
        with mock.patch("vroum_lib.server.score.evaluer_tout", side_effect=RuntimeError("calcul impossible")):
            self.refus(self.post("/api/manuel", PRELUDE_CHERE), 500)
        with mock.patch("vroum_lib.server.db.connecter", side_effect=RuntimeError("base illisible")):
            self.refus(self.get("/api/annonces"), 500)
            self.refus(self.post("/api/manuel", PRELUDE), 500)
        self.assertEqual(self.get("/api/annonces").code, 200)

    def test_longueur_du_corps_invalide(self):
        for longueur in ("abc", "-1"):
            with self.subTest(longueur=longueur):
                req = urllib.request.Request(self.url + "/api/manuel", data=b"{}", headers={"Content-Length": longueur})
                try:
                    with self.ouvreur.open(req, timeout=10) as r:
                        rep = Reponse(r)
                except urllib.error.HTTPError as e:
                    with e:
                        rep = Reponse(e)
                self.refus(rep, 400)


class VerificationMOT(ServeurTest):
    def test_sans_immatriculation(self):
        aid = self.ajouter()
        with mock.patch("vroum_lib.server.mot.historique") as faux:
            r = self.post("/api/mot/%d" % aid, {})
        self.assertEqual(r.code, 400)
        self.assertEqual(r.json, {"erreur": "immatriculation inconnue"})
        faux.assert_not_called()

    def test_historique_enregistre(self):
        aid = self.ajouter()
        with mock.patch("vroum_lib.server.mot.historique", return_value=HISTORIQUE_MOT) as faux:
            r = self.post("/api/mot/%d" % aid, {"immat": "K123ABC"})
        self.assertEqual(r.code, 200, r.texte)
        faux.assert_called_once()
        self.assertEqual(faux.call_args[0][0], "K123ABC")
        self.assertEqual(r.json["resultat"]["marque"], "HONDA")
        self.assertEqual(len(r.json["resultat"]["releves"]), 2)
        self.assertIn("mot-km-recule", {x["code"] for x in r.json["alertes"]})
        a = self.get("/api/annonce/%d" % aid).json
        self.assertEqual(a["immat"], "K123ABC")
        self.assertEqual(len(a["verifications"]), 1)
        verif = a["verifications"][0]
        self.assertEqual(verif["type"], "mot_uk")
        self.assertTrue(verif["date"])
        self.assertEqual(json.loads(verif["resultat"]), r.json["resultat"])
        self.assertIn("mot-km-recule", {x["code"] for x in a["alertes"]})
        self.assertEqual(a["verdict"], "ecarter")

    def test_immat_deja_connue(self):
        aid = self.ajouter()
        self.assertEqual(self.post("/api/annonce/%d" % aid, {"immat": "K123ABC"}).code, 200)
        propre = {"make": "HONDA", "motTests": [HISTORIQUE_MOT["motTests"][0]]}
        with mock.patch("vroum_lib.server.mot.historique", return_value=propre) as faux:
            r = self.post("/api/mot/%d" % aid, {})
        self.assertEqual(r.code, 200, r.texte)
        self.assertEqual(faux.call_args[0][0], "K123ABC")
        self.assertEqual(r.json["alertes"], [])
        self.assertEqual(len(self.get("/api/annonce/%d" % aid).json["verifications"]), 1)

    def test_erreur_du_service(self):
        aid = self.ajouter()
        with mock.patch("vroum_lib.server.mot.historique", side_effect=RuntimeError("service indisponible")):
            r = self.post("/api/mot/%d" % aid, {"immat": "K123ABC"})
        self.assertEqual(r.code, 502)
        self.assertEqual(r.json, {"erreur": "service indisponible"})
        a = self.get("/api/annonce/%d" % aid).json
        self.assertEqual(a["verifications"], [])
        self.assertIsNone(a["immat"])


class ExportCSV(ServeurTest):
    COLONNES = ["verdict", "score_opportunite", "score_risque", "marge_eur", "prix_eur", "cout_rendu_eur",
                "valeur_marche_eur", "modele_id", "version", "annee", "km", "pays", "conduite", "titre", "url", "statut"]

    def test_entetes_et_format(self):
        self.ajouter()
        r = self.get("/export.csv")
        self.assertEqual(r.code, 200)
        self.assertEqual(r.entetes["Content-Type"], "text/csv; charset=utf-8")
        self.assertEqual(r.entetes["Content-Disposition"], "attachment; filename=annonces.csv")
        self.assertTrue(r.octets.startswith(b"\xef\xbb\xbf"))
        lignes = r.octets.decode("utf-8-sig").splitlines()
        self.assertEqual(lignes[0], ";".join(self.COLONNES))
        self.assertEqual(len(lignes), 2)
        self.assertEqual(lignes[1].count(";"), len(self.COLONNES) - 1)

    def test_export_vide(self):
        r = self.get("/export.csv")
        self.assertEqual(r.code, 200)
        self.assertEqual(r.octets.decode("utf-8-sig").splitlines(), [";".join(self.COLONNES)])

    def test_tri_par_opportunite(self):
        self.ajouter(PRELUDE_CHERE)
        self.ajouter()
        self.ajouter(dict(PRELUDE, url="https://www.leboncoin.fr/ad/voitures/4", prix=11000))
        r = self.get("/export.csv")
        lignes = list(csv.DictReader(io.StringIO(r.octets.decode("utf-8-sig")), delimiter=";"))
        scores = [float(x["score_opportunite"]) for x in lignes]
        self.assertEqual(len(scores), 3)
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertGreater(len(set(scores)), 1)
        self.assertEqual(lignes[0]["url"], PRELUDE["url"])
        self.assertEqual(lignes[-1]["url"], PRELUDE_CHERE["url"])
        self.assertEqual(lignes[0]["modele_id"], "honda-prelude")


if __name__ == "__main__":
    unittest.main()
