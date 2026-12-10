"""Contrôle du dossier publié sur GitHub Pages (site/verifier_public.py)."""
import importlib.util
import os
import tempfile
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("verifier_public", os.path.join(RACINE, "site", "verifier_public.py"))
vp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vp)

PAGE = ('<html><head>\n<meta name="robots" content="noindex,nofollow"></head><body>'
        '<script>const D=[{"id":"a","marge": 1200,"photo":null}];</script>' + "x" * 6000 + "</body></html>")


class DossierPublic(unittest.TestCase):
    def dossier(self, page=PAGE, robots="User-agent: *\nDisallow: /\n", extra=None):
        d = tempfile.mkdtemp()
        if page is not None:
            with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
                f.write(page)
        if robots is not None:
            with open(os.path.join(d, "robots.txt"), "w", encoding="utf-8") as f:
                f.write(robots)
        for nom in extra or []:
            with open(os.path.join(d, nom), "w", encoding="utf-8") as f:
                f.write("x")
        return d

    def test_dossier_conforme(self):
        self.assertEqual(vp.defauts(self.dossier(extra=[".nojekyll"])), [])
        self.assertEqual(vp.main([self.dossier()]), 0)

    def test_fichier_en_trop_refuse(self):
        d = vp.defauts(self.dossier(extra=["listings.jsonl"]))
        self.assertTrue(any("listings.jsonl" in x for x in d), d)

    def test_photo_refusee_sauf_accord(self):
        page = PAGE.replace('"photo":null', '"photo":"data:image/jpeg;base64,AAAA"')
        self.assertTrue(any("photos" in x for x in vp.defauts(self.dossier(page))))
        self.assertEqual(vp.defauts(self.dossier(page), photos=True), [])

    def test_photo_par_adresse_refusee(self):
        page = PAGE.replace('"photo":null', '"photo":"https://exemple.test/a.jpg"')
        self.assertTrue(any("par adresse" in x for x in vp.defauts(self.dossier(page))))

    def test_noindex_obligatoire(self):
        page = PAGE.replace('<meta name="robots" content="noindex,nofollow">', "")
        self.assertTrue(any("noindex" in x for x in vp.defauts(self.dossier(page))))

    def test_page_vide_ou_gabarit_refuses(self):
        self.assertTrue(any("aucune offre" in x for x in vp.defauts(self.dossier(PAGE.replace('"marge"', '"m"')))))
        self.assertTrue(any("gabarit" in x for x in vp.defauts(self.dossier(PAGE + "__DATA__"))))
        self.assertTrue(any("trop petite" in x for x in vp.defauts(self.dossier("<html></html>"))))
        self.assertEqual(vp.main([self.dossier(page=None)]), 1)

    def test_coordonnees_refusees(self):
        for coord in ("vendeur@example.com", "06 12 34 56 78", "+33 6 12 34 56 78", "+44 7911 123456",
                      "06-12-34-56-78", "+33 (0)6 12 34 56 78", "07911123456", "0612 345 678", "vendeur [at] gmail.com"):
            d = vp.defauts(self.dossier(PAGE + "<p>" + coord + "</p>"))
            self.assertTrue(any(coord in x for x in d), (coord, d))

    def test_prix_et_km_ne_sont_pas_des_telephones(self):
        page = PAGE + ("<p>136 000 km · 5 000 € · 2 300 € · 1987 · 0.85 · 01/12/2026 · 10 000 000 · 10.12.2026"
                       " · 2026-12-10T08:30:00 · 1 200 000 · 07 2026 · C2227988 · 88,500 miles · 1 073 741 824</p>")
        self.assertEqual(vp.defauts(self.dossier(page)), [])

    def test_robots_ferme_obligatoire(self):
        self.assertTrue(any("robots" in x for x in vp.defauts(self.dossier(robots=None))))
        self.assertTrue(any("robots" in x for x in vp.defauts(self.dossier(robots="User-agent: *\nAllow: /\n"))))


if __name__ == "__main__":
    unittest.main()
