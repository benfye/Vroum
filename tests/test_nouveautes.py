"""Notifications des nouvelles voitures intéressantes (issue #148)."""
import os
import unittest

from vroum_lib import nouveautes as n

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def o(i, verdict="a-creuser", marge=1500):
    return dict(id=i, titre=f"Voiture {i}", verdict=verdict, marge=marge, prix_eur=5000, pays="GB", url=f"https://x/{i}")


class Nouvelles(unittest.TestCase):
    def test_seules_les_nouvelles_interessantes(self):
        avant = [o("a")]
        apres = [o("a"), o("b", marge=800), o("c", "neutre", 2000), o("d", "trop-cher", -300)]
        self.assertEqual([x["id"] for x in n.nouvelles(avant, apres)], ["c", "b"])

    def test_rien_de_neuf_pas_de_message(self):
        self.assertEqual(n.message(n.nouvelles([o("a")], [o("a")])), "")

    def test_message_mentionne_et_renvoie_au_site(self):
        m = n.message([o("b")], "@Jerem6-tech")
        self.assertTrue(m.startswith("@Jerem6-tech 🔔 1 nouvelle voiture intéressante"))
        self.assertIn("[annonce](https://x/b)", m)
        self.assertIn(n.SITE, m)

    def test_message_borne(self):
        m = n.message([o(str(i)) for i in range(n.MAX_LIGNES + 3)])
        self.assertIn("… et 3 autres", m)

    def test_le_workflow_appelle_le_script(self):
        with open(os.path.join(RACINE, ".github", "workflows", "nouvelles-offres.yml"), encoding="utf-8") as f:
            w = f.read()
        self.assertIn("scripts/nouvelles_offres.py", w)
        self.assertIn("issues: write", w)
