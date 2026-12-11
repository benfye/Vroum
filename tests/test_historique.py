"""Historique daté des repères de revente et tendance des ventes réelles (issue #159)."""
import datetime
import os
import tempfile
import unittest

from vroum_lib import ventes as V
from vroum_lib.config import DEFAUT, charger_fiches


def vente(modele, prix, date, version="base", pays="FR", atypique=False):
    return dict(modele_id=modele, version_cle=version, prix=prix, devise="EUR", conduite="gauche", pays=pays,
                date_vente=date, atypique=atypique, km=None)


class Historique(unittest.TestCase):
    def test_photo_ecrite_et_relue(self):
        F = charger_fiches()
        lignes = V.photo(F, DEFAUT, jour=datetime.date(2026, 12, 11))
        self.assertTrue(all(l["date"] == "2026-12-11" for l in lignes))
        self.assertIn("mazda-mx5-na", {l["modele_id"] for l in lignes})
        with tempfile.TemporaryDirectory() as d:
            chemin = V.ecrire_photo(lignes, d)
            self.assertTrue(chemin.endswith("2026-12-11.csv"))
            self.assertEqual(len(V.lire_photo(chemin)), len(lignes))

    def test_evolution_seulement_ce_qui_bouge(self):
        avant = [dict(modele_id="a", version_cle="base", repere_eur="8000", origine="estimation"),
                 dict(modele_id="b", version_cle="base", repere_eur="5000", origine="ventes")]
        apres = [dict(modele_id="a", version_cle="base", repere_eur="9000", origine="ventes"),
                 dict(modele_id="b", version_cle="base", repere_eur="5000", origine="ventes")]
        self.assertEqual(V.evolution(avant, apres), [("a", "base", 8000, 9000, 12.5, "ventes")])

    def test_tendance_par_annee_version_de_base(self):
        F = [{"id": "m"}]
        vs = [vente("m", p, "2025-03") for p in (5000, 6000, 7000)] + [vente("m", p, "2026-05") for p in (7000, 8000, 9000)]
        vs += [vente("m", 90000, "2026-06", version="evo"), vente("m", 1, "2026-06", atypique=True)]
        self.assertEqual(V.tendance(F, DEFAUT, vs), {"m": {"2025": (6000, 3), "2026": (8000, 3)}})

    def test_photo_du_jour_au_depot(self):
        self.assertTrue(os.path.exists(os.path.join(V.DOSSIER_PHOTOS, "2026-12-11.csv")))
