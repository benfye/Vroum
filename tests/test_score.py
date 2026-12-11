import json
import os
import sys
import tempfile
import unittest
from datetime import date
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import db, score  # noqa: E402
from vroum_lib.config import DEFAUT  # noqa: E402

CONF = json.loads(json.dumps(DEFAUT))
CONF["immobilisation"] = {"mois_vente": 0, "cout_mois_eur": 0}  # chiffres attendus écrits sans immobilisation (testée à part)
# Frais figés : ces tests vérifient la logique du score, pas les barèmes (testés dans test_vroum.py
# et sourcés dans docs/baremes-import.md). Changer un barème ne doit pas casser ce fichier.
CONF.update(frais_immatriculation_eur=350, frais_ffve_eur=75, pays_ct_a_refaire=[])

FICHE = {"id": "coupe-test", "nom": "Coupé test", "annees": [1985, 2005], "demande": 3, "provision_eur": 1000,
         "versions": [{"cle": "sport", "bonus": 0.20}, {"cle": "luxe", "bonus": 0.50}],
         "prix_repere": {"valeur": 10000, "devise": "EUR", "note": "cote test"}}

NEUTRE = "Belle voiture entretenue avec soin, visible sur rendez-vous le samedi. " * 3


class _Jour(date):
    """Date figée : 15 juin 2025 (30 ans = 1995)."""

    @classmethod
    def today(cls):
        return date(2025, 6, 15)


def figer_date(cas):
    for cible in ("vroum_lib.score.date", "vroum_lib.signaux.date"):
        p = mock.patch(cible, _Jour)
        p.start()
        cas.addCleanup(p.stop)


def comp(i, prix, **kw):
    """Annonce comparable : même modèle, conduite à gauche, version de base."""
    return {"id": i, "modele_id": "coupe-test", "prix_eur": prix, "conduite": "gauche", "version": None,
            "statut": "nouvelle", "alertes": None, "km": None, **kw}


def quatre(**kw):
    """Quatre comparables de médiane 10 000 €."""
    return [comp(10 + i, p, **kw) for i, p in enumerate((8000, 9000, 11000, 12000))]


class Change(unittest.TestCase):
    def test_devises(self):
        self.assertEqual(score.en_eur(1000, "EUR", CONF), 1000)
        self.assertEqual(score.en_eur(1000, "GBP", CONF), 1170)
        self.assertEqual(score.en_eur(1000, "gbp", CONF), 1170)

    def test_arrondi(self):
        self.assertEqual(score.en_eur(99.5, "GBP", CONF), 116)

    def test_devise_inconnue(self):
        self.assertIsNone(score.en_eur(1000, "USD", CONF))

    def test_montant_absent(self):
        self.assertIsNone(score.en_eur(None, "EUR", CONF))

    def test_devise_absente(self):
        self.assertEqual(score.en_eur(1000, None, CONF), 1000)
        self.assertEqual(score.en_eur(1000, "", CONF), 1000)


class ValeurMarche(unittest.TestCase):
    def cible(self, **kw):
        return comp(1, 5000, **kw)

    def test_meme_version(self):
        v, base = score.valeur_marche(self.cible(), quatre(), FICHE, CONF)
        self.assertEqual(v, 9200)
        self.assertEqual(base, "médiane de 4 annonces comparables (conduite à gauche)")

    def test_meme_version_sans_ajustement(self):
        """Comparables de la même version : pas de bonus de version appliqué."""
        v, _ = score.valeur_marche(self.cible(version="sport"), quatre(version="sport"), FICHE, CONF)
        self.assertEqual(v, 9200)

    def test_modele_ajuste_version_superieure(self):
        v, base = score.valeur_marche(self.cible(version="sport"), quatre(), FICHE, CONF)
        self.assertEqual(v, 11040)
        self.assertEqual(base, "médiane de 4 annonces du modèle, ajustée de la version")

    def test_modele_ajuste_version_inferieure(self):
        v, _ = score.valeur_marche(self.cible(), quatre(version="sport"), FICHE, CONF)
        self.assertEqual(v, 7667)

    def test_avec_uk(self):
        pairs = quatre()
        pairs[0]["conduite"] = pairs[1]["conduite"] = "droite"
        v, base = score.valeur_marche(self.cible(), pairs, FICHE, CONF)
        self.assertEqual(v, 9200)
        self.assertEqual(base, "médiane de 4 annonces du modèle (dont UK)")

    def test_avec_uk_ajuste_version(self):
        pairs = quatre(conduite="droite")
        v, _ = score.valeur_marche(self.cible(version="luxe"), pairs, FICHE, CONF)
        self.assertEqual(v, 13800)

    def test_repere(self):
        v, base = score.valeur_marche(self.cible(), quatre()[:3], FICHE, CONF)
        self.assertEqual(v, 9200)
        self.assertEqual(base, "repère de la fiche modèle (cote test)")

    def test_repere_version_et_devise(self):
        fiche = dict(FICHE, prix_repere={"valeur": 10000, "devise": "GBP", "note": "enchères"})
        v, base = score.valeur_marche(self.cible(version="sport"), [], fiche, CONF)
        self.assertEqual(v, 12917)
        self.assertIn("enchères", base)

    def test_repere_devise_inconnue(self):
        """Repère dans une devise sans taux de change : pas d'exception, pas de valeur, et la base nomme la devise."""
        fiche = dict(FICHE, prix_repere={"valeur": 10000, "devise": "USD", "note": "enchères US"})
        for version in (None, "sport"):
            with self.subTest(version=version):
                v, base = score.valeur_marche(self.cible(version=version), quatre()[:3], fiche, CONF)
                self.assertIsNone(v)
                self.assertTrue(base.startswith("pas assez de données"))
                self.assertIn("USD", base)

    def test_devise_inconnue_sans_effet_avec_comparables(self):
        fiche = dict(FICHE, prix_repere={"valeur": 10000, "devise": "USD", "note": "enchères US"})
        v, base = score.valeur_marche(self.cible(), quatre(), fiche, CONF)
        self.assertEqual(v, 9200)
        self.assertNotIn("USD", base)

    def test_aucune_donnee(self):
        v, base = score.valeur_marche(self.cible(), quatre()[:3], None, CONF)
        self.assertIsNone(v)
        self.assertTrue(base.startswith("pas assez de données"))
        sans_repere = {k: x for k, x in FICHE.items() if k != "prix_repere"}
        self.assertIsNone(score.valeur_marche(self.cible(), [], sans_repere, CONF)[0])

    def test_seuil_comparables(self):
        conf = dict(CONF, comparables_min=3)
        v, base = score.valeur_marche(self.cible(), quatre()[:3], None, conf)
        self.assertEqual(v, 8280)
        self.assertIn("3 annonces", base)

    def test_exclusions(self):
        """Une annonce exclue à 100 000 € ne doit pas déplacer la médiane."""
        bloquante = json.dumps([{"code": "sans-papiers", "gravite": "bloquant", "poids": 50}])
        modifiee = json.dumps([{"code": "modifiee", "gravite": "moyen", "poids": 15}])
        cas = {"elle-meme": comp(1, 100000), "ecartee": comp(99, 100000, statut="ecartee"),
               "bloquee": comp(99, 100000, alertes=bloquante), "modifiee": comp(99, 100000, alertes=modifiee),
               "autre modele": comp(99, 100000, modele_id="autre"), "sans prix": comp(99, None)}
        for nom, intrus in cas.items():
            with self.subTest(nom):
                v, base = score.valeur_marche(self.cible(), quatre() + [intrus], FICHE, CONF)
                self.assertEqual(v, 9200)
                self.assertIn("4 annonces", base)

    def test_alerte_non_bloquante_gardee(self):
        rouille = json.dumps([{"code": "rouille", "gravite": "moyen", "poids": 18}])
        v, base = score.valeur_marche(self.cible(), quatre() + [comp(99, 100000, alertes=rouille)], FICHE, CONF)
        self.assertEqual(v, 10120)
        self.assertIn("5 annonces", base)

    def test_exclue_ne_compte_pas(self):
        """Trois comparables valables + une écartée : on retombe sur le repère."""
        pairs = quatre()
        pairs[3]["statut"] = "ecartee"
        self.assertTrue(score.valeur_marche(self.cible(), pairs, FICHE, CONF)[1].startswith("repère"))

    def test_km_ajustement(self):
        for km, attendu in ((100000, 9200), (150000, 8510), (50000, 9890)):
            with self.subTest(km=km):
                self.assertEqual(score.valeur_marche(self.cible(km=km), quatre(km=100000), FICHE, CONF)[0], attendu)

    def test_km_borne_basse(self):
        self.assertEqual(score.valeur_marche(self.cible(km=300000), quatre(km=100000), FICHE, CONF)[0], 7820)

    def test_km_borne_haute(self):
        self.assertEqual(score.valeur_marche(self.cible(km=1), quatre(km=100000), FICHE, CONF)[0], 10580)

    def test_km_trop_peu_de_reperes(self):
        pairs = quatre()
        pairs[0]["km"] = pairs[1]["km"] = 100000
        self.assertEqual(score.valeur_marche(self.cible(km=300000), pairs, FICHE, CONF)[0], 9200)

    def test_km_cible_absent(self):
        self.assertEqual(score.valeur_marche(self.cible(), quatre(km=100000), FICHE, CONF)[0], 9200)

    def test_decote_negociation(self):
        conf = dict(CONF, decote_negociation=0.80)
        self.assertEqual(score.valeur_marche(self.cible(), quatre(), FICHE, conf)[0], 8000)
        self.assertEqual(score.valeur_marche(self.cible(), [], FICHE, conf)[0], 8000)


class CoutRendu(unittest.TestCase):
    def setUp(self):
        figer_date(self)

    def cout(self, fiche=FICHE, conf=CONF, **kw):
        a = {"prix_eur": 5000, "pays": "FR", "annee": 1990, "conduite": "gauche", **kw}
        return score.cout_rendu(a, fiche, conf)

    def test_france(self):
        total, d = self.cout()
        self.assertEqual(total, 6600)
        self.assertEqual(d, {"prix": 5000, "transport": 250, "immatriculation": 350, "provision_remise_en_etat": 1000})

    def test_espagne_collection(self):
        total, d = self.cout(pays="ES")
        self.assertEqual(total, 7414)
        self.assertEqual(d["transport"], 900)
        self.assertEqual(d["immatriculation"], 350)
        self.assertNotIn("taxes_import", d)

    def test_espagne_recente(self):
        total, d = self.cout(pays="ES", annee=2000)
        self.assertEqual(total, 7589)
        self.assertEqual(d["immatriculation"], 350)

    def test_gb_collection(self):
        total, d = self.cout(pays="GB", prix_eur=10000, conduite="droite")
        self.assertEqual(d["transport"], 1200)
        self.assertEqual(d["taxes_import"], 616)
        self.assertIn("5,5", d["note_taxes"])
        self.assertEqual(d["immatriculation"], 350)
        self.assertEqual(d["adaptation_conduite_droite"], 300)
        self.assertEqual(total, 13541)

    def test_gb_moins_de_30_ans(self):
        total, d = self.cout(pays="GB", prix_eur=10000, conduite="droite", annee=2000)
        self.assertEqual(d["taxes_import"], 3584)
        self.assertIn("10 %", d["note_taxes"])
        self.assertEqual(d["immatriculation"], 350)
        self.assertEqual(total, 16684)

    def test_gb_seuil_30_ans(self):
        self.assertEqual(self.cout(pays="GB", prix_eur=10000, annee=1995)[1]["taxes_import"], 616)
        self.assertEqual(self.cout(pays="GB", prix_eur=10000, annee=1996)[1]["taxes_import"], 3584)

    def test_gb_modifiee(self):
        """Modifiée : régime normal même à 30 ans passés."""
        _, d = self.cout(pays="GB", prix_eur=10000, _alertes=[{"code": "modifiee"}])
        self.assertEqual(d["taxes_import"], 3584)
        self.assertIn("modifiée", d["note_taxes"])

    def test_gb_annee_absente(self):
        _, d = self.cout(pays="GB", prix_eur=10000, annee=None)
        self.assertEqual(d["taxes_import"], 3584)
        self.assertEqual(d["immatriculation"], 350)

    def test_conduite_droite_hors_gb(self):
        total, d = self.cout(conduite="droite")
        self.assertEqual(d["adaptation_conduite_droite"], 300)
        self.assertEqual(total, 6900)

    def test_conduite_gauche_sans_adaptation(self):
        self.assertNotIn("adaptation_conduite_droite", self.cout(pays="GB")[1])

    def test_provision_par_defaut(self):
        total, d = self.cout(fiche=None)
        self.assertEqual(d["provision_remise_en_etat"], 2000)
        self.assertEqual(total, 7600)

    def test_surcouts(self):
        attendus = {"non-roulante": 4000, "joint-culasse": 2500, "rouille": 2000, "accident": 2000,
                    "ct-defavorable": 1600, "mot-rouille": 2000, "urgence": 1000}
        for code, provision in attendus.items():
            with self.subTest(code):
                self.assertEqual(self.cout(_alertes=[{"code": code}])[1]["provision_remise_en_etat"], provision)

    def test_surcouts_cumules(self):
        total, d = self.cout(_alertes=[{"code": "rouille"}, {"code": "joint-culasse"}, {"code": "rouille"}])
        self.assertEqual(d["provision_remise_en_etat"], 3500)
        self.assertEqual(total, 9100)

    def test_pays_inconnu(self):
        for pays in ("DE", None):
            with self.subTest(pays=pays):
                total, d = self.cout(pays=pays)
                self.assertEqual(d["transport"], 1500)
                self.assertEqual(d["immatriculation"], 350)
                self.assertNotIn("taxes_import", d)
                self.assertEqual(total, 7925)

    def test_prix_absent(self):
        total, d = self.cout(prix_eur=None)
        self.assertEqual(d["prix"], 0)
        self.assertEqual(total, 1600)

    def test_prix_absent_dit_dans_le_detail(self):
        for prix in (None, 0):
            with self.subTest(prix=prix):
                self.assertIn("prix absent", self.cout(prix_eur=prix)[1]["note_prix"])
        self.assertNotIn("note_prix", self.cout()[1])


class Evaluation(unittest.TestCase):
    def setUp(self):
        figer_date(self)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.con = db.connecter(os.path.join(self.tmp.name, "t.db"))
        self.addCleanup(self.con.close)
        self.n = 0

    def ajouter(self, prix, desc="", **kw):
        self.n += 1
        a = {"url": f"https://exemple.test/{self.n}", "titre": "Coupé test", "description": NEUTRE + desc,
             "prix": prix, "devise": "EUR", "prix_eur": prix, "pays": "FR", "annee": 1995, "km": 123456,
             "conduite": "gauche", "modele_id": "coupe-test", **kw}
        return db.enregistrer(self.con, a)[0]

    def marche(self):
        """Quatre comparables : la cible ajoutée ensuite vaut 9 200 € (médiane 10 000 × 0,92)."""
        for p in (8000, 9000, 11000, 12000):
            self.ajouter(p)

    def evaluer(self, aid, fiche=FICHE, conf=CONF):
        score.evaluer_tout(self.con, [fiche], conf)
        r = db.lignes(self.con, "id=?", (aid,))[0]
        for cle in ("alertes", "points_forts", "detail_cout"):
            r[cle] = json.loads(r[cle])
        r["codes"] = [x["code"] for x in r["alertes"]]
        return r

    def test_nombre_evalue(self):
        self.marche()
        self.assertEqual(score.evaluer_tout(self.con, [FICHE], CONF), 4)

    def test_a_creuser(self):
        self.marche()
        r = self.evaluer(self.ajouter(6500))
        self.assertEqual(r["codes"], [])
        self.assertEqual(r["base_valeur"], "médiane de 4 annonces comparables (conduite à gauche)")
        self.assertEqual(r["valeur_marche_eur"], 9200)
        self.assertEqual(r["cout_rendu_eur"], 8100)
        self.assertEqual(r["marge_eur"], 1100)
        self.assertEqual(r["score_opportunite"], 66)
        self.assertEqual(r["score_risque"], 0)
        self.assertEqual(r["verdict"], "a-creuser")
        self.assertNotIn("note_revente", r["detail_cout"])

    def test_neutre(self):
        self.marche()
        r = self.evaluer(self.ajouter(8000))
        self.assertEqual(r["marge_eur"], -400)
        self.assertEqual(r["score_opportunite"], 45)
        self.assertEqual(r["verdict"], "neutre")

    def test_trop_cher(self):
        self.marche()
        r = self.evaluer(self.ajouter(12000))
        self.assertEqual(r["marge_eur"], -4400)
        self.assertEqual(r["score_opportunite"], 11)
        self.assertEqual(r["verdict"], "trop-cher")

    def test_opportunite_bornee(self):
        self.marche()
        self.assertEqual(self.evaluer(self.ajouter(5000))["score_opportunite"], 97)
        self.assertEqual(self.evaluer(self.ajouter(40000))["score_opportunite"], 0)

    def test_demande_du_modele(self):
        self.marche()
        aid = self.ajouter(8000)
        for demande, opp, verdict in ((5, 55, "neutre"), (2, 40, "neutre"), (1, 35, "trop-cher")):
            with self.subTest(demande=demande):
                r = self.evaluer(aid, fiche=dict(FICHE, demande=demande))
                self.assertEqual((r["score_opportunite"], r["verdict"]), (opp, verdict))

    def test_a_estimer(self):
        r = self.evaluer(self.ajouter(5000, modele_id=None))
        self.assertIsNone(r["valeur_marche_eur"])
        self.assertIsNone(r["marge_eur"])
        self.assertIsNone(r["score_opportunite"])
        self.assertEqual(r["cout_rendu_eur"], 7600)
        self.assertEqual(r["score_risque"], 0)
        self.assertEqual(r["verdict"], "a-estimer")

    def test_conduite_a_droite(self):
        self.marche()
        r = self.evaluer(self.ajouter(5000, pays="GB", conduite="droite", annee=1990))
        self.assertEqual(r["valeur_marche_eur"], 6900)
        self.assertIn("conduite à droite de 25 % appliquée", r["detail_cout"]["note_revente"])
        self.assertEqual(r["detail_cout"]["taxes_import"], 341)
        self.assertEqual(r["cout_rendu_eur"], 8266)
        self.assertEqual(r["marge_eur"], -1366)
        self.assertEqual(r["score_opportunite"], 30)
        self.assertEqual(r["verdict"], "trop-cher")

    def test_modifiee(self):
        self.marche()
        r = self.evaluer(self.ajouter(5000, "Voiture modifiée."))
        self.assertEqual(r["codes"], ["modifiee"])
        self.assertEqual(r["valeur_marche_eur"], 6900)
        self.assertIn("décote de 25 %", r["detail_cout"]["note_revente"])
        self.assertEqual(r["cout_rendu_eur"], 6600)
        self.assertEqual(r["marge_eur"], 300)
        self.assertEqual(r["score_opportunite"], 55)
        self.assertEqual(r["score_risque"], 15)
        self.assertEqual(r["verdict"], "neutre")

    def test_droite_et_modifiee(self):
        self.marche()
        r = self.evaluer(self.ajouter(5000, "Voiture modifiée.", pays="GB", conduite="droite", annee=1990))
        self.assertEqual(r["valeur_marche_eur"], 5175)
        self.assertIn("conduite à droite", r["detail_cout"]["note_revente"])
        self.assertIn("voiture modifiée", r["detail_cout"]["note_revente"])
        self.assertEqual(r["detail_cout"]["taxes_import"], 1984)

    def test_risque_poids_moins_bonus(self):
        """18 + 18 + 8 − 12 = 32 : bonne affaire mais risque ≥ 30, donc neutre."""
        self.marche()
        r = self.evaluer(self.ajouter(5000, "Un peu de rouille, petit accident. Vente urgente, factures fournies."))
        self.assertEqual(sorted(r["codes"]), ["accident", "rouille", "urgence"])
        self.assertEqual([f["code"] for f in r["points_forts"]], ["historique"])
        self.assertEqual(r["score_risque"], 32)
        self.assertEqual(r["cout_rendu_eur"], 8600)
        self.assertEqual(r["score_opportunite"], 58)
        self.assertEqual(r["verdict"], "neutre")

    def test_risque_borne_basse(self):
        self.marche()
        r = self.evaluer(self.ajouter(6500, "Factures fournies, première main."))
        self.assertEqual(r["codes"], [])
        self.assertEqual(len(r["points_forts"]), 2)
        self.assertEqual(r["score_risque"], 0)

    def test_risque_borne_haute(self):
        self.marche()
        r = self.evaluer(self.ajouter(6500, "Paiement par mandat cash. Véhicule épave."))
        self.assertEqual(r["score_risque"], 100)
        self.assertEqual(r["verdict"], "ecarter")

    def test_ecarter_alerte_bloquante(self):
        """Bloquant prioritaire sur prudence, même si l'affaire semble bonne."""
        self.marche()
        r = self.evaluer(self.ajouter(6500, "Paiement par mandat cash."))
        self.assertEqual(r["codes"], ["paiement-douteux"])
        self.assertEqual(r["score_risque"], 60)
        self.assertEqual(r["score_opportunite"], 66)
        self.assertEqual(r["verdict"], "ecarter")

    def test_ecarter_statut(self):
        self.marche()
        aid = self.ajouter(6500)
        self.con.execute("UPDATE annonces SET statut='ecartee' WHERE id=?", (aid,))
        r = self.evaluer(aid)
        self.assertEqual(r["score_risque"], 0)
        self.assertEqual(r["verdict"], "ecarter")

    def test_prudence(self):
        self.marche()
        r = self.evaluer(self.ajouter(5000, "Un peu de rouille, petit accident. Voiture modifiée."))
        self.assertEqual(r["score_risque"], 51)
        self.assertEqual(r["verdict"], "prudence")

    def test_prudence_seuil(self):
        """30 + 12 + 8 = 50 : prudence ; 30 + 18 = 48 : pas encore."""
        self.marche()
        a50 = self.ajouter(5000, "Compteur changé. Vente urgente.", photos=3)
        a48 = self.ajouter(5000, "Véhicule sous gage, un peu de rouille.")
        r = self.evaluer(a50)
        self.assertEqual(sorted(r["codes"]), ["km-non-garanti", "peu-photos", "urgence"])
        self.assertEqual(r["score_risque"], 50)
        self.assertEqual(r["verdict"], "prudence")
        r = self.evaluer(a48)
        self.assertEqual(r["score_risque"], 48)
        self.assertEqual(r["verdict"], "neutre")

    def test_plafond_repere(self):
        r = self.evaluer(self.ajouter(3000))
        self.assertEqual(r["valeur_marche_eur"], 9200)
        self.assertTrue(r["base_valeur"].startswith("repère de la fiche modèle (cote test)"))
        self.assertTrue(r["base_valeur"].endswith("confiance faible, ajoute des annonces de ce modèle"))
        self.assertEqual(r["marge_eur"], 4600)
        self.assertEqual(r["score_opportunite"], 70)
        self.assertEqual(r["verdict"], "a-creuser")

    def test_pas_de_plafond_avec_comparables(self):
        self.marche()
        r = self.evaluer(self.ajouter(3000))
        self.assertEqual(r["codes"], ["prix-tres-bas"])
        self.assertEqual(r["score_risque"], 35)
        self.assertEqual(r["score_opportunite"], 100)
        self.assertEqual(r["verdict"], "neutre")

    def test_repere_sous_le_plafond(self):
        r = self.evaluer(self.ajouter(8000))
        self.assertEqual(r["score_opportunite"], 45)
        self.assertEqual(r["verdict"], "neutre")

    def test_prix_bas_selon_confiance(self):
        """2 000 € pour 9 200 € : bloquant avec comparables, simple alerte sur repère."""
        r = self.evaluer(self.ajouter(2000))
        self.assertEqual([(x["code"], x["gravite"]) for x in r["alertes"]], [("prix-tres-bas", "moyen")])
        self.assertEqual(r["score_risque"], 15)
        self.assertEqual(r["verdict"], "a-creuser")
        self.marche()
        r = self.evaluer(self.ajouter(2000))
        self.assertEqual(r["codes"], ["prix-irreel"])
        self.assertEqual(r["verdict"], "ecarter")

    def test_derniere_verification(self):
        self.marche()
        aid = self.ajouter(6500)
        recule = {"code": "mot-km-recule", "gravite": "bloquant", "poids": 60, "message": "compteur"}
        rouille = {"code": "mot-rouille", "gravite": "moyen", "poids": 18, "message": "corrosion"}
        db.ajouter_verification(self.con, aid, "mot", {}, [recule])
        db.ajouter_verification(self.con, aid, "mot", {}, [rouille])
        r = self.evaluer(aid)
        self.assertEqual(r["codes"], ["mot-rouille"])
        self.assertEqual(r["score_risque"], 18)
        self.assertEqual(r["detail_cout"]["provision_remise_en_etat"], 2000)
        self.assertEqual(r["cout_rendu_eur"], 9100)
        self.assertEqual(r["marge_eur"], 100)
        self.assertEqual(r["score_opportunite"], 51)
        self.assertEqual(r["verdict"], "neutre")

    def test_verification_bloquante(self):
        self.marche()
        aid = self.ajouter(6500)
        autre = self.ajouter(6500)
        recule = {"code": "mot-km-recule", "gravite": "bloquant", "poids": 60, "message": "compteur"}
        db.ajouter_verification(self.con, aid, "mot", {}, [])
        db.ajouter_verification(self.con, aid, "mot", {}, [recule])
        r = self.evaluer(aid)
        self.assertEqual(r["score_risque"], 60)
        self.assertEqual(r["verdict"], "ecarter")
        self.assertEqual(self.evaluer(autre)["codes"], [])

    def test_devise_inconnue_a_estimer(self):
        fiche = dict(FICHE, prix_repere={"valeur": 10000, "devise": "USD", "note": "enchères US"})
        r = self.evaluer(self.ajouter(5000), fiche=fiche)
        self.assertIsNone(r["valeur_marche_eur"])
        self.assertIn("USD", r["base_valeur"])
        self.assertIsNone(r["score_opportunite"])
        self.assertEqual(r["verdict"], "a-estimer")

    def test_sans_prix_a_estimer(self):
        """Sans prix, pas de marge : ni opportunité ni « à creuser », quelle que soit la valeur de marché."""
        self.marche()
        for prix in (None, 0):
            with self.subTest(prix=prix):
                r = self.evaluer(self.ajouter(prix))
                self.assertEqual(r["codes"], [])
                self.assertEqual(r["valeur_marche_eur"], 9200)
                self.assertEqual(r["cout_rendu_eur"], 1600)
                self.assertIn("prix absent", r["detail_cout"]["note_prix"])
                self.assertIsNone(r["marge_eur"])
                self.assertIsNone(r["score_opportunite"])
                self.assertEqual(r["verdict"], "a-estimer")

    def test_sans_prix_sur_repere(self):
        r = self.evaluer(self.ajouter(None))
        self.assertEqual(r["valeur_marche_eur"], 9200)
        self.assertIsNone(r["marge_eur"])
        self.assertIsNone(r["score_opportunite"])
        self.assertEqual(r["verdict"], "a-estimer")

    def test_sans_prix_ecarter_et_prudence_gardes(self):
        self.marche()
        bloquante = self.ajouter(None, "Paiement par mandat cash.")
        risquee = self.ajouter(None, "Compteur changé. Vente urgente.", photos=3)
        ecartee = self.ajouter(None)
        self.con.execute("UPDATE annonces SET statut='ecartee' WHERE id=?", (ecartee,))
        for aid, risque, verdict in ((bloquante, 60, "ecarter"), (risquee, 50, "prudence"), (ecartee, 0, "ecarter")):
            with self.subTest(verdict=verdict, risque=risque):
                r = self.evaluer(aid)
                self.assertIsNone(r["marge_eur"])
                self.assertIsNone(r["score_opportunite"])
                self.assertEqual(r["score_risque"], risque)
                self.assertEqual(r["verdict"], verdict)

    CALCULE = ("valeur_marche_eur", "base_valeur", "cout_rendu_eur", "detail_cout", "marge_eur", "score_opportunite",
               "score_risque", "verdict", "alertes", "points_forts")

    def colonnes(self):
        return {r["id"]: tuple(r[c] for c in self.CALCULE) for r in db.lignes(self.con)}

    def test_premiere_passe_modifiee_exclue(self):
        """Une modifiée à 30 000 € ne déplace pas la médiane, dès la première évaluation."""
        self.marche()
        self.ajouter(30000, "Voiture modifiée.")
        r = self.evaluer(self.ajouter(6500))
        self.assertEqual(r["base_valeur"], "médiane de 4 annonces comparables (conduite à gauche)")
        self.assertEqual(r["valeur_marche_eur"], 9200)
        self.assertEqual(r["verdict"], "a-creuser")

    def test_premiere_passe_bloquantes_exclues(self):
        """Bloquante par le texte ou par une vérification : hors comparables dès la première évaluation."""
        self.marche()
        self.ajouter(30000, "Paiement par mandat cash.")
        verifiee = self.ajouter(30000)
        recule = {"code": "mot-km-recule", "gravite": "bloquant", "poids": 60, "message": "compteur"}
        db.ajouter_verification(self.con, verifiee, "mot", {}, [recule])
        r = self.evaluer(self.ajouter(6500))
        self.assertEqual(r["base_valeur"], "médiane de 4 annonces comparables (conduite à gauche)")
        self.assertEqual(r["valeur_marche_eur"], 9200)

    def test_premiere_passe_prix_irreel_exclu(self):
        """Une annonce à prix irréel (2 000 € pour 8 280 €) sort des comparables des autres, dès la première passe.

        Avec elle, la cible vaudrait 8 280 € (médiane 9 000 sur 5 annonces) ; sans elle, 9 200 € sur 4.
        """
        self.marche()
        irreelle = self.ajouter(2000)
        cible = self.ajouter(6500)
        r = self.evaluer(cible)
        self.assertEqual(r["base_valeur"], "médiane de 4 annonces comparables (conduite à gauche)")
        self.assertEqual(r["valeur_marche_eur"], 9200)
        r = self.evaluer(irreelle)
        self.assertEqual(r["codes"], ["prix-irreel"])
        self.assertEqual(r["base_valeur"], "médiane de 5 annonces comparables (conduite à gauche)")
        self.assertEqual(r["valeur_marche_eur"], 8280)
        self.assertEqual(r["verdict"], "ecarter")

    def test_colonne_alertes_perimee_ignoree(self):
        """Les exclusions se recalculent : une colonne `alertes` laissée par un ancien calcul ne compte pas."""
        self.marche()
        perimee = json.dumps([{"code": "modifiee", "gravite": "bloquant", "poids": 60}])
        self.con.execute("UPDATE annonces SET alertes=? WHERE id=1", (perimee,))
        r = self.evaluer(self.ajouter(6500))
        self.assertEqual(r["valeur_marche_eur"], 9200)
        self.assertEqual(r["base_valeur"], "médiane de 4 annonces comparables (conduite à gauche)")

    def test_idempotent_sur_trois_passes(self):
        """Modifiée, bloquante par le texte, écartée et prix irréel : mêmes colonnes aux passes 1, 2 et 3."""
        self.marche()
        modifiee = self.ajouter(30000, "Voiture modifiée.")
        bloquante = self.ajouter(30000, "Paiement par mandat cash.")
        ecartee = self.ajouter(30000)
        self.con.execute("UPDATE annonces SET statut='ecartee' WHERE id=?", (ecartee,))
        irreelle = self.ajouter(2000)
        cible = self.ajouter(6500)
        score.evaluer_tout(self.con, [FICHE], CONF)
        premiere = self.colonnes()
        for passe in (2, 3):
            with self.subTest(passe=passe):
                score.evaluer_tout(self.con, [FICHE], CONF)
                self.assertEqual(self.colonnes(), premiere)
        attendu = {1: (9200, "neutre"), 2: (8740, "trop-cher"), 3: (7820, "trop-cher"), 4: (7820, "trop-cher"),
                   modifiee: (6210, "trop-cher"), bloquante: (8280, "ecarter"), ecartee: (8280, "ecarter"),
                   irreelle: (8280, "ecarter"), cible: (9200, "a-creuser")}
        for aid, (valeur, verdict) in attendu.items():
            with self.subTest(annonce=aid):
                r = db.lignes(self.con, "id=?", (aid,))[0]
                self.assertEqual((r["valeur_marche_eur"], r["verdict"]), (valeur, verdict))


if __name__ == "__main__":
    unittest.main()


class Immobilisation(unittest.TestCase):
    """Audit du 11/12/2026, point 18 (#163) : garder la voiture jusqu'à la vente coûte, et ce coût sort du bénéfice."""

    def test_mois_par_cout_mensuel(self):
        conf = {"immobilisation": {"mois_vente": 3, "cout_mois_eur": 25}}
        self.assertEqual(score.immobilisation({}, conf), {"mois": 3, "par_mois": 25, "cout": 75})

    def test_la_fiche_modele_donne_son_delai(self):
        conf = {"immobilisation": {"mois_vente": 3, "cout_mois_eur": 25}}
        self.assertEqual(score.immobilisation({"mois_vente": 6}, conf)["cout"], 150)

    def test_sans_reglage_rien_n_est_compte(self):
        self.assertEqual(score.immobilisation({}, {})["cout"], 0)
