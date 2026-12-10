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
            self.assertEqual(len(b["liens"]), 7, b["modele"])
            self.assertEqual({x["pays"] for x in b["liens"]}, {"FR", "GB", "ES"})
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
        self.assertEqual(a["marge_eur"], a["valeur_marche_eur"] - a["cout_rendu_eur"])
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
