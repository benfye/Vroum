"""Extraction : kilométrage et plaque britannique (issue #39)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import extract  # noqa: E402


class TestKm(unittest.TestCase):
    def test_annee_ou_cylindree_avant_le_km(self):
        """Un nombre voisin (année, cylindrée, modèle) n'entre pas dans le kilométrage."""
        cas = [
            ("Honda Prelude 1994 \n 168 000 km, CT OK", (168000, "km")),
            ("Honda Prelude 1994 \n 168.000 km", (168000, "km")),
            ("Honda Prelude 1994 168 000 km", (168000, "km")),
            ("Prelude 1993, 80,000 miles", (128748, "miles")),
            ("BMW 325i 1989 95 000 kms", (95000, "km")),
            ("année 1991 - 215000 km", (215000, "km")),
            ("2.2 VTEC 150 000 km", (150000, "km")),
            ("205 GTI 1.9 130 000 km", (130000, "km")),
            ("190E 2.3-16 180000km", (180000, "km")),
            ("Peugeot 205 130 000 km", (130000, "km")),
            ("Renault 5 GT Turbo 130 000 km", (130000, "km")),
            ("Renault 5 130 000 km", (130000, "km")),
            ("Civic 1.6 1995 1 250 km depuis réfection", (1250, "km")),
            ("CT OK.150000 km", (150000, "km")),
        ]
        for texte, attendu in cas:
            with self.subTest(texte=texte):
                self.assertEqual(extract.parse_km(texte), attendu)

    def test_non_regression(self):
        """Formes déjà lues avant la correction."""
        cas = [
            ("168 000 km", None, (168000, "km")),
            ("168.000 kms", None, (168000, "km")),
            ("73,000 miles", None, (117482, "miles")),
            ("only 85k miles", None, (136794, "miles")),
            ("190000 kilómetros", None, (190000, "km")),
            ("mileage: 73,000", "GB", (117482, "miles")),
            ("mileage: 73,000", "FR", (73000, "km")),
            ("kilométrage : 150 000", None, (150000, "km")),
            ("kilometerstand: 142.500", "DE", (142500, "km")),
            ("chilometraggio: 98.000", "IT", (98000, "km")),
            ("", None, (None, None)),
            (None, None, (None, None)),
        ]
        for texte, pays, attendu in cas:
            with self.subTest(texte=texte, pays=pays):
                self.assertEqual(extract.parse_km(texte, pays), attendu)

    def test_bornes(self):
        """Seuls 100 à 900 000 km sont retenus, repli compris."""
        cas = [
            ("100 km", (100, "km")),
            ("99 km", (None, None)),
            ("900000 km", (900000, "km")),
            ("900001 km", (None, None)),
            ("à 5 km de Lyon, 150 000 km", (150000, "km")),
            ("kilométrage garanti 2 ans", (None, None)),
            ("mileage 2,500,000", (None, None)),
        ]
        for texte, attendu in cas:
            with self.subTest(texte=texte):
                self.assertEqual(extract.parse_km(texte), attendu)

    def test_vitesse_ignoree(self):
        """Une vitesse en km/h n'est pas un kilométrage."""
        for texte in ("vitesse maxi 200 km/h", "roule à 130 kmh sans vibration"):
            with self.subTest(texte=texte):
                self.assertEqual(extract.parse_km(texte), (None, None))
        self.assertEqual(extract.parse_km("220 km/h, 150 000 km"), (150000, "km"))


class TestImmatUk(unittest.TestCase):
    def test_formats(self):
        """Chaque format de plaque britannique, après chaque mot-clé."""
        cas = [
            ("Reg: AB12 CDE", "AB12CDE"),               # actuel
            ("Registration AB51CDE", "AB51CDE"),
            ("Reg: H123 ABC full history", "H123ABC"),  # préfixe
            ("reg no. K7 ABC", "K7ABC"),
            ("Registration number: ABC 123A", "ABC123A"),  # suffixe
            ("number plate ABC 1X included", "ABC1X"),
            ("VRM ABC 123", "ABC123"),                  # sans date
            ("plate: 123 ABC", "123ABC"),
            ("private plate A 1", "A1"),
            ("reg AEZ 1234", "AEZ1234"),                # Irlande du Nord
            ("The reg is J55 XYZ", "J55XYZ"),
            ("reg. H123 ABC", "H123ABC"),
            ("Registration document present, reg M456 DEF", "M456DEF"),
        ]
        for texte, attendu in cas:
            with self.subTest(texte=texte):
                self.assertEqual(extract.parse_immat_uk(texte), attendu)

    def test_minuscules(self):
        """Une plaque en minuscules est rendue en majuscules sans espace."""
        cas = [("reg h123 abc", "H123ABC"), ("vrm: ab12 cde", "AB12CDE"), ("plate abc 123a", "ABC123A")]
        for texte, attendu in cas:
            with self.subTest(texte=texte):
                self.assertEqual(extract.parse_immat_uk(texte), attendu)

    def test_sans_plaque(self):
        """Aucune plaque inventée à partir de mots courants."""
        cas = [
            "First registered in 1994",
            "regularly serviced",
            "regular servicing, 2 owners",
            "replated and resprayed in 2010",
            "registration document present",
            "registration in 1994, MOT until May",
            "reg on 205 GTI wheels",
            "plate 1994 new",
            "Reg: 123456",
            "Reg: ABCDEF",
            "great registration number",
            "",
            None,
        ]
        for texte in cas:
            with self.subTest(texte=texte):
                self.assertIsNone(extract.parse_immat_uk(texte))

    def test_mot_suivant_non_avale(self):
        """Le mot qui suit la plaque n'en fait pas partie."""
        cas = [("Reg H123 and full history", "H123"), ("reg ABC 123 for sale", "ABC123"), ("Reg: AB12 CDE MOT", "AB12CDE")]
        for texte, attendu in cas:
            with self.subTest(texte=texte):
                self.assertEqual(extract.parse_immat_uk(texte), attendu)


if __name__ == "__main__":
    unittest.main()
