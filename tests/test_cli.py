"""La commande `python vroum.py …` de bout en bout, et le taux de change du jour (BCE) sans réseau."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)

import vroum  # noqa: E402
from vroum_lib import db  # noqa: E402
from vroum_lib.config import DEFAUT, maj_taux_bce  # noqa: E402

XML_BCE = ("<Cube><Cube time='2026-12-10'><Cube currency='USD' rate='1.0512'/>"
           "<Cube currency='GBP' rate='0.8547'/><Cube currency='CHF' rate='0.9321'/></Cube></Cube>")


class Reponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


class Commande(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = os.path.join(tmp.name, "t.db")
        self.config = os.path.join(tmp.name, "config.json")
        with open(self.config, "w", encoding="utf-8") as f:
            json.dump({"base": self.base, "taux_auto_bce": False}, f)
        # aucune commande testée ici ne doit toucher au réseau
        reseau = mock.patch("urllib.request.urlopen", side_effect=AssertionError("appel réseau"))
        reseau.start()
        self.addCleanup(reseau.stop)
        ouvertes = []
        vrai = db.connecter
        suivi = mock.patch("vroum.db.connecter", side_effect=lambda chemin: ouvertes.append(vrai(chemin)) or ouvertes[-1])
        suivi.start()
        self.addCleanup(suivi.stop)
        self.addCleanup(lambda: [c.close() for c in ouvertes])

    def lancer(self, *args):
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            vroum.main(["--config", self.config, *args])
        return sortie.getvalue()

    def lignes(self):
        con = db.connecter(self.base)
        self.addCleanup(con.close)
        return db.lignes(con)

    def test_modeles(self):
        sortie = self.lancer("modeles")
        self.assertIn("honda-prelude", sortie)
        self.assertIn("demande", sortie)

    def test_import_puis_top(self):
        sortie = self.lancer("import", os.path.join(RACINE, "exemples", "annonces_exemple.csv"))
        self.assertRegex(sortie, r"^\d+ annonces importées, \d+ ignorées")
        base = self.lignes()
        self.assertGreater(len(base), 10)
        self.assertTrue(all(r["verdict"] for r in base), "l'import doit noter les annonces")
        top = self.lancer("top", "5")
        gardees = sorted((r for r in base if r["verdict"] != "ecarter" and r["score_opportunite"] is not None),
                         key=lambda r: -r["score_opportunite"])
        self.assertTrue(gardees)
        self.assertIn(gardees[0]["url"], top)
        for r in base:
            if r["verdict"] == "ecarter":
                self.assertNotIn(r["url"], top)

    def test_score(self):
        self.lancer("import", os.path.join(RACINE, "exemples", "annonces_exemple.csv"))
        self.assertRegex(self.lancer("score"), r"^\d+ annonces évaluées \(1 £ = 1\.17 €\)")

    def test_commande_inconnue(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            self.lancer("inconnue")

    def test_mot_sans_cles(self):
        """Sans identifiants DVSA : message d'erreur lisible, pas de trace Python."""
        with self.assertRaises(SystemExit) as fin:
            self.lancer("mot", "H123ABC")
        self.assertIn("Erreur DVSA", str(fin.exception.code))


class TauxBCE(unittest.TestCase):
    def conf(self, **kw):
        return dict(json.loads(json.dumps(DEFAUT)), **kw)

    def test_taux_lu_et_inverse(self):
        """La BCE publie 1 EUR = 0,8547 GBP ; l'outil garde 1 GBP = 1,17 EUR."""
        with mock.patch("urllib.request.urlopen", return_value=Reponse(XML_BCE.encode())) as appel:
            conf = maj_taux_bce(self.conf(taux_auto_bce=True))
        self.assertEqual(conf["taux_change"]["GBP"], 1.17)
        self.assertIn("ecb.europa.eu", appel.call_args[0][0])

    def test_hors_ligne_taux_inchange(self):
        with mock.patch("urllib.request.urlopen", side_effect=OSError("hors ligne")):
            conf = maj_taux_bce(self.conf(taux_auto_bce=True))
        self.assertEqual(conf["taux_change"]["GBP"], DEFAUT["taux_change"]["GBP"])

    def test_reponse_sans_gbp_taux_inchange(self):
        with mock.patch("urllib.request.urlopen", return_value=Reponse(b"<Cube/>")):
            conf = maj_taux_bce(self.conf(taux_auto_bce=True))
        self.assertEqual(conf["taux_change"]["GBP"], DEFAUT["taux_change"]["GBP"])

    def test_desactive_aucun_appel(self):
        with mock.patch("urllib.request.urlopen") as appel:
            maj_taux_bce(self.conf(taux_auto_bce=False))
        appel.assert_not_called()


if __name__ == "__main__":
    unittest.main()
