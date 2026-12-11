import json
import os
import re
import unittest

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def regles():
    with open(os.path.join(ICI, "site", "page.html"), encoding="utf-8") as f:
        page = f.read()
    bloc = re.search(r"/\*POINTS-FORTS:DEBUT\*/(.*?)/\*POINTS-FORTS:FIN\*/", page, re.S).group(1)
    return json.loads(bloc)


def points(a, R, annee_courante=2026):
    """Même règle que pointsForts() de page.html, pour la tester."""
    out = []
    for r in R:
        if r.get("m") and r["m"] != a["modele"]:
            continue
        if r.get("t") and not re.search(r["t"], a.get("titre", ""), re.I):
            continue
        if r.get("a") and not (r["a"][0] <= (a.get("annee") or 0) <= r["a"][1]):
            continue
        if r.get("km") and not (a.get("km") and a["km"] < r["km"]):
            continue
        if r.get("age") and not (a.get("annee") and annee_courante - a["annee"] >= r["age"]):
            continue
        if r["txt"] not in out:
            out.append(r["txt"])
    return out


class PointsForts(unittest.TestCase):
    def test_regles_lisibles(self):
        R = regles()
        self.assertGreater(len(R), 20)
        for r in R:
            self.assertTrue(r["txt"].strip())
            if "t" in r:
                re.compile(r["t"])

    def test_exemples(self):
        R = regles()
        p = points({"modele": "Honda Prelude", "titre": "1994 Honda Prelude 2.3 4WS Automatic", "annee": 1994, "km": 96031}, R)
        self.assertIn("4WS : 4 roues directrices", p)
        self.assertIn("Moins de 100 000 km", p)
        self.assertIn("Plus de 30 ans : collection", p)
        self.assertNotIn("VTEC", p)  # pas de VTEC inventé quand l'annonce ne le dit pas
        p = points({"modele": "Mazda MX-5", "titre": "1998 Mazda MX-5 NB", "annee": 1998, "km": None}, R)
        self.assertNotIn("Phares escamotables", p)  # la NB n'en a pas
        self.assertIn("Propulsion", p)

    def test_chaque_modele_du_site_a_un_point(self):
        R = regles()
        with open(os.path.join(ICI, "site", "data.json"), encoding="utf-8") as f:
            D = json.load(f)
        for a in D:
            self.assertTrue(points(a, R), a["titre"])


if __name__ == "__main__":
    unittest.main()
