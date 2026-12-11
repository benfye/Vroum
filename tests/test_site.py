"""Site « Meilleures offres » : même coût que l'outil, robustesse aux annonces inattendues."""
import copy
import importlib.util
import json
import os
import re
import sys
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)

from vroum_lib import extract, offres, score  # noqa: E402
from vroum_lib.config import DEFAUT, charger_fiches  # noqa: E402

FICHES = charger_fiches()
CONF = json.loads(json.dumps(DEFAUT))


def charger_build():
    spec = importlib.util.spec_from_file_location("vroum_site_build_tests", os.path.join(RACINE, "site", "build.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILD = charger_build()


def annonce(**champs):
    base = {"id": "t1", "url": "https://exemple.test/t1", "titre": "1995 Honda Prelude S", "spec": "2300cc · 88,500 miles · Manual · RHD",
            "prix": 6850, "devise": "GBP", "lieu": "Dunstable", "pays": "GB"}
    base.update(champs)
    return base


CAS = {  # les cinq situations d'achat que l'outil sait chiffrer
    "UK plus de 30 ans, volant à droite": annonce(),
    "UK moins de 30 ans, volant à droite": annonce(titre="2006 Nissan 350Z Roadster", spec="3498cc · 62,000 miles · Manual · RHD", prix=7500),
    "UE hors UK, volant à gauche": annonce(titre="1987 Toyota Celica GT Twin Cam AT160", spec="1600cc · Manual · LHD", prix=3500, devise="EUR", pays="PT"),
    "UE hors UK, volant à droite": annonce(titre="1988 Toyota Supra MK3 3.0i", spec="3000cc · Automatic · RHD", prix=3000, devise="EUR", pays="PT"),
    "France": annonce(titre="1987 Mercedes 190 E 2.0", spec="2000cc · 136,000 km · Manual · LHD", prix=5000, devise="EUR", pays="FR"),
    "Espagne": annonce(titre="1992 Toyota MR2 W20", spec="2000cc · 140,000 km · Manual · LHD", prix=6000, devise="EUR", pays="ES"),
}


class MemeCoutQueLOutil(unittest.TestCase):
    """Le coût du site est `score.cout_rendu` moins la provision (affichée à part : « bénéfice avant travaux »)."""

    def test_cout_egal_dans_chaque_situation(self):
        for nom, a in CAS.items():
            with self.subTest(nom):
                o = offres.evaluer(a, FICHES, CONF)
                fiche = next(f for f in FICHES if f["id"] == o["modele_id"])
                voiture = {"prix_eur": score.en_eur(a["prix"], a["devise"], CONF), "pays": a["pays"], "annee": o["annee"], "conduite": o["volant"]}
                total, detail = score.cout_rendu(voiture, fiche, CONF)
                self.assertEqual(o["cout"], total - detail["provision_remise_en_etat"])
                self.assertEqual(o["travaux"], detail["provision_remise_en_etat"])
                self.assertEqual(o["marge"], o["revente"] - o["cout"] - o["immo"]["cout"])  # immobilisation (#163)
                self.assertEqual(o["net"], o["marge"] - o["travaux"])
                self.assertEqual(sum(o["frais"].values()), o["cout"] - o["prix_eur"])

    def test_les_etapes_d_import_expliquent_tout_le_cout(self):
        for nom, a in CAS.items():
            with self.subTest(nom):
                o = offres.evaluer(a, FICHES, CONF)
                if a["pays"] == CONF["marche_revente"]:
                    self.assertEqual(o["etapes"], [])
                    self.assertIsNone(o["imp"])
                    self.assertTrue(any("Achat en France" in texte for _, texte in o["raisons"]))
                else:
                    self.assertEqual(sum(c or 0 for _, _, c in o["etapes"]), o["cout"] - o["prix_eur"])

    def test_annonces_reelles(self):
        out, ecartees = BUILD.construire(BUILD.charger_annonces(), FICHES, CONF)
        self.assertEqual(ecartees, [])
        for o in out:
            with self.subTest(o["titre"]):
                self.assertEqual(sum(o["frais"].values()), o["cout"] - o["prix_eur"])
                if o["etapes"]:
                    self.assertEqual(sum(c or 0 for _, _, c in o["etapes"]), o["cout"] - o["prix_eur"])
                    self.assertEqual(o["imp"].startswith("Oui"), o["marge"] >= 0)
                self.assertEqual(o["verdict"], "a-creuser" if o["net"] >= 0 else "neutre" if o["marge"] >= 0 else "trop-cher")

    def test_voiture_modifiee_perd_le_regime_collection(self):
        origine = offres.evaluer(annonce(), FICHES, CONF)
        modifiee = offres.evaluer(annonce(moins=["Voiture modifiée : swap moteur et kit turbo"]), FICHES, CONF)
        self.assertGreater(modifiee["frais"]["taxes"], origine["frais"]["taxes"] * 4)
        self.assertEqual(modifiee["etapes"][3][0], "Homologation")
        self.assertTrue(any("modifiée" in texte for _, texte in modifiee["raisons"]))

    def test_estimation_signalee_non_verifiee(self):
        o = offres.evaluer(CAS["UE hors UK, volant à droite"], FICHES, CONF)
        self.assertIn("estimation", o["source"])
        self.assertTrue(any("non vérifié" in texte for _, texte in o["raisons"]))
        source = offres.evaluer(annonce(), FICHES, CONF)
        self.assertFalse(any("non vérifié" in texte for _, texte in source["raisons"]))

    def test_provision_lue_dans_la_fiche(self):
        fiches = copy.deepcopy(FICHES)
        next(f for f in fiches if f["id"] == "honda-prelude")["provision_eur"] = 2750
        self.assertEqual(offres.evaluer(annonce(), fiches, CONF)["travaux"], 2750)
        self.assertEqual(offres.evaluer(annonce(prov="4000"), fiches, CONF)["travaux"], 4000)


HOSTILES = {
    "objet vide": {},
    "pas un objet": "1995 Honda Prelude",
    "liste": [1, 2],
    "None": None,
    "titre absent": annonce(titre=None),
    "titre nombre": annonce(titre=1995),
    "url absente": {k: v for k, v in annonce().items() if k != "url"},
    "id absent": {k: v for k, v in annonce().items() if k != "id"},
    "pays absent": {k: v for k, v in annonce().items() if k != "pays"},
    "devise absente": annonce(devise=""),
    "devise inconnue": annonce(devise="XYZ"),
    "prix absent": annonce(prix=None),
    "prix texte avec devise": annonce(prix="6 850 £"),
    "prix liste": annonce(prix=[6850]),
    "prix booléen": annonce(prix=True),
    "prix nul": annonce(prix=0),
    "prix négatif": annonce(prix=-500),
    "prix infini": annonce(prix=float("inf")),
    "prix NaN": annonce(prix=float("nan")),
    "prix d'une pièce": annonce(prix=300),
    "année texte illisible": annonce(annee="vers 1995"),
    "année absente du titre": annonce(titre="Honda Prelude S"),
    "modèle inconnu": annonce(titre="1991 Trabant 601"),
    "pays hors Union européenne": annonce(pays="JP", devise="EUR"),
    "année hors bornes": annonce(annee=9999),
    "ligne JSON illisible": {"titre": "listings.jsonl ligne 3", "_invalide": "JSON illisible"},
}

TOLEREES = {
    "spec absente": {k: v for k, v in annonce().items() if k != "spec"},
    "spec None": annonce(spec=None),
    "lieu absent": {k: v for k, v in annonce().items() if k != "lieu"},
    "année en texte": annonce(annee="1995"),
    "prix en texte numérique": annonce(prix="6850"),
    "devise en minuscules": annonce(devise="gbp"),
    "plus en texte simple": annonce(plus="Carnet complet"),
    "pays en minuscules": annonce(pays=" gb "),
    "identifiant avec chemin": annonce(id="../../etc/passwd"),
}


class Robustesse(unittest.TestCase):
    def test_annonces_hostiles_ecartees_avec_une_raison(self):
        for nom, a in HOSTILES.items():
            with self.subTest(nom):
                with self.assertRaises(offres.AnnonceEcartee) as ctx:
                    offres.evaluer(a, FICHES, CONF)
                self.assertGreater(len(str(ctx.exception)), 10)

    def test_messages_disent_la_vraie_cause(self):
        def raison(a):
            with self.assertRaises(offres.AnnonceEcartee) as ctx:
                offres.evaluer(a, FICHES, CONF)
            return str(ctx.exception)

        self.assertIn("prix", raison(HOSTILES["prix absent"]))
        self.assertNotIn("taux", raison(HOSTILES["prix absent"]))
        self.assertIn("XYZ", raison(HOSTILES["devise inconnue"]))
        self.assertIn("pays", raison(HOSTILES["pays absent"]))
        self.assertIn("trop bas", raison(HOSTILES["prix d'une pièce"]))

    def test_annonces_incompletes_mais_chiffrables(self):
        for nom, a in TOLEREES.items():
            with self.subTest(nom):
                o = offres.evaluer(a, FICHES, CONF)
                self.assertIsInstance(o["marge"], int)

    def test_la_generation_ne_tombe_jamais(self):
        tolerees = [dict(a, id=f"tol{i}") for i, a in enumerate(TOLEREES.values())]
        lot = list(HOSTILES.values()) + tolerees + [annonce(id="ok")]
        out, ecartees = BUILD.construire(lot, FICHES, CONF)
        self.assertEqual(len(ecartees), len(HOSTILES))
        self.assertEqual(len(out), len(TOLEREES) + 1)
        self.assertTrue(all(raison for _, raison in ecartees))
        self.assertTrue(all(o["prix_eur"] > 0 for o in out))

    def test_erreur_imprevue_ecarte_l_annonce_sans_arreter(self):
        fiches = copy.deepcopy(FICHES)
        del next(f for f in fiches if f["id"] == "honda-prelude")["annees"]  # fiche abîmée
        out, ecartees = BUILD.construire([annonce(), CAS["France"]], fiches, CONF)
        self.assertEqual([o["titre"] for o in out], ["1987 Mercedes 190 E 2.0"])
        self.assertIn("erreur imprévue (KeyError", ecartees[0][1])

    def test_fichier_d_annonces_abime(self):
        with tempfile.TemporaryDirectory() as dossier:
            with open(os.path.join(dossier, "listings.jsonl"), "w", encoding="utf-8") as f:
                f.write(json.dumps(annonce()) + "\n\n{pas du json\n[1, 2]\n")
            annonces = BUILD.charger_annonces(dossier)  # pas de data_v2.json : toléré
            out, ecartees = BUILD.construire(annonces, FICHES, CONF)
        self.assertEqual(len(out), 1)
        self.assertEqual([titre for titre, _ in ecartees], ["listings.jsonl ligne 3", "listings.jsonl ligne 4"])

    def test_pays_normalise(self):
        reference = offres.evaluer(annonce(), FICHES, CONF)
        for ecrit in ("gb", "UK", " Gb "):
            self.assertEqual(offres.evaluer(annonce(pays=ecrit), FICHES, CONF)["cout"], reference["cout"], ecrit)
        self.assertEqual(offres.evaluer(dict(CAS["France"], pays="fr"), FICHES, CONF)["etapes"], [])

    def test_doublons_ecartes(self):
        out, ecartees = BUILD.construire([annonce(), annonce(prix=7000)], FICHES, CONF)
        self.assertEqual([o["prix"] for o in out], [6850])
        self.assertIn("doublon", ecartees[0][1])

    def test_releve_precedent_abime(self):
        for contenu in ("", "{pas du json", "[1]", '{"a": 1}'):
            with self.subTest(contenu), tempfile.TemporaryDirectory() as dossier:
                with open(os.path.join(dossier, "listings.jsonl"), "w", encoding="utf-8") as f:
                    f.write(json.dumps(annonce()) + "\n")
                with open(os.path.join(dossier, "data_v2.json"), "w", encoding="utf-8") as f:
                    f.write(contenu)
                out, _ = BUILD.construire(BUILD.charger_annonces(dossier), FICHES, CONF)
                self.assertEqual(len(out), 1)

    def test_defaut_annonce_releve_la_reserve_comme_dans_l_outil(self):
        saine = offres.evaluer(annonce(), FICHES, CONF)
        rouillee = offres.evaluer(annonce(moins=["Rouille perforante sur les bas de caisse"]), FICHES, CONF)
        self.assertEqual(rouillee["travaux"], saine["travaux"] + score.SURCOUTS["rouille"])
        self.assertEqual(rouillee["cout"], saine["cout"])
        fixee = offres.evaluer(annonce(moins=["Rouille perforante"], prov=5000), FICHES, CONF)
        self.assertEqual(fixee["travaux"], 5000)

    def test_phrases_justes(self):
        au_prix = offres.evaluer(annonce(titre="1984 Mercedes 190 D (W201)", spec="Diesel · 168,000 km · Manual · LHD", prix=7000, devise="EUR", pays="FR"), FICHES, CONF)
        self.assertIn("au niveau du marché", au_prix["raisons"][0][1])
        self.assertTrue(offres.evaluer(CAS["France"], FICHES, CONF)["phrase"].startswith("Achetée en France"))

    def test_fichier_vide_et_dates(self):
        self.assertEqual(BUILD.construire([], FICHES, CONF), ([], []))
        self.assertIsNone(BUILD.date_releve([{"releve": "hier"}, {"releve": 20261210}, {}]))
        self.assertEqual(BUILD.date_releve([{"releve": "2026-12-01"}, {"releve": "pas-une-date"}, {"releve": "2026-13-01"}, {"releve": "2026-02-30"}]), "1er décembre 2026")
        self.assertEqual(BUILD.date_releve([{"releve": "2026-03-01"}]), "1er mars 2026")

    def test_photo_ne_sort_pas_du_dossier(self):
        self.assertIsNone(BUILD.photo("../build"))
        self.assertIsNone(BUILD.photo("inexistante"))


class SourceUnique(unittest.TestCase):
    def test_offres_ne_nomme_ses_chiffres_qu_une_fois(self):
        """Dans offres.py, un nombre de 3 chiffres ou plus n'apparaît que dans une constante nommée en tête.

        Tolérés : 100 et 1000, qui ne sont que des conversions (pourcentage, milliers de km).
        """
        with open(os.path.join(RACINE, "vroum_lib", "offres.py"), encoding="utf-8") as f:
            lignes = f.read().split("\n")
        fautives = [l for l in lignes if re.search(r"(?<![\w.])(?!1000?\b)\d{3,}(?!\w)", l) and not re.match(r"[A-Z_]+ = ", l) and "000 km" not in l]
        self.assertEqual(fautives, [])

    def test_taux_de_change_de_la_configuration(self):
        conf = copy.deepcopy(CONF)
        conf["taux_change"]["GBP"] = 1.5
        self.assertEqual(offres.evaluer(annonce(), FICHES, conf)["prix_eur"], round(6850 * 1.5))

    def test_decote_volant_a_droite_de_la_configuration(self):
        conf = copy.deepcopy(CONF)
        conf["decote_conduite_droite"] = 0.5
        gauche = offres.evaluer(annonce(spec="2300cc · 150,000 km · Manual · LHD"), FICHES, conf)
        droite = offres.evaluer(annonce(spec="2300cc · 150,000 km · Manual · RHD"), FICHES, conf)
        self.assertEqual(droite["revente"], round(gauche["revente"] * 0.5))


if __name__ == "__main__":
    unittest.main()


class ListeVisite(unittest.TestCase):
    """Audit, point 11 (#167) : liste complète « à vérifier sur place », modèle puis contrôles communs et du pays."""

    def test_modele_puis_communs_puis_pays_sans_doublon(self):
        fiche = {"a_verifier": ["Longerons", "Bas de caisse", "Longerons"], "verif_rapide": "Longerons"}
        l = offres.liste_visite(fiche, None, "GB", CONF)
        self.assertEqual(l[:2], ["Longerons", "Bas de caisse"])
        self.assertEqual(len(l), len(set(l)))
        self.assertTrue(set(offres.VISITE_COMMUNE) <= set(l))
        self.assertTrue(any("MOT" in p for p in l))
        self.assertFalse(any("MOT" in p for p in offres.liste_visite(fiche, None, "FR", CONF)))

    def test_chaque_annonce_du_site_a_sa_liste(self):
        out, _ = BUILD.construire(BUILD.charger_annonces(), FICHES, CONF)
        self.assertTrue(all(len(o["verifier"]) >= len(offres.VISITE_COMMUNE) for o in out))


class EncheresUK(unittest.TestCase):
    """Audit, point 6 : lot d'une vente aux enchères britannique, prime acheteur comptée dans le coût rendu."""

    def lot(self, url, prix):
        return {"id": "L1", "url": url, "titre": "1990 Mazda MX-5 1.6", "spec": "RHD", "prix": prix, "devise": "GBP",
                "lieu": "King's Lynn", "pays": "GB"}

    def test_prime_anglia_au_dessus_du_minimum(self):
        conf = dict(CONF, taux_change={**CONF["taux_change"], "GBP": 1.0})
        p = score.prime_encheres("https://www.angliacarauctions.co.uk/lot/1", 5000, conf)
        self.assertEqual(p["cout"], round(5000 * 0.06 * 1.2))

    def test_minimum_swva(self):
        conf = dict(CONF, taux_change={**CONF["taux_change"], "GBP": 1.0})
        self.assertEqual(score.prime_encheres("https://swva.co.uk/lot/9", 1000, conf)["cout"], round(150 * 1.2))

    def test_paliers_mathewsons(self):
        conf = dict(CONF, taux_change={**CONF["taux_change"], "GBP": 1.0})
        url = "https://www.mathewsons.co.uk/auction/lot/lot-2---1990-toyota-mr2/?lot=59100"
        self.assertEqual(score.prime_encheres(url, 1500, conf)["cout"], round(1500 * 0.10 * 1.2))
        self.assertEqual(score.prime_encheres(url, 8000, conf)["cout"], round(8000 * 0.075 * 1.2))
        self.assertEqual(score.prime_encheres(url, 30000, conf)["cout"], round((20000 * 0.075 + 10000 * 0.05) * 1.2))

    def test_catawiki_taux_plus_fixe_sans_tva(self):
        p = score.prime_encheres("https://www.catawiki.com/en/l/105361772", 5000, CONF)
        self.assertEqual(p["cout"], round(5000 * 0.09 + 3))
        self.assertIn("Catawiki", p["note"])
        self.assertEqual(score.prime_encheres("https://auction.catawiki.com/kavels/1", 5000, CONF)["cout"], p["cout"])

    def test_autre_site_sans_prime(self):
        self.assertIsNone(score.prime_encheres("https://www.carandclassic.com/l/C1", 5000, CONF))

    def test_prime_dans_le_cout_et_une_etape(self):
        avec = offres.evaluer(self.lot("https://www.angliacarauctions.co.uk/lot/1", 3000), FICHES, CONF)
        sans = offres.evaluer(self.lot("https://www.carandclassic.com/l/C1", 3000), FICHES, CONF)
        self.assertGreater(avec["cout"], sans["cout"])
        self.assertTrue(any("prime" in t.lower() for t, _, _ in avec["etapes"]))
        self.assertEqual(sum(c or 0 for _, _, c in avec["etapes"]), avec["cout"] - avec["prix_eur"])
        self.assertEqual(sum(avec["frais"].values()), avec["cout"] - avec["prix_eur"])


class ReleveAutomatique(unittest.TestCase):
    """Audit, point 4 : la base exportée vers site/releves/ est lue par le site, sans doublon avec listings.jsonl."""

    def test_export_puis_lecture_par_le_site(self):
        import sqlite3
        import tempfile
        from vroum_lib import db, quotidien
        with tempfile.TemporaryDirectory() as d:
            con = db.connecter(os.path.join(d, "t.db"))
            con.execute("INSERT INTO annonces (url, source, source_id, pays, titre, prix, devise, annee, km, km_unite, conduite, modele_id, actif) "
                        "VALUES ('https://www.ebay.co.uk/itm/42', 'ebay', '42', 'GB', '1991 Mazda MX-5', 3500, 'GBP', 1991, 90000, 'miles', 'droite', 'mazda-mx5-na', 1)")
            con.execute("INSERT INTO annonces (url, source, pays, titre, prix, devise, actif) VALUES ('https://x/1', 'x', 'GB', 'inconnue', 100, 'GBP', 1)")
            lignes = quotidien.exporter_site(con, CONF, jour="2026-12-11")
            self.assertEqual([a["id"] for a in lignes], ["EB-42"])
            self.assertIn("RHD", lignes[0]["spec"])
            os.makedirs(os.path.join(d, "releves"))
            quotidien.ecrire_export(lignes, os.path.join(d, "releves", "auto.jsonl"))
            with open(os.path.join(d, "listings.jsonl"), "w", encoding="utf-8") as f:
                f.write(json.dumps({"id": "C1", "url": "https://www.ebay.co.uk/itm/42", "titre": "doublon"}) + "\n")
            annonces = BUILD.charger_annonces(d)
            self.assertEqual(len(annonces), 1)
            quotidien.ecrire_export(lignes + [dict(lignes[0], url="https://www.ebay.co.uk/itm/43", id="EB-43")], os.path.join(d, "releves", "auto.jsonl"))
            self.assertEqual(len(BUILD.charger_annonces(d)), 2)


class PourquoiUnBenefice(unittest.TestCase):
    """Demande de jérém : la bulle « Pourquoi un bénéfice » refait le calcul ; ses lignes tombent juste sur le bénéfice."""

    def test_les_lignes_font_le_benefice(self):
        out, _ = BUILD.construire(BUILD.charger_annonces(), FICHES, CONF)
        rentables = [o for o in out if o["marge"] > 0]
        self.assertTrue(rentables)
        for o in rentables:
            self.assertEqual(sum(m for _, m, _ in o["pourquoi"]["lignes"]), o["marge"], o["titre"])
        self.assertTrue(all(o["pourquoi"] == [] for o in out if o["marge"] <= 0))
