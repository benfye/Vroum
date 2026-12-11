"""Vérification des dossiers papiers (issue #143) : règles, auto-test sur dossiers fictifs, stockage privé, serveur."""
import base64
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

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import dossier  # noqa: E402
from vroum_lib.config import DEFAUT, RACINE  # noqa: E402
from vroum_lib.server import creer_handler  # noqa: E402

JOUR = date(2026, 12, 11)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "dossiers_fictifs.json"), encoding="utf-8") as f:
    CAS = json.load(f)["cas"]


class AutoTest(unittest.TestCase):
    def test_chaque_dossier_fictif_a_le_verdict_attendu(self):
        for c in CAS:
            with self.subTest(c["nom"]):
                a = dossier.verifier(c["fiche"], aujourd_hui=JOUR)
                self.assertEqual(a["verdict"], c["attendu"]["verdict"])
                if c["attendu"]["controle"]:
                    cid, etat = c["attendu"]["controle"]
                    self.assertIn((cid, etat), [(x["id"], x["etat"]) for x in a["controles"]])

    def test_un_bloquant_plafonne_le_score(self):
        for c in CAS:
            a = dossier.verifier(c["fiche"], aujourd_hui=JOUR)
            if a["verdict"] == "incoherent":
                self.assertLessEqual(a["score"], dossier.SCORE_MAX_BLOQUANT, c["nom"])
            if a["verdict"] == "coherent":
                self.assertEqual(a["score"], 100, c["nom"])

    def test_toute_regle_citee_a_une_source_datee(self):
        for c in CAS:
            for x in dossier.verifier(c["fiche"], aujourd_hui=JOUR)["controles"]:
                if x["source"]:
                    self.assertIn(x["source"], dossier.SOURCES)
        for k, (titre, url, d) in dossier.SOURCES.items():
            self.assertRegex(d, r"^\d{4}-\d{2}-\d{2}$", k)


class Regles(unittest.TestCase):
    def test_miles_convertis(self):
        self.assertEqual(dossier.km_en_km({"type": "mot", "km": 1000}, "GB"), 1609)
        self.assertEqual(dossier.km_en_km({"type": "ct", "km": 1000}, "FR"), 1000)

    def test_ct_defavorable_avec_accent(self):
        f = json.loads(json.dumps(CAS[0]["fiche"]))
        f["documents"][1]["resultat"] = "Défavorable"
        ct = [x for x in dossier.verifier(f, aujourd_hui=JOUR)["controles"] if x["id"] == "ct"][0]
        self.assertNotEqual(ct["etat"], "ok")

    def test_facture_gb_sans_unite_lue_en_km(self):
        self.assertEqual(dossier.km_en_km({"type": "facture", "km": 70000}, "GB"), 70000)

    def test_series_v5c_volees_gov_uk(self):
        self.assertTrue(dossier.v5c_vole("BG8229501"))
        self.assertTrue(dossier.v5c_vole("BI 2800000"))
        self.assertFalse(dossier.v5c_vole("BG8229500"))
        self.assertFalse(dossier.v5c_vole("BK1234567"))

    def test_date_des_plaques_gb(self):
        self.assertEqual(dossier.date_plaque_gb("L123ABC"), date(1993, 8, 1))
        self.assertEqual(dossier.date_plaque_gb("AB51CDE"), date(2001, 9, 1))
        self.assertEqual(dossier.date_plaque_gb("AB07CDE"), date(2007, 3, 1))
        self.assertEqual(dossier.date_plaque_gb("AB50CDE"), date(2000, 9, 1))
        self.assertIsNone(dossier.date_plaque_gb("ABC123"))

    def test_formats_de_plaque(self):
        self.assertTrue(dossier.format_immat_ok("FR", "AB123CD"))
        self.assertTrue(dossier.format_immat_ok("FR", "1234AB75"))
        self.assertTrue(dossier.format_immat_ok("ES", "1234BCD"))
        self.assertFalse(dossier.format_immat_ok("ES", "1234ABC"))  # pas de voyelle depuis 2000

    def test_titulaire_dans_un_autre_ordre(self):
        self.assertEqual(dossier.nom("Mr John Smith"), dossier.nom("SMITH, John"))
        self.assertEqual(dossier.nom("García López, Juan"), dossier.nom("Juan GARCIA LOPEZ"))


class Stockage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.conf = {"dossiers": os.path.join(self.tmp, "papiers")}

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_refuse_de_ranger_les_papiers_dans_le_depot(self):
        with self.assertRaises(ValueError):
            dossier.racine_stockage({"dossiers": os.path.join(RACINE, "data", "papiers")})

    def test_fichiers_prives_et_noms_nettoyes(self):
        did = dossier.enregistrer(self.conf, CAS[0]["fiche"], aujourd_hui=JOUR)
        n = dossier.ajouter_piece(self.conf, did, "../../carte grise.PDF", base64.b64encode(b"%PDF-1.4 fictif").decode())
        self.assertEqual(n, "carte_grise.PDF")
        p = dossier.chemin_piece(self.conf, did, n)
        self.assertTrue(p.startswith(self.conf["dossiers"]))
        if os.name == "posix":
            self.assertEqual(os.stat(p).st_mode & 0o777, 0o600)
        with self.assertRaises(ValueError):
            dossier.ajouter_piece(self.conf, did, "virus.exe", "QQ==")
        with self.assertRaises(KeyError):
            dossier.lire(self.conf, "../../etc")


class Serveur(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        conf = json.loads(json.dumps(DEFAUT))
        conf["base"] = os.path.join(cls.tmp, "v.db")
        conf["dossiers"] = os.path.join(cls.tmp, "papiers")
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), creer_handler(conf, []))
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        shutil.rmtree(cls.tmp)

    def _req(self, chemin, corps=None, entetes=None):
        r = urllib.request.Request(f"http://127.0.0.1:{self.port}{chemin}", data=json.dumps(corps).encode() if corps is not None else None,
                                   headers={"Content-Type": "application/json", **(entetes or {})})
        try:
            with urllib.request.urlopen(r) as rep:
                return rep.status, rep.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def test_onglet_vide_puis_dossier_verifie(self):
        code, page = self._req("/dossier")
        self.assertEqual(code, 200)
        self.assertIn("noindex", page.decode())
        self.assertEqual(json.loads(self._req("/api/dossiers")[1]), [])
        code, r = self._req("/api/dossier", {"fiche": CAS[1]["fiche"]})
        self.assertEqual(code, 200)
        did = json.loads(r)["id"]
        self.assertEqual(self._req(f"/api/dossier/{did}/piece", {"nom": "ct.jpg", "contenu": base64.b64encode(b"x").decode()})[0], 200)
        d = json.loads(self._req(f"/api/dossier/{did}")[1])
        self.assertEqual(d["analyse"]["verdict"], "incoherent")
        self.assertEqual(d["pieces"], ["ct.jpg"])

    def test_autre_site_ou_autre_hote_refuse(self):
        self.assertEqual(self._req("/api/dossiers", entetes={"Origin": "https://www.leboncoin.fr"})[0], 403)
        self.assertEqual(self._req("/api/dossier", {"fiche": {}}, {"Origin": "https://pirate.example"})[0], 403)
        self.assertEqual(self._req("/api/dossiers", entetes={"Host": "pirate.example"})[0], 403)
        self.assertEqual(self._req("/api/dossiers", entetes={"Sec-Fetch-Site": "cross-site"})[0], 403)


class PagePublique(unittest.TestCase):
    """Sur GitHub Pages, l'onglet Dossiers est une vitrine : aucun envoi possible tant que le site n'est pas protégé."""

    def test_vitrine_sans_envoi_ni_dossier(self):
        sys.path.insert(0, os.path.join(RACINE, "site"))
        import dossiers as page
        with open(os.path.join(RACINE, "site", "dossiers_page.html"), encoding="utf-8") as f:
            html = page.rendre(f.read(), "")
        self.assertIn("Envoi activé une fois l'accès protégé", html)
        self.assertNotRegex(html, r"<form|fetch\(|XMLHttpRequest|<script")
        for balise in __import__("re").findall(r"<(?:input|select|button)\b[^>]*>", html):
            self.assertIn("disabled", balise)
        self.assertNotIn("FICTIF", html)
        self.assertNotIn("SPÉCIMEN", html)


if __name__ == "__main__":
    unittest.main()
