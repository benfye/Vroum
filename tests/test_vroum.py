import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import glob
from datetime import date

from vroum_lib import db, espagne, extract, mot, score, signaux  # noqa: E402
from vroum_lib.config import DEFAUT, charger_fiches  # noqa: E402
from vroum_lib.importers import depuis_capture, garder, normaliser_annonce  # noqa: E402

FICHES = charger_fiches()
CONF = json.loads(json.dumps(DEFAUT))


class Extraction(unittest.TestCase):
    def test_km(self):
        self.assertEqual(extract.parse_km("168 000 km")[0], 168000)
        self.assertEqual(extract.parse_km("168.000 kms")[0], 168000)
        self.assertEqual(extract.parse_km("73,000 miles")[0], 117482)
        self.assertEqual(extract.parse_km("only 85k miles")[0], 136794)
        self.assertEqual(extract.parse_km("190000 kilómetros")[0], 190000)

    def test_annee_prix(self):
        self.assertEqual(extract.parse_annee("Mise en circulation : 03/1991"), 1991)
        self.assertEqual(extract.parse_prix("Prix : 6 900 €"), (6900.0, "EUR"))
        self.assertEqual(extract.parse_prix("£3,950 ono"), (3950.0, "GBP"))

    def test_modeles(self):
        cas = {"Honda Prelude 2.2 VTi 4WS": ("honda-prelude", "vtec"), "Mercedes-Benz 190E 2.5-16": ("mercedes-190", "16v"),
               "BMW 325i E30 cabriolet": ("bmw-e30", "325i"), "Mazda Eunos Roadster": ("mazda-mx5-na", None),
               "Peugeot 205 GTI 1.9": ("peugeot-205-gti", "1.9"), "Renault Clio Williams": ("renault-clio-sport", "williams"),
               "Mercedes E 320 W124 coupé": ("mercedes-w124", "coupe-cabrio"), "Peugeot 205 Junior": (None, None)}
        for titre, (mid, ver) in cas.items():
            f, v = extract.detecter_modele(titre, FICHES)
            self.assertEqual(f["id"] if f else None, mid, titre)
            self.assertEqual(v["cle"] if v else None, ver, titre)

    def test_pieces_exclues(self):
        a = normaliser_annonce({"url": "https://www.ebay.fr/itm/1", "titre": "Phare avant Honda Prelude 1994", "prix": 2000}, FICHES, CONF)
        self.assertFalse(garder(a, CONF)[0])


class Signaux(unittest.TestCase):
    def codes(self, desc, **kw):
        a = {"titre": "Honda Prelude", "description": desc, "annee": 1994, "km": 150000, **kw}
        return {x["code"] for x in signaux.analyser(a)[0]}

    def test_negation(self):
        self.assertNotIn("rouille", self.codes("Aucune rouille, jamais accidentée, pas de rouille"))
        self.assertIn("rouille", self.codes("Un peu de rouille sur les arches"))
        self.assertNotIn("accident", self.codes("no accidents, never crashed"))

    def test_arnaques(self):
        self.assertIn("vendeur-absent", self.codes("Je suis actuellement à l'étranger, livraison par transporteur"))
        self.assertIn("paiement-douteux", self.codes("Paiement par mandat cash uniquement"))
        self.assertIn("epave-ou-categorie", self.codes("Cat S repaired, drives fine"))
        self.assertIn("sans-papiers", self.codes("Export only, no V5"))
        self.assertNotIn("gage-opposition", self.codes("Véhicule non gagé, CT ok"))

    def test_prix_irreel(self):
        a = {"titre": "Honda Prelude", "description": "x" * 200, "annee": 1994, "km": 150000, "prix_eur": 3200}
        codes = {x["code"] for x in signaux.analyser(a, None, 8000)[0]}
        self.assertIn("prix-tres-bas", codes)


class MOT(unittest.TestCase):
    def test_compteur_recule(self):
        data = {"make": "HONDA", "motTests": [
            {"completedDate": "2019-05-01", "testResult": "PASSED", "odometerValue": "90000", "odometerUnit": "MI", "odometerResultType": "READ"},
            {"completedDate": "2021-05-01", "testResult": "PASSED", "odometerValue": "62000", "odometerUnit": "MI", "odometerResultType": "READ",
             "defects": [{"text": "Sill corroded", "type": "ADVISORY"}]},
            {"completedDate": "2022-05-01", "testResult": "FAILED", "odometerValue": "63000", "odometerUnit": "MI", "odometerResultType": "READ",
             "defects": [{"text": "Excessively corroded sill", "type": "MAJOR"}]}]}
        res, alertes = mot.analyser_historique(data, {"km": 80000})
        codes = {x["code"] for x in alertes}
        self.assertIn("mot-km-recule", codes)
        self.assertIn("mot-rouille", codes)
        self.assertIn("mot-km-annonce", codes)


class Chaine(unittest.TestCase):
    def test_capture_et_score(self):
        conf = dict(CONF, base=os.path.join(tempfile.mkdtemp(), "t.db"))
        con = db.connecter(conf["base"])
        capture = {"url": "https://www.leboncoin.fr/ad/voitures/1", "titre": "Annonce", "texte": "Bel état, factures. " * 10,
                   "jsonld": [json.dumps({"@type": "Car", "name": "Honda Prelude 2.2 VTEC", "vehicleModelDate": "1994",
                                          "mileageFromOdometer": {"value": "150000", "unitCode": "KMT"},
                                          "offers": {"price": "6500", "priceCurrency": "EUR"}})]}
        a = depuis_capture(capture, FICHES, conf)
        self.assertEqual((a["modele_id"], a["annee"], a["km"], a["prix_eur"], a["pays"]), ("honda-prelude", 1994, 150000, 6500, "FR"))
        db.enregistrer(con, a)
        uk = normaliser_annonce({"url": "https://www.ebay.co.uk/itm/2", "titre": "1993 Honda Prelude 2.2 VTEC", "prix": 5000,
                                 "description": "1993, 80,000 miles, full service history " * 5}, FICHES, conf)
        self.assertEqual((uk["devise"], uk["conduite"]), ("GBP", "droite"))
        db.enregistrer(con, uk)
        score.evaluer_tout(con, FICHES, conf)
        r = db.lignes(con, "url=?", (uk["url"],))[0]
        detail = json.loads(r["detail_cout"])
        self.assertIn("5,5", detail["note_taxes"])  # plus de 30 ans en 2026 : régime collection
        self.assertEqual(detail["adaptation_conduite_droite"], 300)


class Espagne(unittest.TestCase):
    def test_fiches(self):
        """Une page de test par site : prix comptant, année, km, conduite, modèle, lieu, vendeur."""
        chemins = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "es", "*.json")))
        self.assertGreaterEqual(len(chemins), 8)
        for chemin in chemins:
            with open(chemin, encoding="utf-8") as f:
                cas = json.load(f)
            nom, attendu = os.path.basename(chemin), cas["attendu"]
            a = depuis_capture(cas["capture"], FICHES, CONF)
            self.assertEqual(a["pays"], "ES", nom)
            if attendu.get("refusee"):
                self.assertFalse(garder(a, CONF)[0], nom)
                continue
            self.assertTrue(garder(a, CONF)[0], nom)
            self.assertEqual(a["devise"], "EUR", nom)
            for champ in ("prix", "annee", "km", "conduite", "modele_id", "localisation", "vendeur_type"):
                self.assertEqual(a.get(champ), attendu[champ], f"{nom} : {champ}")
            self.assertEqual(espagne.zone_transport(a.get("localisation")), attendu["zone"], nom)

    def test_coches_com_garde_identifiant(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "es", "coches.com.json"), encoding="utf-8") as f:
            a = depuis_capture(json.load(f)["capture"], FICHES, CONF)
        self.assertIn("?id=3K7LiBkoqT8I", a["url"])

    def test_type_page(self):
        cas = {"https://www.coches.net/bmw-325i-1989-en-barcelona-61234567-covo.aspx": "fiche",
               "https://www.coches.net/bmw/serie-3/segunda-mano/barcelona/": "liste",
               "https://www.milanuncios.com/coches-de-segunda-mano/bmw-635-csi.htm": "liste",
               "https://www.milanuncios.com/porsche-de-segunda-mano/porsche-911-carrera-596857883.htm": "fiche",
               "https://es.wallapop.com/item/bmw-530d-xdrive-1329775021": "fiche",
               "https://es.wallapop.com/coches-segunda-mano/bmw-e92": "liste",
               "https://www.autoscout24.es/lst/bmw/m3/ve_e30": "liste",
               "https://www.coches.com/coches-segunda-mano/audi-a4-en-ourense.htm": "liste",
               "https://www.autocasion.com/coches-segunda-mano/bmw-serie-1-ocasion/116d-8-ref20399160": "fiche",
               "https://www.motor.es/segunda-mano/bmw/serie-4": "liste",
               "https://www.coches.net/clasicos/": "liste",
               "https://www.milanuncios.com/coches-clasicos/": "liste",
               "https://www.coches.net.evil.fr/x-61234567-covo.aspx": None,
               "https://www.leboncoin.fr/ad/voitures/1": None}
        for url, attendu in cas.items():
            self.assertEqual(espagne.type_page(url), attendu, url)

    def test_prix_comptant(self):
        t = extract.normaliser
        cas = {"Financiado 19.790 € Contado 21.990 €": (21990, True),
               "Precio de venta nuevo* 32.800 € Resérvalo por 99€ 6000 €": (6000, False),
               "Antes 45.490 € ahora € 17.900": (17900, False),
               "por 6.000 EUR en Torrent": (6000, False),
               "Reserva online por 300 €\nPrecio 9.000 €": (9000, False),
               "Gastados 3.000 € en facturas. Lo vendo por 7.500 €": (7500, False),
               "9.900 € financiado\n10.900 €": (10900, False),
               "24.500 € Financiado 22.900 €": (24500, False),
               "7.500,00 €": (7500, False),
               "Cuota de 199 €/mes. Precio 12.500€": (12500, False),
               "Lo vendo por 3.500 euros negociables": (3500, False),
               "Precio: 5.000": (5000, False),
               "Motor 2.500 cc, 170 cv, 180.000 km": (None, False)}
        for texte, attendu in cas.items():
            self.assertEqual(espagne.lire_prix(t(texte)), attendu, texte)

    def test_contado_prime_sur_donnees_cachees(self):
        capture = {"url": "https://www.coches.net/honda-prelude-22-vtec-1994-en-madrid-61000001-covo.aspx", "titre": "Honda Prelude 2.2 VTEC",
                   "texte": "Honda Prelude 2.2 VTEC\nPrecio al contado 10.900 €\nFinanciado 9.900 €\nAño 1994\nKilómetros 150.000 km",
                   "jsonld": [json.dumps({"@type": "Car", "name": "Honda Prelude 2.2 VTEC", "offers": {"price": "9900", "priceCurrency": "EUR"}})]}
        self.assertEqual(depuis_capture(capture, FICHES, CONF)["prix"], 10900)
        capture["texte"] = "Honda Prelude 2.2 VTEC\nAño 1994\nKilómetros 150.000 km"
        capture["jsonld"] = [json.dumps({"@type": "Car", "name": "Honda Prelude 2.2 VTEC", "offers": {"price": "10.900", "priceCurrency": "EUR"}})]
        self.assertEqual(depuis_capture(capture, FICHES, CONF)["prix"], 10900)

    def test_annee_km_texte_libre(self):
        t = extract.normaliser
        annees = {"Publicado el 03/2005. Honda Prelude 1994": 1994, "Taller desde 1990. Prelude de 1996": 1996,
                  "Prelude del 94 en buen estado": 1994, "ITV hasta 2027, coche de 1991": 1991}
        for texte, attendu in annees.items():
            self.assertEqual(espagne.lire_annee(t(texte)), attendu, texte)
        kms = {"Distribución cambiada a los 150.000 km. Tiene 172.000 km": 172000, "Motor nuevo con 20.000 km. 285.000 km de carrocería": 285000,
               "180mil km": 180000, "180 mil km": 180000, "km reales 200.000": 200000, "185 000 km": 185000, "85.000 millas": 136794,
               "1995 259.000 km Gasolina": 259000, "Garantía de 20.000 km. Marca 90.000 km": 90000}
        for texte, attendu in kms.items():
            self.assertEqual(espagne.lire_km(t(texte)), attendu, texte)

    def test_alertes_espagne(self):
        def codes(desc, **kw):
            return {x["code"] for x in espagne.alertes({"titre": "Honda Prelude", "description": desc, **kw})}
        self.assertIn("es-precinto", codes("Coche precintado por Hacienda"))
        self.assertIn("es-pour-pieces", codes("Solo para despiece"))
        self.assertIn("es-km-non-reels", codes("Los km no son reales, marcador parado"))
        self.assertIn("es-baja", codes("Está dado de baja temporal"))
        self.assertIn("es-importee", codes("Importado de Alemania en 2015"))
        self.assertIn("es-historico", codes("Con matrícula histórica"))
        self.assertIn("es-prix-ambigu", codes("9.900 €\n9.000 €"))
        self.assertIn("es-ceuta-melilla", codes("", localisation="Melilla"))
        self.assertEqual(codes("Coche en buen estado, 6.000 €"), {"es-informe-dgt"})
        self.assertNotIn("es-precinto", codes("Sin precinto ni embargo"))

    def test_itv(self):
        t = extract.normaliser
        self.assertEqual(espagne.lire_itv(t("ITV en vigor hasta octubre de 2027")), {"etat": "valide", "echeance": (2027, 10)})
        self.assertEqual(espagne.lire_itv(t("ITV hasta 05/2027")), {"etat": "valide", "echeance": (2027, 5)})
        self.assertEqual(espagne.lire_itv(t("Se vende sin ITV"))["etat"], "absente")
        self.assertEqual(espagne.lire_itv(t("ITV recién pasada"))["etat"], "recente")
        self.assertIsNone(espagne.lire_itv(t("Coche en buen estado")))
        for texte in ("no tiene la itv pasada", "le falta pasar la itv", "ITV vencida"):
            self.assertEqual(espagne.lire_itv(t(texte))["etat"], "absente", texte)
        self.assertEqual(espagne.lire_itv(t("Próxima ITV: 09/2027"))["echeance"], (2027, 9))
        self.assertEqual(espagne.lire_itv(t("ITV hasta 12/26"))["echeance"], (2026, 12))

    def test_zones(self):
        cas = {"Barcelona": "nord-est", "Marbella (Málaga)": "sud", "ES-46183 l' Eliana": "nord-est", "Bilbao": "nord", "Madrid": "centre",
               "Vigo": "nord-ouest", "Palma de Mallorca": "baleares", "Las Palmas": "canaries", "Torrent": "nord-est", "Palma": "baleares", "Jerez": "sud",
               "28001 Madrid": "centre", "Getafe": "centre", "Bretagne": None, "": None}
        for lieu, zone in cas.items():
            self.assertEqual(espagne.zone_transport(lieu), zone, lieu)

    def test_couts(self):
        jour = date(2026, 12, 10)
        base = {"titre": "BMW 325i E30", "prix_eur": 20000, "annee": 1990}
        # ITV jusqu'en octobre 2027 : passée en octobre 2026, moins de 6 mois, reconnue en France
        d = espagne.couts(dict(base, localisation="Barcelona", description="ITV hasta octubre de 2027"), CONF, 900, jour)
        self.assertEqual((d["transport"], d["demarches_espagne"]), (775, 9))
        self.assertNotIn("controle_technique", d)
        # ITV jusqu'en mars 2027 : passée en mars 2026, trop ancienne
        d = espagne.couts(dict(base, localisation="Sevilla", description="ITV hasta marzo de 2027"), CONF, 900, jour)
        self.assertEqual((d["transport"], d["controle_technique"]), (1075, 80))
        # province inconnue : forfait Espagne ; Canaries : TVA à l'importation
        d = espagne.couts(dict(base, localisation="Villanueva", description=""), CONF, 900, jour)
        self.assertEqual((d["transport"], d["controle_technique"]), (900, 80))
        # matrícula histórica : l'ITV n'est plus annuelle, on ne déduit pas son âge de l'échéance
        d = espagne.couts(dict(base, localisation="Barcelona", description="Matrícula histórica, ITV hasta octubre de 2027"), CONF, 900, jour)
        self.assertEqual(d["controle_technique"], 80)
        # Ceuta et Melilla : forfait et message dédié, pas celui d'une zone inconnue
        d = espagne.couts(dict(base, localisation="Melilla", description=""), CONF, 900, jour)
        self.assertIn("Melilla", d["note_transport"])
        d = espagne.couts(dict(base, localisation="Las Palmas", description=""), CONF, 900, jour)
        self.assertEqual(d["taxes_import"], round((20000 + 2475) * 0.20))

    def test_cout_rendu_espagne(self):
        a = {"prix_eur": 20000, "pays": "ES", "annee": 1990, "conduite": "gauche", "localisation": "Madrid", "titre": "BMW 325i", "description": "", "_alertes": []}
        total, detail = score.cout_rendu(a, None, CONF)
        self.assertEqual(detail["transport"], 875)
        self.assertNotIn("taxes_import", detail)
        self.assertEqual(total, 20000 + 875 + 9 + 80 + 350 + 75 + 2000)
        # hors Espagne, rien ne change
        _, fr = score.cout_rendu(dict(a, pays="FR"), None, CONF)
        self.assertNotIn("demarches_espagne", fr)


if __name__ == "__main__":
    unittest.main()
