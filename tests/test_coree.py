"""Corée du Sud comme pays d'achat (issue #189) : wons, douane, réception à titre isolé, bateau."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import config, extract, importers, offres, rapatriement, score  # noqa: E402


def conf():
    c = config.charger_config(os.path.join(os.path.dirname(__file__), "absent.json"))
    c["statut_acheteur"] = "particulier"
    return c


FICHE = {"id": "x", "provision_eur": 2000, "cv": 9}


class TestCoree(unittest.TestCase):
    def test_prix_en_wons(self):
        self.assertEqual(extract.parse_prix("가격 1,250만원"), (12500000.0, "KRW"))
        self.assertEqual(extract.parse_prix("₩12,500,000"), (12500000.0, "KRW"))
        self.assertEqual(extract.parse_prix("£4,500"), (4500.0, "GBP"))
        self.assertEqual(extract.parse_prix("3,500만원"), (35000000.0, "KRW"))
        self.assertEqual(extract.parse_prix("1.5만원"), (15000.0, "KRW"))  # point décimal à la coréenne
        self.assertEqual(extract.parse_km("12.3만km"), (123000, "km"))

    def test_pays_depuis_url(self):
        for url in ("https://fem.encar.com/cars/detail/1", "https://www.kcar.com/bc/detail/x", "https://www.bobaedream.co.kr/x"):
            self.assertEqual(extract.pays_depuis_url(url), "KR")

    def test_mots_coreens_et_marque_page(self):
        c = conf()
        a = importers.normaliser_annonce({"url": "https://fem.encar.com/cars/detail/9", "titre": "벤츠 E-클래스 W124 E320",
                                          "description": "1994년식 · 12만km", "prix": "1,250만원"}, config.charger_fiches(c), c)
        self.assertEqual((a["pays"], a["devise"], a["prix"], a["annee"], a["km"], a["modele_id"], a["conduite"]),
                         ("KR", "KRW", 12500000.0, 1994, 120000, "mercedes-w124", "gauche"))
        self.assertEqual(a["prix_eur"], round(12500000 * c["taux_change"]["KRW"]))

    def test_collection_5_5_pourcent(self):
        c = conf()
        _, d = score.cout_rendu({"prix_eur": 6000, "pays": "KR", "annee": 1990}, FICHE, c)
        self.assertEqual(d["transport"], c["transport_eur"]["KR"])
        self.assertEqual(d["taxes_import"], round((6000 + d["transport"]) * 0.055))
        self.assertEqual(d["homologation"], c["frais_ffve_eur"])
        self.assertEqual(d["controle_technique"], c["frais_controle_technique_eur"])

    def test_moins_de_30_ans_droits_et_reception_isolee(self):
        c = conf()
        _, d = score.cout_rendu({"prix_eur": 6000, "pays": "KR", "annee": 2005}, FICHE, c)
        assiette = 6000 + d["transport"]
        self.assertEqual(d["taxes_import"], round(assiette * 0.10 + assiette * 1.10 * 0.20))
        self.assertEqual(d["homologation"], c["frais_reception_isolee_eur"])
        # Voiture fabriquée en Corée, déclaration d'origine signée : plus de droits, la TVA reste.
        _, p = score.cout_rendu({"prix_eur": 6000, "pays": "KR", "annee": 2005, "origine_preferentielle": True}, FICHE, c)
        self.assertEqual(p["taxes_import"], round(assiette * 0.20))

    def test_reception_isolee_meme_si_ffve_au_meme_prix(self):
        c = conf()
        c["frais_homologation_eur"] = c["frais_ffve_eur"]
        _, d = score.cout_rendu({"prix_eur": 6000, "pays": "KR", "annee": 2005}, FICHE, c)
        self.assertEqual(d["homologation"], c["frais_reception_isolee_eur"])

    def test_royaume_uni_inchange(self):
        c = conf()
        _, d = score.cout_rendu({"prix_eur": 6000, "pays": "GB", "annee": 2005}, FICHE, c)
        self.assertEqual(d["homologation"], c["frais_homologation_eur"])

    def test_site_chiffre_une_annonce_coreenne(self):
        c = conf()
        o = offres.evaluer({"id": "k1", "url": "https://fem.encar.com/cars/detail/1", "titre": "Mercedes E320 W124 1994",
                            "spec": "120 000 km", "prix": 9500000, "devise": "KRW", "pays": "KR"}, config.charger_fiches(c), c)
        self.assertEqual(o["pays"], "KR")
        titres = [e[0] for e in o["etapes"]]
        self.assertIn("Bateau jusqu'en Europe", titres)
        self.assertIn("Attestation FFVE", titres)
        # Tout frais compté apparaît dans les étapes.
        self.assertEqual(sum(e[2] or 0 for e in o["etapes"]), o["cout"] - o["prix_eur"])
        self.assertEqual(o["ramener"][0]["nom"], "Bateau roulier")

    def test_pays_hors_liste_toujours_ecarte(self):
        with self.assertRaises(offres.AnnonceEcartee):
            offres.valider({"id": "1", "url": "u", "titre": "t", "prix": 1, "devise": "JPY", "pays": "JP"})

    def test_ramener_par_bateau(self):
        noms = [m["nom"] for m in rapatriement.options("KR", 3700, 10000)]
        self.assertEqual(set(noms), {"Bateau roulier", "Conteneur", "Agent d'import"})


if __name__ == "__main__":
    unittest.main()
