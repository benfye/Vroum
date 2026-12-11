import os
import sys
import unittest
from datetime import date
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vroum_lib import signaux  # noqa: E402

AUJOURDHUI = date(2026, 6, 15)
LONGUE = "Voiture saine et bien entretenue, visible sur rendez-vous le week-end. " * 3

# code -> phrases d'annonce (FR, EN, ES) qui doivent déclencher la règle
PHRASES_REGLES = {
    "paiement-douteux": [
        "Paiement par mandat cash ou Western Union uniquement",
        "Un acompte avant la visite est demandé pour réserver",
        "A deposit before viewing is required to hold the car",
        "Payment by Bitcoin or MoneyGram accepted",
        "Se requiere pago por adelantado para reservar",
        "Pido una señal antes de ver el coche",
    ],
    "vendeur-absent": [
        "Je suis à l'étranger pour raisons professionnelles",
        "Militaire en mission, la voiture est stockée chez un transporteur",
        "I am currently abroad, the car is stored with a shipping company",
        "We will ship the car to you once the escrow payment clears",
        "Estoy en el extranjero por trabajo, envío del coche incluido",
        "Estoy fuera de España hasta final de año",
    ],
    "contact-hors-site": [
        "Contactez-moi uniquement par mail, je ne réponds pas au téléphone",
        "WhatsApp uniquement",
        "Please reply only by email",
        "Email only please",
        "Contactar solo por WhatsApp",
        "Solo WhatsApp",
    ],
    "epave-ou-categorie": [
        "Véhicule classé VGA suite à un sinistre",
        "Vendue comme épave",
        "Cat N recorded in 2015, professionally repaired",
        "Insurance write off, salvage title",
        "Coche de siniestro total",
        "Vehículo siniestrado, con baja definitiva",
    ],
    "sans-papiers": [
        "Vendue sans carte grise",
        "Carte grise perdue, duplicata à demander",
        "No V5, sold with bill of sale",
        "No logbook, export only",
        "Se vende sin papeles",
        "Documentación pendiente de tramitar",
    ],
    "gage-opposition": [
        "Un gage est inscrit sur le véhicule",
        "Opposition au transfert du certificat en cours de levée",
        "There is outstanding finance on the car",
        "El coche tiene un embargo",
        "Tiene reserva de dominio a favor de la financiera",
    ],
    "km-non-garanti": [
        "Kilométrage non garanti",
        "Compteur changé à 120 000 km",
        "TMU, speedo replaced by previous owner",
        "Mileage not warranted",
        "True mileage unknown",
        "Kilometraje no garantizado",
        "Cuentakilómetros cambiado",
    ],
    "non-roulante": [
        "Ne démarre plus depuis deux ans",
        "Voiture non roulante, moteur HS",
        "Vendue pour pièces ou à restaurer",
        "Sold as spares or repairs",
        "Non runner, ideal project car",
        "Needs restoration",
        "No arranca, se vende para piezas",
        "Motor roto, ideal para restaurar",
    ],
    "joint-culasse": [
        "Joint de culasse à prévoir",
        "Tendance à la surchauffe en ville",
        "Head gasket has gone",
        "Tends to overheat in traffic",
        "Junta de culata quemada",
        "Se calienta en ciudad",
    ],
    "rouille": [
        "Un peu de rouille sur les bas de caisse",
        "Corrosion perforante sur le plancher",
        "Some rust on the rear arches",
        "Rusty sills, will need welding",
        "Algo de óxido en los pasos de rueda",
        "Oxidación en los bajos",
    ],
    "accident": [
        "Accident léger à l'avant en 2018",
        "Petit choc à l'arrière",
        "Light crash damage to the front wing",
        "Damaged rear bumper",
        "Tuvo un accidente leve en 2019",
        "Golpe en la aleta trasera",
    ],
    "modifiee": [
        "Voiture préparée pour la piste, rabaissée",
        "Swap moteur H22 et kit turbo",
        "Heavily modified track car",
        "Replica Type R bodykit",
        "Coche preparado para circuito",
        "Tuneado, con suspensión modificada",
    ],
    "ct-defavorable": [
        "CT défavorable pour freinage",
        "Contrôle technique à refaire",
        "Contre-visite à passer avant fin du mois",
        "No MOT, will need trailering",
        "MOT expired last month",
        "Sin ITV",
        "ITV caducada desde 2023",
    ],
    "urgence": [
        "Urgent, cause départ à l'étranger",
        "Vente cause déménagement",
        "Must go this week, quick sale wanted",
        "Urge vender por traslado",
        "Necesito vender esta semana",
    ],
    "boite-auto": [
        "Boîte automatique 4 rapports",
        "Boite auto",
        "Automatic gearbox, shifts smoothly",
        "2.0 automatic, two keys",
        "Cambio automático",
    ],
    # --- Signaux tirés du crible des 26 annonces réelles du 10/12/2026 (coffre/resultats/risques/)
    "replique": [
        "Mercedes 190E Evolution II Replica",
        "205 look GTI, base XS",
        "Réplique de Clio Williams",
        "M3 tribute built on a 325i",
    ],
    "soudures": [
        "My mechanic says welding repairs will be needed before the next MOT",
        "Needs some welding to the sills",
        "Some areas of rust and rot that need attention",
        "Soudures à prévoir sur les bas de caisse",
        "Plancher percé côté conducteur",
        "Necesita soldadura en los bajos",
    ],
    "vendeur-non-titulaire": [
        "The registered owner is my aunt",
        "The V5 is not in my name",
        "Selling on behalf of a friend",
        "Je vends pour le compte d'un ami",
        "La carte grise est au nom de mon père",
    ],
    "import-japon": [
        "Mazda Eunos Roadster V-Special",
        "Imported from Japan in 2003",
        "Japanese import, UK registered",
        "JDM spec with air conditioning",
        "Importée du Japon en 2016",
        "190e 2.6 RHD - Ex Japan",
    ],
    "compteur-en-panne": [
        "The trip counter is inoperative",
        "Odometer stopped working last year",
        "Compteur en panne depuis 2020",
    ],
    "immobilisation": [
        "Stored for nearly 10 years in a garage",
        "The car was parked for a long time before I bought it",
        "Will require recommissioning before regular use",
        "Sortie de grange",
        "Remise en route à prévoir",
        "Lleva 5 años parado",
    ],
    "vendu-en-letat": [
        "Sold as seen",
        "No guarantee of any kind",
        "Vendue en l'état",
        "Se vende tal cual",
    ],
    "defaut-declare": [
        "The ABS warning light has recently illuminated",
        "Engine light is on",
        "Voyant ABS allumé",
        "Knocking from the front suspension over bumps",
    ],
    "mot-dispense": [
        "MOT exempt",
        "Tax and MOT excempt",
        "No MOT required due to age",
    ],
    "peinture-recente": [
        "Full respray in 2025",
        "Resprayed about a year ago",
        "Repeinte entièrement l'an dernier",
        "Peinture refaite",
    ],
    "km-affiche": [
        "Showing 166,000 miles",
        "75,061 km shown",
        "Indicated mileage only",
        "Kilométrage affiché",
    ],
}

BLOQUANTES = {
    "paiement-douteux": 60,
    "vendeur-absent": 55,
    "epave-ou-categorie": 60,
    "sans-papiers": 50,
}

# code -> (bonus, phrases)
PHRASES_POINTS_FORTS = {
    "historique": (12, [
        "Carnet d'entretien à jour",
        "Toutes les factures depuis 1998",
        "Historique complet",
        "Full service history",
        "FSH, last serviced in March",
        "Libro de mantenimiento sellado",
        "Todas las facturas disponibles",
    ]),
    "premiere-main": (8, [
        "Première main",
        "Véhicule de 1ère main",
        "Un seul propriétaire depuis l'origine",
        "One owner from new",
        "Single owner car",
        "Único dueño",
        "De primera mano",
    ]),
    "origine": (8, [
        "Peinture d'origine",
        "Entièrement dans son état d'origine",
        "Original paint throughout",
        "Kept in original condition",
        "Totalmente original",
        "Conserva su estado original",
    ]),
    "ct-ok": (5, [
        "CT OK de moins de 6 mois",
        "Contrôle technique vierge",
        "Long MOT",
        "MOT until March 2027",
        "Sold with 12 months MOT",
        "ITV pasada en mayo",
        "ITV al día",
    ]),
    "collection": (4, [
        "Carte grise collection",
        "Attestation FFVE fournie",
        "Registered as a historic vehicle, tax exempt",
        "Matriculado como vehículo histórico",
    ]),
}


class Base(unittest.TestCase):
    """Fige la date du jour et fournit une annonce sans alerte par défaut."""

    def setUp(self):
        faux = mock.patch("vroum_lib.signaux.date").start()
        faux.today.return_value = AUJOURDHUI
        self.addCleanup(mock.patch.stopall)

    def annonce(self, desc=LONGUE, **kw):
        return {"titre": "Honda Prelude 2.2 VTEC", "description": desc, "annee": 1994, "km": 151300, **kw}

    def analyser(self, desc=LONGUE, fiche=None, valeur=None, confiance_forte=True, **kw):
        return signaux.analyser(self.annonce(desc, **kw), fiche, valeur, confiance_forte)

    def alertes(self, desc=LONGUE, **kw):
        return {x["code"]: x for x in self.analyser(desc, **kw)[0]}

    def forts(self, desc=LONGUE, **kw):
        return {x["code"]: x for x in self.analyser(desc, **kw)[1]}


class Regles(Base):
    def test_table_complete(self):
        """Chaque règle et chaque point fort a ses phrases."""
        self.assertEqual(set(PHRASES_REGLES), {r[0] for r in signaux.REGLES})
        self.assertEqual(set(PHRASES_POINTS_FORTS), {p[0] for p in signaux.POINTS_FORTS})

    def test_declenchement(self):
        for code, phrases in PHRASES_REGLES.items():
            for phrase in phrases:
                with self.subTest(code=code, phrase=phrase):
                    self.assertIn(code, self.alertes(phrase))

    def test_bloquantes(self):
        for code, poids in BLOQUANTES.items():
            with self.subTest(code=code):
                a = self.alertes(PHRASES_REGLES[code][0])[code]
                self.assertEqual((a["gravite"], a["poids"]), ("bloquant", poids))
                self.assertTrue(a["message"])

    def test_seules_bloquantes(self):
        """Aucune autre règle textuelle n'est bloquante."""
        bloquantes = {r[0] for r in signaux.REGLES if r[1] == "bloquant"}
        self.assertEqual(bloquantes, set(BLOQUANTES))

    def test_titre_analyse(self):
        a = self.annonce()
        a["titre"] = "Honda Prelude Cat S"
        codes = {x["code"] for x in signaux.analyser(a)[0]}
        self.assertIn("epave-ou-categorie", codes)

    def test_accents_et_casse(self):
        self.assertIn("epave-ou-categorie", self.alertes("VENDUE COMME ÉPAVE"))
        self.assertIn("ct-defavorable", self.alertes("Contrôle  technique\ndéfavorable"))

    def test_champs_absents(self):
        alertes, forts = signaux.analyser({})
        self.assertEqual({x["code"] for x in alertes}, {"km-absent", "annee-absente", "annonce-courte"})
        self.assertEqual(forts, [])


class PointsForts(Base):
    def test_declenchement(self):
        for code, (bonus, phrases) in PHRASES_POINTS_FORTS.items():
            for phrase in phrases:
                with self.subTest(code=code, phrase=phrase):
                    forts = self.forts(phrase)
                    self.assertIn(code, forts)
                    self.assertEqual(forts[code]["bonus"], bonus)
                    self.assertTrue(forts[code]["message"])

    def test_nies(self):
        cas = [
            ("historique", "Vendue sans carnet ni factures"),
            ("historique", "No service history"),
            ("premiere-main", "Pas une première main"),
            ("origine", "Moteur pas d'origine"),
            ("ct-ok", "Vendue sans CT OK"),
            ("collection", "Pas de carte grise collection"),
        ]
        for code, phrase in cas:
            with self.subTest(phrase=phrase):
                self.assertNotIn(code, self.forts(phrase))

    def test_aucun(self):
        self.assertEqual(self.forts(LONGUE), {})


class Negations(Base):
    def test_signal_nie(self):
        cas = [
            ("rouille", "Aucune rouille"),
            ("rouille", "Carrosserie sans aucun point de rouille"),
            ("rouille", "No rust anywhere"),
            ("rouille", "Zero rust"),
            ("rouille", "Sin óxido"),
            ("accident", "Never crashed"),
            ("accident", "Sans accident"),
            ("accident", "Jamais accidentée"),
            ("accident", "No ha tenido ningún accidente"),
            ("accident", "Nunca accidentado"),
            ("gage-opposition", "Véhicule non gagé"),
            ("gage-opposition", "Certificat de non gage fourni"),
            ("gage-opposition", "Pas de gage ni d'opposition"),
            ("modifiee", "Never modified"),
            ("modifiee", "Jamais modifiée"),
            ("joint-culasse", "Never overheats"),
            ("non-roulante", "Pas à restaurer"),
            ("paiement-douteux", "Pas d'acompte avant la visite"),
        ]
        for code, phrase in cas:
            with self.subTest(phrase=phrase):
                self.assertNotIn(code, self.alertes(phrase))

    def test_negation_lointaine(self):
        cas = [
            ("rouille", "Aucun frais à prévoir sur cette voiture, sauf rouille sur les ailes"),
            ("rouille", "No expense spared on this car over the years but rust on arches"),
            ("accident", "Sin gastos pendientes en este coche, salvo un golpe en la puerta"),
        ]
        for code, phrase in cas:
            with self.subTest(phrase=phrase):
                self.assertIn(code, self.alertes(phrase))

    def test_negation_phrase_precedente(self):
        cas = [
            ("rouille", "Aucun frais à prévoir. Rouille sur les ailes"),
            ("rouille", "No issues! Rust on the sills"),
            ("accident", "Sin problemas; golpe en la aleta"),
            ("epave-ou-categorie", "Pas de frais ? Épave vendue en l'état"),
        ]
        for code, phrase in cas:
            with self.subTest(phrase=phrase):
                self.assertIn(code, self.alertes(phrase))

    def test_une_occurrence_non_niee_suffit(self):
        self.assertIn("rouille", self.alertes("Pas de rouille sur les ailes. Rouille sur le plancher"))


class AnnoncesHonnetes(Base):
    COMPLET = dict(prix_eur=7500, photos=12, vendeur_note=99.5, valeur=8000)

    def test_sans_alerte(self):
        cas = [
            "Honda Prelude 2.2 VTEC de 1994, deuxième main, entretien suivi chez Honda. "
            "Sans accident, aucune rouille, non gagée. Distribution faite à 140 000 km, pneus récents. "
            "Intérieur propre, tout fonctionne. Visible sur rendez-vous, essai possible.",
            "1994 Honda Prelude 2.2 VTEC manual, two keys, lots of paperwork. No rust, never crashed, "
            "no outstanding finance. Cambelt done recently, drives superbly. Viewing welcome any evening, "
            "cash or bank transfer on collection.",
            "Honda Prelude 2.2 VTEC de 1994, siempre en garaje, mantenimiento en taller oficial. "
            "Sin óxido, nunca accidentado, sin cargas. Correa cambiada hace poco, ruedas nuevas. "
            "Se puede ver y probar sin compromiso cualquier tarde.",
        ]
        for desc in cas:
            with self.subTest(desc=desc[:40]):
                alertes, _ = self.analyser(desc, **self.COMPLET)
                self.assertEqual([x["code"] for x in alertes], [])

    def test_boite_auto_sans_poids(self):
        a = self.alertes("2.3 automatic, lovely condition")["boite-auto"]
        self.assertEqual((a["gravite"], a["poids"]), ("faible", 0))

    def test_original_seul(self):
        """« original » sans précision ne donne ni alerte ni point fort."""
        alertes, forts = self.analyser("All original, lovely car. " * 8, **self.COMPLET)
        self.assertEqual((alertes, forts), ([], []))

    def test_mots_voisins(self):
        cas = [
            ("accident", "Pare-chocs repeints"),
            ("rouille", "I trust this car completely"),
            ("epave-ou-categorie", "New cat converter fitted"),
            ("gage-opposition", "Je m'engage à fournir le CT"),
            ("modifiee", "Swapped the tyres last year"),
            ("km-non-garanti", "Kilométrage garanti par factures"),
            ("ct-defavorable", "MOT exempt"),
        ]
        for code, phrase in cas:
            with self.subTest(phrase=phrase):
                self.assertNotIn(code, self.alertes(phrase))


class Prix(Base):
    def prix(self, prix, valeur, forte=True):
        alertes = self.alertes(prix_eur=prix, valeur=valeur, confiance_forte=forte)
        return {c: (a["gravite"], a["poids"]) for c, a in alertes.items() if c.startswith("prix-")}

    def test_confiance_forte(self):
        cas = [
            (1000, {"prix-irreel": ("bloquant", 60)}),
            (2999, {"prix-irreel": ("bloquant", 60)}),
            (3000, {"prix-tres-bas": ("fort", 35)}),
            (4999, {"prix-tres-bas": ("fort", 35)}),
            (5000, {}),
            (12000, {}),
        ]
        for prix, attendu in cas:
            with self.subTest(prix=prix):
                self.assertEqual(self.prix(prix, 10000), attendu)

    def test_confiance_faible(self):
        cas = [
            (500, {"prix-tres-bas": ("moyen", 15)}),
            (2499, {"prix-tres-bas": ("moyen", 15)}),
            (2500, {}),
            (2999, {}),
            (4999, {}),
        ]
        for prix, attendu in cas:
            with self.subTest(prix=prix):
                self.assertEqual(self.prix(prix, 10000, forte=False), attendu)

    def test_message_pourcentage(self):
        a = self.alertes(prix_eur=2000, valeur=10000)["prix-irreel"]
        self.assertIn("20%", a["message"])

    def test_donnees_absentes(self):
        for prix, valeur in [(None, 10000), (0, 10000), (3000, None), (3000, 0), (None, None)]:
            for forte in (True, False):
                with self.subTest(prix=prix, valeur=valeur, forte=forte):
                    self.assertEqual(self.prix(prix, valeur, forte), {})


class Kilometrage(Base):
    """Date figée au 15/06/2026 : une voiture de 2006 a 20 ans."""

    def test_date_figee(self):
        self.assertEqual(signaux.date.today().year, 2026)

    def test_km_faible_non_prouve(self):
        a = self.alertes(annee=2006, km=49999)["km-faible-non-prouve"]
        self.assertEqual((a["gravite"], a["poids"]), ("moyen", 15))
        self.assertIn("2 500 km/an", a["message"])
        self.assertNotIn("km-faible-non-prouve", self.alertes(annee=2006, km=50001))

    def test_km_faible_annule_par_historique(self):
        desc = LONGUE + " Carnet d'entretien et factures."
        self.assertIn("historique", self.forts(desc, annee=2006, km=30000))
        self.assertNotIn("km-faible-non-prouve", self.alertes(desc, annee=2006, km=30000))

    def test_km_faible_historique_nie(self):
        desc = LONGUE + " Vendue sans carnet."
        self.assertIn("km-faible-non-prouve", self.alertes(desc, annee=2006, km=30000))

    def test_km_tres_eleve(self):
        a = self.alertes(annee=2016, km=300001)["km-tres-eleve"]
        self.assertEqual((a["gravite"], a["poids"]), ("faible", 8))
        self.assertNotIn("km-tres-eleve", self.alertes(annee=2016, km=300000))
        self.assertNotIn("km-tres-eleve", self.alertes(annee=2016, km=299999))

    def test_km_normal(self):
        codes = self.alertes(annee=2006, km=180500)
        self.assertNotIn("km-faible-non-prouve", codes)
        self.assertNotIn("km-tres-eleve", codes)

    def test_age_minimal_un_an(self):
        for annee in (2026, 2027):
            with self.subTest(annee=annee):
                self.assertIn("km-tres-eleve", self.alertes(annee=annee, km=30001))
                self.assertNotIn("km-tres-eleve", self.alertes(annee=annee, km=29999))
                self.assertIn("km-faible-non-prouve", self.alertes(annee=annee, km=2499))

    def test_km_rond(self):
        for km, attendu in [(50000, True), (120000, True), (200000, True),
                            (40000, False), (55000, False), (120500, False), (99999, False)]:
            with self.subTest(km=km):
                alertes = self.alertes(annee=1994, km=km)
                self.assertEqual("km-rond" in alertes, attendu)
        a = self.alertes(annee=1994, km=150000)["km-rond"]
        self.assertEqual((a["gravite"], a["poids"]), ("faible", 5))

    def test_km_absent(self):
        for km in (None, 0):
            with self.subTest(km=km):
                alertes = self.alertes(km=km)
                self.assertEqual((alertes["km-absent"]["gravite"], alertes["km-absent"]["poids"]), ("moyen", 10))
                self.assertFalse({"km-faible-non-prouve", "km-tres-eleve", "km-rond"} & set(alertes))
        self.assertNotIn("km-absent", self.alertes())

    def test_annee_absente(self):
        alertes = self.alertes(annee=None, km=150000)
        self.assertEqual((alertes["annee-absente"]["gravite"], alertes["annee-absente"]["poids"]), ("faible", 5))
        self.assertFalse({"km-faible-non-prouve", "km-tres-eleve", "km-rond", "km-absent"} & set(alertes))
        self.assertNotIn("annee-absente", self.alertes())


class QualiteAnnonce(Base):
    def test_annonce_courte(self):
        a = self.alertes("x" * 149)["annonce-courte"]
        self.assertEqual((a["gravite"], a["poids"]), ("faible", 8))
        self.assertNotIn("annonce-courte", self.alertes("x" * 150))
        self.assertIn("annonce-courte", self.alertes(""))
        self.assertIn("annonce-courte", self.alertes(None))

    def test_titre_ne_compte_pas(self):
        a = self.annonce("x" * 100)
        a["titre"] = "y" * 200
        self.assertIn("annonce-courte", {x["code"] for x in signaux.analyser(a)[0]})

    def test_peu_photos(self):
        for photos, attendu in [(0, True), (1, True), (3, True), (4, False), (20, False), (None, False)]:
            with self.subTest(photos=photos):
                self.assertEqual("peu-photos" in self.alertes(photos=photos), attendu)
        a = self.alertes(photos=3)["peu-photos"]
        self.assertEqual((a["gravite"], a["poids"]), ("moyen", 12))
        self.assertIn("3 photo(s)", a["message"])

    def test_photos_non_renseignees(self):
        self.assertNotIn("peu-photos", {x["code"] for x in signaux.analyser({"description": LONGUE})[0]})

    def test_vendeur_note(self):
        for note, attendu in [(80, True), (96.9, True), (97, False), (100, False), (None, False)]:
            with self.subTest(note=note):
                self.assertEqual("vendeur-note" in self.alertes(vendeur_note=note), attendu)
        a = self.alertes(vendeur_note=96.9)["vendeur-note"]
        self.assertEqual((a["gravite"], a["poids"]), ("moyen", 15))
        self.assertIn("96.9", a["message"])


class Fiche(Base):
    FICHE = {"annees": [1992, 1996], "problemes": [
        {"gravite": "critique", "texte": "Corrosion des passages de roue arrière"},
        {"gravite": "important", "texte": "Synchros de boîte fatigués"},
        {"gravite": "critique", "texte": "Système 4WS coûteux à réparer"},
    ]}

    def test_hors_periode(self):
        for annee, attendu in [(1989, True), (1990, True), (1991, False), (1992, False), (1994, False),
                               (1996, False), (1997, False), (1998, True)]:
            with self.subTest(annee=annee):
                self.assertEqual("hors-periode" in self.alertes(annee=annee, fiche=self.FICHE), attendu)
        a = self.alertes(annee=1998, fiche=self.FICHE)["hors-periode"]
        self.assertEqual((a["gravite"], a["poids"]), ("faible", 5))
        self.assertIn("1992-1996", a["message"])

    def test_hors_periode_sans_annee_ni_fiche(self):
        self.assertNotIn("hors-periode", self.alertes(annee=None, fiche=self.FICHE))
        self.assertNotIn("hors-periode", self.alertes(annee=1970))

    def test_points_critiques(self):
        alertes, _ = self.analyser(fiche=self.FICHE)
        critiques = [x for x in alertes if x["code"] == "point-critique-modele"]
        self.assertEqual(len(critiques), 2)
        for x in critiques:
            self.assertEqual((x["gravite"], x["poids"]), ("info", 0))
        messages = " | ".join(x["message"] for x in critiques)
        self.assertIn("Corrosion des passages de roue arrière", messages)
        self.assertIn("Système 4WS", messages)
        self.assertNotIn("Synchros", messages)

    def test_texte_de_fiche_non_analyse(self):
        """Le mot « corrosion » d'un point critique ne crée pas d'alerte rouille."""
        self.assertNotIn("rouille", self.alertes(fiche=self.FICHE))

    def test_sans_points_critiques(self):
        for fiche in (None, {"annees": [1992, 1996]}, {"annees": [1992, 1996], "problemes": []},
                      {"annees": [1992, 1996], "problemes": [{"gravite": "mineur", "texte": "Antenne"}]}):
            with self.subTest(fiche=fiche):
                self.assertNotIn("point-critique-modele", self.alertes(fiche=fiche))


class DefautsCorriges(Base):
    """Défauts listés sur la tâche #14 (faux positifs et faux négatifs) et cas vus au crible du 10/12/2026."""

    def test_faux_positifs(self):
        cas = {"rouille": ["Rust free example", "Completely rust-free shell"],
               "accident": ["Accident free, HPI clear", "Undamaged original panels"],
               "modifiee": ["Totally unmodified car", "Ideal for long distance touring"],
               "urgence": ["Purge du circuit de freins faite"],
               "gage-opposition": ["Un acompte en gage de sérieux sera demandé à la visite"],
               "contact-hors-site": ["Contact par téléphone uniquement, pas de mail"],
               "ct-defavorable": ["No MOT required, the car is over 40 years old"],
               "epave-ou-categorie": ["Pot et cat d'origine"],
               "soudures": ["No welding needed, never been welded", "Has never needed welding"],
               "km-non-garanti": ["Mileage verified by MOT history"]}
        for code, phrases in cas.items():
            for phrase in phrases:
                with self.subTest(code=code, phrase=phrase):
                    self.assertNotIn(code, self.alertes(phrase))

    def test_un_seul_proprietaire_pas_vingt_et_un(self):
        self.assertNotIn("premiere-main", self.forts("21 owners from new"))
        self.assertIn("premiere-main", self.forts("1 owner from new"))

    def test_faux_negatifs(self):
        cas = {"vendeur-absent": ["Je suis à l\u2019étranger pour le travail", "Je travaille à l'étranger"],
               "non-roulante": ["Sans CT, moteur HS"],
               "ct-defavorable": ["Vendue sans CT", "Sans CT, moteur HS"],
               "paiement-douteux": ["Paiement par coupons PCS", "Paiement par virement avant envoi"],
               "km-non-garanti": ["I can't verify the mileage", "75,061 km shown, total mileage to be confirmed"],
               "epave-ou-categorie": ["Category B write-off"]}
        for code, phrases in cas.items():
            for phrase in phrases:
                with self.subTest(code=code, phrase=phrase):
                    self.assertIn(code, self.alertes(phrase))

    def test_virgule_arrete_la_negation(self):
        codes = self.alertes("No rust, engine light is on")
        self.assertNotIn("rouille", codes)
        self.assertIn("defaut-declare", codes)


class Explication(Base):
    """Chaque risque est expliqué : un message lisible et l'extrait de l'annonce qui le déclenche."""

    def test_extrait_cite_l_annonce(self):
        a = self.alertes("Belle auto. The registered owner is my aunt, she no longer drives. Viewing welcome.")["vendeur-non-titulaire"]
        self.assertIn("registered owner is my aunt", a["extrait"])
        self.assertTrue(a["extrait"].startswith("…"))

    def test_chaque_regle_explique(self):
        for code, gravite, poids, message, motif in signaux.REGLES:
            with self.subTest(code=code):
                self.assertGreaterEqual(len(message), 25)
                self.assertIn(gravite, ("bloquant", "fort", "moyen", "faible"))
        for code, phrases in PHRASES_REGLES.items():
            self.assertTrue(self.alertes(phrases[0])[code]["extrait"], code)

    def test_point_fort_cite_l_annonce(self):
        self.assertIn("full service history", self.forts("Sold with full service history and two keys")["historique"]["extrait"])


class Releve(Base):
    """Le relevé ne garde que le résumé de l'annonce : on ne le reproche pas au vendeur."""

    RESUME = "2300cc · Petrol · 88,500 miles · Manual · RHD · Dunstable"

    def test_resume_de_releve(self):
        codes = self.alertes(self.RESUME)
        self.assertNotIn("annonce-courte", codes)
        self.assertEqual((codes["description-non-lue"]["gravite"], codes["description-non-lue"]["poids"]), ("faible", 0))

    def test_vraie_annonce_courte(self):
        codes = self.alertes("Bon état, à voir.")
        self.assertIn("annonce-courte", codes)
        self.assertNotIn("description-non-lue", codes)

    def test_compteur_en_km_au_royaume_uni(self):
        a = self.alertes(pays="GB", km_unite="km")["compteur-km-uk"]
        self.assertEqual((a["gravite"], a["poids"]), ("moyen", 10))
        self.assertNotIn("compteur-km-uk", self.alertes(pays="GB", km_unite="miles"))
        self.assertNotIn("compteur-km-uk", self.alertes(pays="FR", km_unite="km"))
        self.assertNotIn("compteur-km-uk", self.alertes(pays="GB"))


class AnnoncesExemple(Base):
    """Aucun nouveau signal ne se déclenche à tort sur les annonces d'exemple saines."""

    NOUVEAUX = {"replique", "soudures", "vendeur-non-titulaire", "import-japon", "compteur-en-panne", "immobilisation",
                "vendu-en-letat", "defaut-declare", "mot-dispense", "peinture-recente", "km-affiche", "compteur-km-uk"}

    def test_pas_de_faux_positif(self):
        import csv
        chemin = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "exemples", "annonces_exemple.csv")
        with open(chemin, encoding="utf-8") as f:
            lignes = list(csv.DictReader(f))
        self.assertGreaterEqual(len(lignes), 20)
        for ligne in lignes:
            a = {"titre": ligne["titre"], "description": ligne["description"], "annee": int(ligne["annee"] or 0) or None, "km": int(ligne["km"] or 0) or None, "pays": ligne["pays"]}
            codes = {x["code"] for x in signaux.analyser(a)[0]}
            with self.subTest(titre=ligne["titre"]):
                self.assertFalse(codes & self.NOUVEAUX, codes & self.NOUVEAUX)


if __name__ == "__main__":
    unittest.main()
