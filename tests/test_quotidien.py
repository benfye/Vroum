"""Cas limites de la passe quotidienne (python vroum.py quotidien)."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import db, ebay, quotidien  # noqa: E402
from vroum_lib.config import DEFAUT, charger_fiches  # noqa: E402

FICHES = charger_fiches()
ENTETE = "url,titre,prix,devise,pays,annee,km,description\n"
BONNE = "https://x.invalid/{n},Honda Prelude 2.2 VTi 1994,{prix},EUR,FR,1994,168000,factures\n"


def calme(*_):
    pass


class CasLimites(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.conf = json.loads(json.dumps(DEFAUT))
        self.conf["releves"] = os.path.join(self.tmp.name, "releves")
        os.makedirs(self.conf["releves"])
        self.con = db.connecter(os.path.join(self.tmp.name, "t.db"))

    def tearDown(self):
        self.con.close()
        self.tmp.cleanup()

    def _ecrire(self, nom, contenu, mode="w"):
        with open(os.path.join(self.conf["releves"], nom), mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f:
            f.write(contenu)

    def _passe(self, collecteur=None):
        return quotidien.lancer(self.con, FICHES, self.conf, calme, collecteur)

    def test_un_releve_illisible_n_arrete_pas_la_passe(self):
        self._ecrire("1_prix_texte.csv", ENTETE + "https://x.invalid/a,Honda Prelude 2.2 VTi,POA,EUR,FR,1994,abc,ok\n")
        self._ecrire("2_binaire.csv", b"\xff\xfe\x00bad", "wb")
        self._ecrire("3_bon.csv", ENTETE + BONNE.format(n=1, prix=6900))
        b = self._passe()
        self.assertEqual(b["etat"], "partiel")
        self.assertEqual([r["nom"] for r in b["releves"] if "erreur" in r], ["1_prix_texte.csv", "2_binaire.csv"])
        self.assertEqual(len(b["nouvelles"]), 1)
        texte = quotidien.rapport_md(b, self.conf)
        self.assertIn("! Relevé 1_prix_texte.csv illisible", texte)
        # corrigé, le fichier est réessayé à la passe suivante ; le bon n'est pas réimporté
        self._ecrire("1_prix_texte.csv", ENTETE + BONNE.format(n=2, prix=7200))
        os.remove(os.path.join(self.conf["releves"], "2_binaire.csv"))
        b = self._passe()
        self.assertEqual((b["etat"], [r["nom"] for r in b["releves"]], len(b["nouvelles"])), ("ok", ["1_prix_texte.csv"], 1))

    def test_releve_modifie_est_reimporte(self):
        self._ecrire("a.csv", ENTETE + BONNE.format(n=1, prix=7000))
        self._passe()
        self._ecrire("a.csv", ENTETE + BONNE.format(n=1, prix=6500) + BONNE.format(n=2, prix=8000))
        b = self._passe()
        self.assertTrue(b["releves"][0]["corrige"])
        self.assertEqual((len(b["nouvelles"]), len(b["baisses"])), (1, 1))
        self.assertEqual(self._passe()["releves"], [])

    def test_releve_importe_avant_le_suivi_par_empreinte(self):
        self._ecrire("ancien.csv", ENTETE + BONNE.format(n=1, prix=7000))
        self.con.execute("INSERT INTO releves_importes VALUES ('ancien.csv', '2026-12-10T00:00:00', 1)")
        self.assertEqual(self._passe()["releves"], [])
        self.assertEqual(self._passe()["releves"], [])

    def test_dossier_de_releves_absent_ou_vide(self):
        self.conf["releves"] = os.path.join(self.tmp.name, "nulle-part")
        b = self._passe()
        self.assertEqual((b["etat"], b["nouvelles"], b["actives"]), ("ok", [], 0))
        self.assertIn("0 à creuser", quotidien.rapport_md(b, self.conf))

    def test_ebay_injoignable_ou_partiel(self):
        self.conf["ebay"].update(client_id="x", client_secret="y")

        def panne(*_):
            raise ebay.ErreurEbay("HTTP 500")
        self._ecrire("a.csv", ENTETE + BONNE.format(n=1, prix=7000))
        b = self._passe(panne)
        self.assertEqual((b["etat"], len(b["nouvelles"])), ("echec", 1))  # les relevés passent quand même
        b = self._passe(lambda *_: {"vues": 5, "gardees": 0, "erreurs": 2})
        self.assertEqual((b["etat"], b["ebay_etat"]), ("partiel", "2 recherche(s) en échec"))

    def test_journal_des_passes_pour_le_tableau_de_bord(self):
        self.assertIsNone(quotidien.derniere_passe(self.con))
        self._ecrire("a.csv", ENTETE + BONNE.format(n=1, prix=7000))
        self._passe()
        self._passe()
        p = quotidien.derniere_passe(self.con)
        self.assertEqual((p["id"], p["etat"], p["nouvelles"], p["actives"], p["releves_en_echec"]), (2, "ok", 0, 1, 0))
        self.assertEqual(self.con.execute("SELECT nouvelles FROM passes WHERE id=1").fetchone()[0], 1)

    def test_doublons_probables_et_taux_de_bonnes_affaires(self):
        entete = "url,titre,prix,devise,pays,annee,km,description,localisation\n"
        l = "https://x.invalid/{n},Honda Prelude 2.0 1993,{prix},EUR,{pays},1993,173000,ok,{ville}\n"
        self._ecrire("a.csv", entete + l.format(n=1, prix=11900, pays="FR", ville="Faverges") + l.format(n=2, prix=9000, pays="FR", ville="Faverges")
                     + l.format(n=3, prix=9500, pays="FR", ville="Lille") + l.format(n=4, prix=9000, pays="GB", ville="Faverges"))
        b = self._passe()
        self.assertEqual([[a["url"][-1] for a in lot] for lot in b["doublons"]], [["2", "1"]])  # la moins chère d'abord
        texte = quotidien.rapport_md(b, self.conf)
        self.assertIn("## Doublons probables", texte)
        p = quotidien.derniere_passe(self.con)
        self.assertEqual((p["doublons_probables"], p["a_creuser_actives"], p["actives"]), (1, b["a_creuser_actives"], 4))
        self.assertIn(f"{b['a_creuser_actives']} « À creuser » sur 4 annonces actives", texte)

    def test_rapport_court_et_lisible_sur_telephone(self):
        lignes_csv = "".join(BONNE.format(n=i, prix=6000 + 100 * i) for i in range(40))
        lignes_csv += "".join(f"https://x.invalid/c{i},Honda Prelude 2.0 1993 [rare] | top,{60000 + i},EUR,FR,1993,150000,ok\n" for i in range(30))
        self._ecrire("gros.csv", ENTETE + lignes_csv)
        b = self._passe()
        texte = quotidien.rapport_md(b, self.conf)
        self.assertEqual(len(b["nouvelles"]), 70)
        self.assertNotIn("|---", texte)  # pas de tableau large
        self.assertLessEqual(max(len(x) for x in texte.splitlines()), 330)
        self.assertLessEqual(sum(x.startswith("- **") for x in texte.splitlines()), quotidien.DETAIL_MAX)
        self.assertRegex(texte.splitlines()[2], r"^\*\*\d+ à creuser\*\* sur 70 nouvelles annonces")
        self.assertIn("« Trop cher »", texte)

    def test_ebay_meme_annonce_sur_deux_marches_et_tri_recent(self):
        self.conf["ebay"].update(client_id="x", client_secret="y", marches=["EBAY_FR", "EBAY_GB"], details_max_par_lancement=0)
        appels = []

        def faux_requete(url, headers, data=None):
            if "oauth2/token" in url:
                return {"access_token": "t"}
            appels.append(url)
            if "honda+prelude" not in url:
                return {}
            hote = "ebay.fr" if headers["X-EBAY-C-MARKETPLACE-ID"] == "EBAY_FR" else "ebay.co.uk"
            return {"itemSummaries": [{"itemId": "v1|123|0", "legacyItemId": "123", "title": "Honda Prelude 2.2 VTi 1994",
                                       "itemWebUrl": f"https://www.{hote}/itm/123?x=1", "price": {"value": "7000", "currency": "EUR"}}]}
        vrai, ebay._requete = ebay._requete, faux_requete
        try:
            b = self._passe()
        finally:
            ebay._requete = vrai
        self.assertTrue(all("sort=newlyListed" in u for u in appels))
        self.assertEqual((b["ebay"]["doublons"], len(b["nouvelles"]), b["etat"]), (1, 1, "ok"))


if __name__ == "__main__":
    unittest.main()
