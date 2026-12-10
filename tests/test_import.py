import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import db  # noqa: E402
from vroum_lib.config import DEFAUT, RACINE, charger_fiches  # noqa: E402
from vroum_lib.importers import depuis_capture, garder, importer_csv, normaliser_annonce  # noqa: E402

FICHES = charger_fiches()
CONF = json.loads(json.dumps(DEFAUT))

FR = "https://www.leboncoin.fr/ad/voitures/1"
UK = "https://www.ebay.co.uk/itm/1"


def norm(**brut):
    brut.setdefault("url", FR)
    brut.setdefault("titre", "Honda Prelude")
    return normaliser_annonce(brut, FICHES, CONF)


def capture(**champs):
    champs.setdefault("url", FR)
    champs.setdefault("titre", "Honda Prelude")
    return depuis_capture(champs, FICHES, CONF)


class AvecBase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dossier = tmp.name
        self.con = db.connecter(os.path.join(tmp.name, "t.db"))
        self.addCleanup(self.con.close)

    def historique(self, annonce_id=None):
        req = "SELECT annonce_id, prix, devise FROM historique_prix"
        if annonce_id is not None:
            req += f" WHERE annonce_id = {int(annonce_id)}"
        return [tuple(r) for r in self.con.execute(req + " ORDER BY rowid")]


class Normalisation(unittest.TestCase):
    def test_pays_et_source_depuis_url(self):
        cas = {"https://www.ebay.fr/itm/1": ("FR", "ebay.fr"),
               "https://m.leboncoin.fr/x": ("FR", "leboncoin.fr"),
               "https://www.ebay.co.uk/itm/1": ("GB", "ebay.co.uk"),
               "https://www.pistonheads.com/x": ("GB", "pistonheads.com"),
               "https://es.wallapop.com/item/x": ("ES", "wallapop.com"),
               "https://www.coches.net/x": ("ES", "coches.net"),
               "https://www.mobile.de/x": ("autre", "mobile.de")}
        for url, attendu in cas.items():
            a = norm(url=url)
            self.assertEqual((a["pays"], a["source"]), attendu, url)

    def test_pays_et_source_fournis_conserves(self):
        a = norm(url="https://exemple.invalid/1", pays="ES", source="salon")
        self.assertEqual((a["pays"], a["source"]), ("ES", "salon"))

    def test_url_nettoyee(self):
        self.assertEqual(norm(url="  " + UK + " \n")["url"], UK)

    def test_prix_extrait_du_titre(self):
        a = norm(url=UK, titre="Honda Prelude 2.2 VTi £4,000 ono")
        self.assertEqual((a["prix"], a["devise"], a["prix_eur"]), (4000.0, "GBP", 4680.0))

    def test_prix_extrait_de_la_description(self):
        a = norm(description="Très bel état. Prix : 6 900 € à débattre")
        self.assertEqual((a["prix"], a["devise"], a["prix_eur"]), (6900.0, "EUR", 6900.0))

    def test_devise_par_defaut(self):
        self.assertEqual(norm(url=UK, prix=5000)["devise"], "GBP")
        self.assertEqual(norm(url=FR, prix=5000)["devise"], "EUR")
        self.assertEqual(norm(url="https://www.mobile.de/x", prix=5000)["devise"], "EUR")

    def test_conversion_en_euros(self):
        a = norm(url=UK, prix="5000")
        self.assertEqual((a["prix"], a["prix_eur"]), (5000.0, 5850.0))
        a = norm(url=FR, prix=6900, devise="EUR")
        self.assertEqual(a["prix_eur"], 6900.0)
        a = norm(url=FR, prix="2000", devise="GBP")
        self.assertEqual(a["prix_eur"], 2340.0)

    def test_sans_prix(self):
        a = norm()
        self.assertIsNone(a["prix"])
        self.assertIsNone(a["prix_eur"])

    def test_annee_et_km_en_chaine(self):
        a = norm(annee="1994", km="150000.0")
        self.assertEqual((a["annee"], a["km"]), (1994, 150000))
        self.assertIsInstance(a["annee"], int)
        self.assertIsInstance(a["km"], int)

    def test_annee_et_km_depuis_le_texte(self):
        a = norm(titre="Honda Prelude 2.2 VTi", description="Année 1994, CT OK, 168 000 km")
        self.assertEqual((a["annee"], a["km"], a["km_unite"]), (1994, 168000, "km"))

    def test_km_en_miles(self):
        a = norm(url=UK, description="73,000 miles, long MOT")
        self.assertEqual((a["km"], a["km_unite"]), (117482, "miles"))

    def test_champs_fournis_prioritaires(self):
        a = norm(titre="Honda Prelude 1996 90 000 km 3 000 €", annee=1994, km=150000, prix=6900)
        self.assertEqual((a["annee"], a["km"], a["prix"]), (1994, 150000, 6900.0))

    def test_conduite_par_defaut(self):
        self.assertEqual(norm(url=UK)["conduite"], "droite")
        self.assertEqual(norm(url=FR)["conduite"], "gauche")
        self.assertEqual(norm(url="https://es.wallapop.com/item/x")["conduite"], "gauche")

    def test_conduite_forcee_par_le_texte(self):
        self.assertEqual(norm(url=UK, titre="Honda Prelude LHD")["conduite"], "gauche")
        self.assertEqual(norm(url=UK, description="Left hand drive, imported")["conduite"], "gauche")
        self.assertEqual(norm(url=FR, description="Import anglais, conduite à droite")["conduite"], "droite")

    def test_conduite_fournie_conservee(self):
        self.assertEqual(norm(url=UK, conduite="gauche")["conduite"], "gauche")

    def test_modele_et_version(self):
        a = norm(titre="Mercedes 190E 2.5-16 1989")
        self.assertEqual((a["modele_id"], a["version"]), ("mercedes-190", "16v"))
        a = norm(titre="Mazda MX-5 NA 1.6")
        self.assertEqual((a["modele_id"], a["version"]), ("mazda-mx5-na", None))

    def test_modele_dans_la_description(self):
        a = norm(titre="Belle youngtimer", description="BMW 318is E30 de 1991")
        self.assertEqual((a["modele_id"], a["version"]), ("bmw-e30", "318is"))

    def test_modele_inconnu(self):
        a = norm(titre="Renault Twingo 1.2")
        self.assertIsNone(a["modele_id"])
        self.assertIsNone(a["version"])

    def test_immat_uk(self):
        a = norm(url=UK, description="Rust on rear arches. Reg: R123 ABC")
        self.assertEqual(a["immat"], "R123ABC")
        self.assertIsNone(norm(url=UK, description="Lovely car, long MOT")["immat"])

    def test_immat_fournie_conservee(self):
        a = norm(url=UK, immat="K456 DEF", description="Reg: R123 ABC")
        self.assertEqual(a["immat"], "K456 DEF")

    def test_pas_d_immat_hors_gb(self):
        self.assertNotIn("immat", norm(url=FR, description="Reg: R123 ABC"))

    def test_champs_vides_ignores(self):
        a = norm(url=UK, titre="Honda Prelude 1994 £4,000", prix="", devise=None, annee="", km=None,
                 pays="", source=None, conduite="", vendeur="", localisation=None)
        self.assertEqual((a["pays"], a["source"], a["prix"], a["devise"], a["annee"], a["conduite"]),
                         ("GB", "ebay.co.uk", 4000.0, "GBP", 1994, "droite"))
        self.assertNotIn("vendeur", a)
        self.assertNotIn("localisation", a)

    def test_photos_en_entier(self):
        self.assertEqual(norm(photos="12")["photos"], 12)
        self.assertNotIn("photos", norm())

    def test_entree_non_modifiee(self):
        brut = {"url": " " + FR + " ", "titre": "Honda Prelude", "prix": "6900"}
        normaliser_annonce(brut, FICHES, CONF)
        self.assertEqual(brut, {"url": " " + FR + " ", "titre": "Honda Prelude", "prix": "6900"})


class Filtre(unittest.TestCase):
    def verdict(self, titre, prix=5000, url="https://www.ebay.fr/itm/1"):
        return garder(norm(url=url, titre=titre, prix=prix), CONF)

    def test_annonce_normale(self):
        self.assertEqual(self.verdict("Honda Prelude 2.2 VTi 4WS 1994"), (True, ""))

    def test_modele_non_reconnu(self):
        self.assertEqual(self.verdict("Renault Twingo 1.2"), (False, "modèle non reconnu"))

    def test_prix_trop_bas(self):
        ok, raison = self.verdict("Honda Prelude 2.2", prix=1499)
        self.assertFalse(ok)
        self.assertEqual(raison, "prix trop bas pour une voiture entière (pièce ?)")

    def test_prix_au_seuil(self):
        self.assertEqual(self.verdict("Honda Prelude 2.2", prix=1500), (True, ""))

    def test_seuil_en_euros(self):
        self.assertTrue(self.verdict("Honda Prelude 2.2", prix=1300, url=UK)[0])
        self.assertFalse(self.verdict("Honda Prelude 2.2", prix=1200, url=UK)[0])

    def test_seuil_configurable(self):
        a = norm(titre="Honda Prelude 2.2", prix=5000)
        self.assertFalse(garder(a, dict(CONF, prix_min_eur=6000))[0])

    def test_sans_prix_accepte(self):
        self.assertEqual(garder(norm(titre="Honda Prelude 2.2"), CONF), (True, ""))

    def test_pieces_et_objets(self):
        titres = ["Jantes alu Honda Prelude", "Brochure Honda Prelude 1994", "Honda Prelude miniature 1:18",
                  "Llantas Honda Prelude", "Pièces Honda Prelude", "Honda Prelude headlight",
                  "Recambios Honda Prelude", "Honda Prelude 1/18", "Calandre Mercedes 190E"]
        for titre in titres:
            self.assertEqual(self.verdict(titre), (False, "pièce ou objet, pas une voiture"), titre)

    def test_spares_or_repairs(self):
        self.assertEqual(self.verdict("Honda Prelude 2.2 VTi spares or repairs"), (True, ""))

    def test_boite_manuelle_acceptee(self):
        self.assertTrue(self.verdict("Honda Prelude 2.2i VTEC 1995 boîte manuelle")[0])

    def test_piece_dans_la_description_seulement(self):
        a = norm(titre="Honda Prelude 2.2 VTEC", prix=7900, description="Rabaissée avec jantes 17 pouces")
        self.assertEqual(garder(a, CONF), (True, ""))


class ImportCSV(AvecBase):
    ENTETE = "url,titre,prix,devise,pays,annee,km,description\n"

    def ecrire(self, lignes, bom=True):
        chemin = os.path.join(self.dossier, "annonces.csv")
        with open(chemin, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
            f.write(self.ENTETE + "".join(l + "\n" for l in lignes))
        return chemin

    def test_import_avec_bom(self):
        chemin = self.ecrire([
            'https://exemple.invalid/a/1,Honda Prelude 2.2 VTi 1994,6900,EUR,FR,1994,168000,"Carnet, factures"',
            ",Honda Prelude sans adresse,5000,EUR,FR,1995,100000,",
            "https://exemple.invalid/a/2,Renault Twingo 1.2,2500,EUR,FR,1999,90000,",
            "https://exemple.invalid/a/3,Phare avant Honda Prelude,2000,EUR,FR,,,",
            "https://exemple.invalid/a/4,Honda Prelude 2.2 VTEC,800,EUR,FR,1993,250000,",
            'https://exemple.invalid/a/5,Mazda MX-5 1.8 1995,4000,GBP,GB,,,"Mazda MX-5 1.8i, 73,000 miles, MOT"',
        ])
        n, ignores = importer_csv(self.con, chemin, FICHES, CONF)
        self.assertEqual(n, 2)
        self.assertEqual(ignores, [("Renault Twingo 1.2", "modèle non reconnu"),
                                   ("Phare avant Honda Prelude", "pièce ou objet, pas une voiture"),
                                   ("Honda Prelude 2.2 VTEC", "prix trop bas pour une voiture entière (pièce ?)")])
        base = {r["url"]: r for r in db.lignes(self.con)}
        self.assertEqual(sorted(base), ["https://exemple.invalid/a/1", "https://exemple.invalid/a/5"])
        fr = base["https://exemple.invalid/a/1"]
        self.assertEqual((fr["titre"], fr["prix"], fr["devise"], fr["prix_eur"], fr["pays"], fr["annee"], fr["km"]),
                         ("Honda Prelude 2.2 VTi 1994", 6900.0, "EUR", 6900.0, "FR", 1994, 168000))
        self.assertEqual((fr["modele_id"], fr["version"], fr["conduite"], fr["description"]),
                         ("honda-prelude", "vtec", "gauche", "Carnet, factures"))
        uk = base["https://exemple.invalid/a/5"]
        self.assertEqual((uk["prix_eur"], uk["annee"], uk["km"], uk["km_unite"], uk["conduite"], uk["modele_id"]),
                         (4680.0, 1995, 117482, "miles", "droite", "mazda-mx5-na"))

    def test_import_sans_bom(self):
        chemin = self.ecrire(["https://exemple.invalid/a/1,Peugeot 205 GTI 1.9 1990,9500,EUR,FR,1990,160000,"], bom=False)
        self.assertEqual(importer_csv(self.con, chemin, FICHES, CONF), (1, []))
        self.assertEqual(db.lignes(self.con)[0]["modele_id"], "peugeot-205-gti")

    def test_fichier_sans_ligne(self):
        self.assertEqual(importer_csv(self.con, self.ecrire([]), FICHES, CONF), (0, []))
        self.assertEqual(db.lignes(self.con), [])

    def test_reimport_sans_doublon(self):
        chemin = self.ecrire(["https://exemple.invalid/a/1,Honda Prelude 2.2 VTi 1994,6900,EUR,FR,1994,168000,"])
        importer_csv(self.con, chemin, FICHES, CONF)
        self.assertEqual(importer_csv(self.con, chemin, FICHES, CONF), (1, []))
        self.assertEqual(len(db.lignes(self.con)), 1)
        self.assertEqual(self.historique(), [(1, 6900.0, "EUR")])

    def test_fichier_exemple(self):
        chemin = os.path.join(RACINE, "exemples", "annonces_exemple.csv")
        n, ignores = importer_csv(self.con, chemin, FICHES, CONF)
        self.assertEqual((n, ignores), (26, []))
        self.assertEqual(len(db.lignes(self.con)), 26)
        self.assertEqual(len(db.lignes(self.con, "pays = ?", ("GB",))), 4)
        r = db.lignes(self.con, "url = ?", ("https://exemple.invalid/annonce/prelude-5",))[0]
        self.assertEqual((r["prix_eur"], r["km"], r["conduite"], r["immat"]), (4622.0, 118000, "droite", "R123ABC"))


class Capture(unittest.TestCase):
    VOITURE = {"@type": "Car", "name": "BMW E30 325i", "vehicleModelDate": "1989",
               "mileageFromOdometer": {"value": "161000", "unitCode": "KMT"},
               "offers": {"price": "9800", "priceCurrency": "EUR"}}
    ATTENDU = ("BMW E30 325i", "bmw-e30", "325i", 1989, 161000, 9800.0, "EUR")

    def resume(self, a):
        return (a["titre"], a["modele_id"], a["version"], a["annee"], a["km"], a["prix"], a["devise"])

    def test_jsonld_en_chaine(self):
        self.assertEqual(self.resume(capture(titre="Annonce", jsonld=[json.dumps(self.VOITURE)])), self.ATTENDU)

    def test_jsonld_en_dict(self):
        self.assertEqual(self.resume(capture(titre="Annonce", jsonld=[self.VOITURE])), self.ATTENDU)

    def test_jsonld_en_liste(self):
        bloc = json.dumps([{"@type": "Organization", "name": "Garage"}, self.VOITURE])
        self.assertEqual(self.resume(capture(titre="Annonce", jsonld=[bloc])), self.ATTENDU)

    def test_jsonld_graph(self):
        bloc = {"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "name": "Page"}, "texte", self.VOITURE]}
        self.assertEqual(self.resume(capture(titre="Annonce", jsonld=[bloc])), self.ATTENDU)

    def test_type_en_liste(self):
        a = capture(titre="Annonce", jsonld=[dict(self.VOITURE, **{"@type": ["Product", "Car"]})])
        self.assertEqual(self.resume(a), self.ATTENDU)

    def test_types_non_pertinents_ignores(self):
        blocs = [{"@type": "BreadcrumbList", "name": "BMW E30 325i", "offers": {"price": "1"}},
                 {"@type": "Organization", "name": "Mazda MX-5"}, {"name": "sans type"}]
        a = capture(titre="Honda Prelude 2.2 VTEC", jsonld=blocs)
        self.assertEqual((a["titre"], a["modele_id"], a["prix"]), ("Honda Prelude 2.2 VTEC", "honda-prelude", None))

    def test_json_invalide_ignore(self):
        a = capture(titre="Annonce", jsonld=["{pas du json", "", json.dumps(self.VOITURE)])
        self.assertEqual(self.resume(a), self.ATTENDU)

    def test_offers_en_liste(self):
        offres = [{"price": "9800", "priceCurrency": "EUR"}, {"price": "1", "priceCurrency": "GBP"}]
        a = capture(jsonld=[dict(self.VOITURE, offers=offres)])
        self.assertEqual((a["prix"], a["devise"], a["prix_eur"]), (9800.0, "EUR", 9800.0))

    def test_offers_liste_vide(self):
        self.assertIsNone(capture(jsonld=[dict(self.VOITURE, offers=[])])["prix"])

    def test_prix_en_livres(self):
        a = capture(url=UK, jsonld=[dict(self.VOITURE, offers={"price": 4000, "priceCurrency": "GBP"})])
        self.assertEqual((a["prix"], a["devise"], a["prix_eur"]), (4000.0, "GBP", 4680.0))

    def test_miles_convertis(self):
        for odo in ({"value": 73000, "unitCode": "SMI"}, {"value": "73000", "unitText": "miles"},
                    {"value": "73000", "unitCode": "mi"}):
            a = capture(url=UK, jsonld=[dict(self.VOITURE, mileageFromOdometer=odo)])
            self.assertEqual(a["km"], 117482, odo)

    def test_km_sans_unite(self):
        a = capture(jsonld=[dict(self.VOITURE, mileageFromOdometer={"value": "161000.0"})])
        self.assertEqual(a["km"], 161000)

    def test_annee_selon_le_champ(self):
        cas = [({"vehicleModelDate": 1994}, 1994), ({"productionDate": "1993-05-01"}, 1993),
               ({"dateVehicleFirstRegistered": "1992-11"}, 1992),
               ({"vehicleModelDate": "1991", "productionDate": "1990", "dateVehicleFirstRegistered": "1989"}, 1991)]
        for champs, annee in cas:
            a = capture(jsonld=[dict({"@type": "Vehicle"}, **champs)])
            self.assertEqual(a["annee"], annee, champs)

    def test_date_illisible(self):
        a = capture(titre="Honda Prelude 1996", jsonld=[{"@type": "Car", "productionDate": "mai"}])
        self.assertEqual(a["annee"], 1996)

    def test_photos_depuis_image(self):
        self.assertEqual(capture(jsonld=[{"@type": "Car", "image": ["a", "b", "c"]}])["photos"], 3)

    def test_photos_de_la_capture_prioritaires(self):
        self.assertEqual(capture(photos=7, jsonld=[{"@type": "Car", "image": ["a", "b", "c"]}])["photos"], 7)

    def test_image_unique_non_comptee(self):
        self.assertNotIn("photos", capture(jsonld=[{"@type": "Car", "image": "a.jpg"}]))

    def test_repli_sur_meta(self):
        a = capture(url=UK, prix_meta="7200", devise_meta="GBP")
        self.assertEqual((a["prix"], a["devise"], a["prix_eur"]), (7200.0, "GBP", 8424.0))

    def test_meta_sans_devise(self):
        a = capture(prix_meta="7200")
        self.assertEqual((a["prix"], a["devise"], a["prix_eur"]), (7200.0, "EUR", 7200.0))

    def test_jsonld_prioritaire_sur_meta(self):
        a = capture(jsonld=[self.VOITURE], prix_meta="1", devise_meta="GBP")
        self.assertEqual((a["prix"], a["devise"]), (9800.0, "EUR"))

    def test_description_tronquee(self):
        a = capture(texte="x" * 7999 + "yz" + "w" * 1000)
        self.assertEqual(len(a["description"]), 8000)
        self.assertTrue(a["description"].endswith("xy"))

    def test_description_jsonld_en_tete(self):
        a = capture(texte="texte de la page", jsonld=[{"@type": "Car", "description": "fiche vendeur"}])
        self.assertEqual(a["description"], "fiche vendeur\ntexte de la page")

    def test_titre_conserve_sans_name(self):
        self.assertEqual(capture(titre="Honda Prelude 4WS", jsonld=[{"@type": "Car"}])["titre"], "Honda Prelude 4WS")

    def test_sans_jsonld(self):
        a = capture(url=UK, titre="Honda Prelude 2.2 VTi 1997", texte="73,000 miles, £4,000, Reg: R123 ABC")
        self.assertEqual((a["pays"], a["source"], a["modele_id"], a["version"]), ("GB", "ebay.co.uk", "honda-prelude", "vtec"))
        self.assertEqual((a["annee"], a["km"], a["km_unite"], a["prix"], a["devise"], a["prix_eur"]),
                         (1997, 117482, "miles", 4000.0, "GBP", 4680.0))
        self.assertEqual((a["conduite"], a["immat"]), ("droite", "R123ABC"))

    def test_jsonld_vide_ou_nul(self):
        for valeur in ([], None):
            self.assertEqual(capture(jsonld=valeur, texte="6 500 €")["prix"], 6500.0)

    def test_capture_minimale(self):
        a = capture()
        self.assertEqual((a["url"], a["modele_id"], a["prix"], a["annee"], a["km"]), (FR, "honda-prelude", None, None, None))
        self.assertNotIn("description", a)


class Base(AvecBase):
    def annonce(self, **champs):
        a = {"url": FR, "titre": "Honda Prelude 2.2 VTi", "prix": 6900.0, "devise": "EUR", "prix_eur": 6900.0,
             "pays": "FR", "annee": 1994, "km": 168000, "modele_id": "honda-prelude", "version": "vtec"}
        a.update(champs)
        return a

    def test_insertion(self):
        aid, etat = db.enregistrer(self.con, self.annonce())
        self.assertEqual((aid, etat), (1, "nouvelle"))
        r = db.lignes(self.con)[0]
        self.assertEqual((r["id"], r["url"], r["titre"], r["prix"], r["annee"], r["km"], r["modele_id"]),
                         (1, FR, "Honda Prelude 2.2 VTi", 6900.0, 1994, 168000, "honda-prelude"))
        self.assertEqual((r["actif"], r["statut"]), (1, "nouvelle"))
        self.assertEqual(r["premiere_vue"], r["derniere_vue"])
        self.assertTrue(r["premiere_vue"])
        self.assertEqual(self.historique(), [(1, 6900.0, "EUR")])

    def test_champs_inconnus_ignores(self):
        db.enregistrer(self.con, self.annonce(inconnu="x", score=3))
        self.assertEqual(len(db.lignes(self.con)), 1)

    def test_maj_sans_changement(self):
        db.enregistrer(self.con, self.annonce())
        self.assertEqual(db.enregistrer(self.con, self.annonce()), (1, "maj"))
        self.assertEqual(self.historique(), [(1, 6900.0, "EUR")])
        self.assertEqual(len(db.lignes(self.con)), 1)

    def test_baisse_de_prix(self):
        db.enregistrer(self.con, self.annonce())
        self.assertEqual(db.enregistrer(self.con, self.annonce(prix=6400.0, prix_eur=6400.0)), (1, "baisse"))
        self.assertEqual(self.historique(), [(1, 6900.0, "EUR"), (1, 6400.0, "EUR")])
        r = db.lignes(self.con)[0]
        self.assertEqual((r["prix"], r["prix_eur"]), (6400.0, 6400.0))

    def test_hausse_de_prix(self):
        db.enregistrer(self.con, self.annonce())
        self.assertEqual(db.enregistrer(self.con, self.annonce(prix=7300.0, prix_eur=7300.0)), (1, "maj"))
        self.assertEqual(self.historique(), [(1, 6900.0, "EUR"), (1, 7300.0, "EUR")])
        self.assertEqual(db.lignes(self.con)[0]["prix"], 7300.0)

    def test_baisses_successives(self):
        db.enregistrer(self.con, self.annonce())
        db.enregistrer(self.con, self.annonce(prix=6400.0))
        self.assertEqual(db.enregistrer(self.con, self.annonce(prix=5900.0))[1], "baisse")
        self.assertEqual([h[1] for h in self.historique()], [6900.0, 6400.0, 5900.0])

    def test_valeur_vide_n_ecrase_pas(self):
        db.enregistrer(self.con, self.annonce(description="Carnet et factures", immat="R123ABC"))
        etat = db.enregistrer(self.con, {"url": FR, "titre": "", "description": None, "km": None, "prix": None,
                                         "immat": "", "annee": 1995})[1]
        self.assertEqual(etat, "maj")
        r = db.lignes(self.con)[0]
        self.assertEqual((r["titre"], r["description"], r["km"], r["prix"], r["immat"], r["annee"]),
                         ("Honda Prelude 2.2 VTi", "Carnet et factures", 168000, 6900.0, "R123ABC", 1995))
        self.assertEqual(self.historique(), [(1, 6900.0, "EUR")])

    def test_maj_reactive(self):
        db.enregistrer(self.con, self.annonce())
        self.con.execute("UPDATE annonces SET actif = 0, statut = 'suivie', notes = 'à rappeler'")
        self.con.commit()
        db.enregistrer(self.con, self.annonce())
        r = db.lignes(self.con)[0]
        self.assertEqual((r["actif"], r["statut"], r["notes"]), (1, "suivie", "à rappeler"))

    def test_unicite_par_url(self):
        a1 = db.enregistrer(self.con, self.annonce())
        a2 = db.enregistrer(self.con, self.annonce(url=UK, prix=4000.0, devise="GBP"))
        a3 = db.enregistrer(self.con, self.annonce(titre="Honda Prelude 2.2 VTi 4WS"))
        self.assertEqual((a1, a2, a3), ((1, "nouvelle"), (2, "nouvelle"), (1, "maj")))
        self.assertEqual(self.con.execute("SELECT COUNT(*) FROM annonces").fetchone()[0], 2)
        self.assertEqual(db.lignes(self.con, "id = 1")[0]["titre"], "Honda Prelude 2.2 VTi 4WS")
        self.assertEqual(self.historique(2), [(2, 4000.0, "GBP")])

    def test_lignes_avec_filtre(self):
        db.enregistrer(self.con, self.annonce())
        db.enregistrer(self.con, self.annonce(url=UK, pays="GB", prix=4000.0, devise="GBP", prix_eur=4680.0))
        db.enregistrer(self.con, self.annonce(url="https://www.ebay.fr/itm/9", modele_id="bmw-e30", prix_eur=12900.0))
        self.assertEqual(len(db.lignes(self.con)), 3)
        self.assertEqual([r["url"] for r in db.lignes(self.con, "pays = ?", ("GB",))], [UK])
        self.assertEqual([r["id"] for r in db.lignes(self.con, "modele_id = ? AND prix_eur < ? ORDER BY id", ("honda-prelude", 6000))], [2])
        self.assertEqual(db.lignes(self.con, "pays = ?", ("ES",)), [])
        self.assertIsInstance(db.lignes(self.con)[0], dict)

    def test_base_persistante(self):
        db.enregistrer(self.con, self.annonce())
        autre = db.connecter(os.path.join(self.dossier, "t.db"))
        self.addCleanup(autre.close)
        self.assertEqual([r["url"] for r in db.lignes(autre)], [FR])

    def test_verification_en_json(self):
        aid = db.enregistrer(self.con, self.annonce())[0]
        resultat = {"contrôles": 3, "dernier_km": 117482, "échecs": ["Sill corroded"]}
        alertes = [{"code": "mot-rouille", "texte": "Corrosion relevée"}]
        db.ajouter_verification(self.con, aid, "mot", resultat, alertes)
        db.ajouter_verification(self.con, aid, "histovec", {}, [])
        v = [dict(r) for r in self.con.execute("SELECT * FROM verifications ORDER BY id")]
        self.assertEqual([(x["annonce_id"], x["type"]) for x in v], [(1, "mot"), (1, "histovec")])
        self.assertEqual(json.loads(v[0]["resultat"]), resultat)
        self.assertEqual(json.loads(v[0]["alertes"]), alertes)
        self.assertIn("contrôles", v[0]["resultat"])
        self.assertEqual((json.loads(v[1]["resultat"]), json.loads(v[1]["alertes"])), ({}, []))
        self.assertTrue(v[0]["date"])


if __name__ == "__main__":
    unittest.main()
