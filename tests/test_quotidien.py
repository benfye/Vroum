"""Cas limites de la passe quotidienne (python vroum.py quotidien)."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import db, ebay, preferences, quotidien  # noqa: E402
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
        self.conf["classicdriver"]["actif"] = False  # pas de réseau dans les tests (voir test_classicdriver)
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
        # depuis #40 un prix ou un km en texte se lit ; un relevé reste illisible sans colonne url ou en binaire
        self._ecrire("1_sans_url.csv", "lien,titre,prix\nhttps://x.invalid/a,Honda Prelude 2.2 VTi,6900\n")
        self._ecrire("2_binaire.csv", b"\xff\xfe\x00bad", "wb")
        self._ecrire("3_bon.csv", ENTETE + BONNE.format(n=1, prix=6900))
        b = self._passe()
        self.assertEqual(b["etat"], "partiel")
        self.assertEqual([r["nom"] for r in b["releves"] if "erreur" in r], ["1_sans_url.csv", "2_binaire.csv"])
        self.assertEqual(len(b["nouvelles"]), 1)
        texte = quotidien.rapport_md(b, self.conf)
        self.assertIn("! Relevé 1_sans_url.csv à corriger", texte)
        # corrigé, le fichier est réessayé à la passe suivante ; le bon n'est pas réimporté
        self._ecrire("1_sans_url.csv", ENTETE + BONNE.format(n=2, prix=7200))
        os.remove(os.path.join(self.conf["releves"], "2_binaire.csv"))
        b = self._passe()
        self.assertEqual((b["etat"], [r["nom"] for r in b["releves"]], len(b["nouvelles"])), ("ok", ["1_sans_url.csv"], 1))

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

    def test_passe_interrompue_ne_perd_pas_les_nouveautes(self):
        self.conf["ebay"].update(client_id="x", client_secret="y")
        self._ecrire("a.csv", ENTETE + BONNE.format(n=1, prix=7000))

        def coupure(*_):
            raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self._passe(coupure)
        self.assertIsNone(quotidien.derniere_passe(self.con))  # la passe coupée reste « en-cours »
        b = self._passe(lambda *_: {"vues": 0, "gardees": 0, "erreurs": 0})
        self.assertEqual((len(b["nouvelles"]), b["interrompues"]), (1, 1))
        self.assertIn("interrompue", quotidien.rapport_md(b, self.conf))
        self.assertEqual(len(self._passe(lambda *_: {"vues": 0, "gardees": 0, "erreurs": 0})["nouvelles"]), 0)

    def test_panne_inattendue_d_ebay_laisse_un_rapport(self):
        self.conf["ebay"].update(client_id="x", client_secret="y")
        self._ecrire("a.csv", ENTETE + BONNE.format(n=1, prix=7000))
        for panne in (TimeoutError("délai"), KeyError("access_token"), ValueError("pas du JSON")):
            def collecteur(*_, e=panne):
                raise e
            b = self._passe(collecteur)
            self.assertEqual(b["etat"], "echec")
            self.assertEqual(quotidien.derniere_passe(self.con)["etat"], "echec")
        self.assertEqual(self.con.execute("SELECT SUM(nouvelles) FROM passes").fetchone()[0], 1)

    def test_requete_ebay_convertit_les_pannes_reseau(self):
        import urllib.request
        vrai = urllib.request.urlopen

        def coupe(*a, **k):
            raise TimeoutError("délai dépassé")
        urllib.request.urlopen = coupe
        try:
            with self.assertRaises(ebay.ErreurEbay):
                ebay._requete("https://api.ebay.com/x?y=1", {})
        finally:
            urllib.request.urlopen = vrai

    def test_csv_sans_colonne_url_ou_vide_est_signale(self):
        self._ecrire("excel.csv", "url;titre;prix\nhttps://x.invalid/1;Honda Prelude;5000\n")
        self._ecrire("vide.csv", ENTETE)
        b = self._passe()
        self.assertEqual(b["etat"], "partiel")
        texte = quotidien.rapport_md(b, self.conf)
        self.assertIn("colonne « url » absente", texte)
        self.assertIn("! Relevé vide.csv : aucune annonce importée", texte)
        self.assertEqual([r["nom"] for r in self._passe()["releves"]], ["excel.csv"])  # réessayé tant qu'il n'est pas corrigé

    def test_lignes_ignorees_expliquees(self):
        self._ecrire("a.csv", ENTETE + "https://x.invalid/9,Peugeot 205 Junior,3000,EUR,FR,1990,90000,ok\n")
        texte = quotidien.rapport_md(self._passe(), self.conf)
        self.assertIn("ignorée : Peugeot 205 Junior : modèle non reconnu", texte)

    def test_changement_de_devise_n_est_pas_une_baisse(self):
        self._ecrire("a.csv", ENTETE + BONNE.format(n=1, prix=8000))
        self._passe()
        self._ecrire("a.csv", ENTETE + BONNE.format(n=1, prix=7500).replace("EUR", "GBP"))
        self.assertEqual(self._passe()["baisses"], [])

    def test_note_stable_d_une_passe_a_l_autre(self):
        import shutil
        racine = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        shutil.copy(os.path.join(racine, "data", "releves", "carandclassic_2026-12-10.csv"), self.conf["releves"])
        self._passe()
        avant = self.con.execute("SELECT id, verdict, marge_eur FROM annonces ORDER BY id").fetchall()
        b = self._passe()
        apres = self.con.execute("SELECT id, verdict, marge_eur FROM annonces ORDER BY id").fetchall()
        self.assertEqual([tuple(r) for r in avant], [tuple(r) for r in apres])
        self.assertEqual(len(json.loads(self.con.execute("SELECT nouvelles_ids FROM passes WHERE id=1").fetchone()[0])), 35)
        self.assertEqual(sum(json.loads(quotidien.derniere_passe(self.con)["actives_par_pays"]).values()), b["actives"])

    def test_disparition_ebay_ignoree_si_recherche_saturee_et_csv_perime(self):
        self.conf["ebay"].update(client_id="x", client_secret="y")
        for n, src in ((1, "ebay"), (2, "ebay"), (3, "carandclassic.com")):
            self.con.execute("INSERT INTO annonces (url, source, pays, modele_id, titre, derniere_vue, actif) VALUES (?,?,?,?,?,?,1)",
                             (f"https://x.invalid/{n}", src, "FR" if n == 1 else "GB", "honda-prelude", "Honda Prelude", "2000-01-01T00:00:00"))
        b = self._passe(lambda *_: {"vues": 100, "gardees": 0, "erreurs": 0, "satures": [("honda-prelude", "FR")]})
        # l'annonce eBay hors recherche saturée, non revue depuis plus de 7 jours, est supprimée avec son historique
        self.assertEqual((b["desactivees"], b["supprimees"], b["perimees"]), (0, 1, 1))
        self.assertEqual([tuple(r) for r in self.con.execute("SELECT id, actif FROM annonces ORDER BY id")], [(1, 1), (3, 0)])

    def test_ebay_inactive_a_3_jours_supprimee_a_7(self):
        from datetime import datetime, timedelta
        self.conf["ebay"].update(client_id="x", client_secret="y")
        for n, jours in ((1, 1), (2, 4), (3, 8)):
            vue = (datetime.now() - timedelta(days=jours)).isoformat(timespec="seconds")
            self.con.execute("INSERT INTO annonces (url, source, pays, modele_id, titre, derniere_vue, actif) VALUES (?,?,?,?,?,?,1)",
                             (f"https://x.invalid/{n}", "ebay", "FR", "honda-prelude", "Honda Prelude", vue))
            self.con.execute("INSERT INTO historique_prix VALUES (?,?,?,?)", (n, vue, 5000, "EUR"))
        rien = lambda *_: {"vues": 0, "gardees": 0, "erreurs": 0}  # noqa: E731
        b = self._passe(rien)
        self.assertEqual((b["desactivees"], b["supprimees"]), (1, 1))
        self.assertEqual([tuple(r) for r in self.con.execute("SELECT id, actif FROM annonces ORDER BY id")], [(1, 1), (2, 0)])
        self.assertEqual(self.con.execute("SELECT COUNT(*) FROM historique_prix WHERE annonce_id=3").fetchone()[0], 0)
        self.conf["ebay"]["purger_disparues"] = False  # réglage qui garde tout
        self.con.execute("UPDATE annonces SET derniere_vue='2000-01-01T00:00:00'")
        self.assertEqual(self._passe(rien)["supprimees"], 0)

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
        self.conf["ebay"].update(client_id="x", client_secret="y", details_max_par_lancement=0)
        self.conf["preferences"] = preferences.valider({"pays": ["FR", "GB"]})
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
