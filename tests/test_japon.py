"""Japon comme pays d'achat (issue #193) : yens, bateau, volant à droite, enchères hors budget."""
import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import config, encheres, extract, importers, offres, score  # noqa: E402


def conf():
    c = config.charger_config(os.path.join(os.path.dirname(__file__), "absent.json"))
    c["statut_acheteur"] = "particulier"
    return c


FICHE = {"id": "x", "provision_eur": 2000, "cv": 9}


class TestJapon(unittest.TestCase):
    def test_prix_en_yens(self):
        self.assertEqual(extract.parse_prix("85万円"), (850000.0, "JPY"))
        self.assertEqual(extract.parse_prix("¥1,250,000"), (1250000.0, "JPY"))
        self.assertEqual(extract.parse_prix("730,000円"), (730000.0, "JPY"))
        self.assertEqual(extract.parse_prix("1.5万円"), (15000.0, "JPY"))
        self.assertEqual(extract.parse_prix("£4,500"), (4500.0, "GBP"))

    def test_pays_et_volant(self):
        self.assertEqual(extract.pays_depuis_url("https://www.goo-net.jp/x"), "JP")
        self.assertEqual(extract.conduite("", "JP"), "droite")

    def test_marque_page_japonais(self):
        c = conf()
        a = importers.normaliser_annonce({"url": "https://example.jp/lot/1", "titre": "Toyota Mark II JZX81 1990",
                                          "prix": "85万円"}, config.charger_fiches(c), c)
        self.assertEqual((a["pays"], a["devise"], a["prix"], a["modele_id"]), ("JP", "JPY", 850000.0, "toyota-mark-ii"))
        self.assertEqual(a["prix_eur"], round(850000 * c["taux_change"]["JPY"]))

    def test_detection_des_modeles(self):
        fiches = config.charger_fiches(conf())
        for titre, attendu in (("1990 Toyota Mark II GX81 Grande", "toyota-mark-ii"),
                               ("Toyota Mark 2 Tourer V JZX90 1994", "toyota-mark-ii"),
                               ("1987 Toyota MR2 AW11", "toyota-mr2-sw20"),
                               ("Jaguar Mark 2 3.8 1962", None)):
            f, _ = extract.detecter_modele(extract.normaliser(titre), fiches)
            self.assertEqual(f["id"] if f else None, attendu, titre)

    def test_collection_5_5_pourcent_et_bateau(self):
        c = conf()
        _, d = score.cout_rendu({"prix_eur": 5000, "pays": "JP", "annee": 1990, "conduite": "droite"}, FICHE, c)
        self.assertEqual(d["transport"], 3000)
        self.assertEqual(d["taxes_import"], round((5000 + 3000) * 0.055))
        self.assertEqual(d["homologation"], c["frais_ffve_eur"])
        self.assertEqual(d["controle_technique"], c["frais_controle_technique_eur"])

    def test_moins_de_30_ans_reception_isolee(self):
        c = conf()
        _, d = score.cout_rendu({"prix_eur": 5000, "pays": "JP", "annee": 1999}, FICHE, c)
        assiette = 5000 + d["transport"]
        self.assertEqual(d["taxes_import"], round(assiette * 0.10 + assiette * 1.10 * 0.20))
        self.assertEqual(d["homologation"], c["frais_reception_isolee_eur"])
        self.assertIn("accord UE-Japon", d["note_taxes"])

    def test_site_chiffre_une_annonce_japonaise(self):
        c = conf()
        o = offres.evaluer({"id": "j1", "url": "https://example.jp/lot/2", "titre": "Toyota Celica ST162 1988",
                            "spec": "98 000 km", "prix": 700000, "devise": "JPY", "pays": "JP"}, config.charger_fiches(c), c)
        self.assertEqual((o["pays"], o["volant"]), ("JP", "droite"))
        titres = [e[0] for e in o["etapes"]]
        for t in ("Enchérir par un exportateur", "Bateau jusqu'en Europe", "Adapter au volant à droite", "Attestation FFVE"):
            self.assertIn(t, titres)
        self.assertEqual(sum(e[2] or 0 for e in o["etapes"]), o["cout"] - o["prix_eur"])
        self.assertEqual(o["ramener"][0]["nom"], "Bateau roulier")

    def test_encheres_hors_budget(self):
        c = conf()
        fiches = config.charger_fiches(c)
        lot = {"id": "U1", "url": "https://example.jp/uss/1", "titre": "Toyota Supra RZ JZA80 1994", "annee": 1994,
               "devise": "JPY", "pays": "JP", "date": "2027-01-15", "estimation": [5000000, 6000000], "enchere": None}
        hors = []
        lots, ecartes = encheres.evaluer_tous([lot], fiches, c, 9000, date(2026, 12, 12), hors_budget=hors)
        self.assertEqual((len(lots), len(ecartes), len(hors)), (0, 0, 1))
        self.assertEqual(hors[0]["pays"], "JP")
        # Sans liste hors budget : écarté comme avant.
        lots, ecartes = encheres.evaluer_tous([lot], fiches, c, 9000, date(2026, 12, 12))
        self.assertEqual((len(lots), len(ecartes)), (0, 1))


if __name__ == "__main__":
    unittest.main()
