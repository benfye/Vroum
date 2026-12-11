"""Accueil du tableau de bord : vroum_lib.accueil (meilleure offre, acheteur, prix par modèle) et sa page."""
import os
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
sys.path.insert(0, os.path.join(RACINE, "site"))

import gestion  # noqa: E402
from vroum_lib import accueil, ventes  # noqa: E402
from vroum_lib.config import DEFAUT, charger_config, charger_fiches  # noqa: E402

PROFIL = DEFAUT["profil_cible"]


def offre(**k):
    o = dict(id="a", modele="Mercedes 190", titre="190 E", prix_eur=5000, cout=5500, revente=8000, marge=2500,
             travaux=1500, net=1000, risque=10, source="ventes conclues")
    o.update(k)
    return o


class MeilleureOffre(unittest.TestCase):
    def test_passe_le_profil_et_prend_le_plus_gros_benefice_avant_travaux(self):
        L = [offre(id="a", marge=2500), offre(id="b", marge=3000, travaux=1900), offre(id="c", marge=9000, risque=80)]
        m = accueil.meilleure_offre(L, PROFIL)
        self.assertEqual((m["offre"]["id"], m["passe"], m["n_passent"]), ("b", True, 2))

    def test_aucune_ne_passe_la_plus_proche_avec_ses_manques(self):
        L = [offre(id="a", marge=1000, travaux=3000), offre(id="b", marge=1500)]
        m = accueil.meilleure_offre(L, PROFIL)
        self.assertFalse(m["passe"])
        self.assertEqual(m["offre"]["id"], "b")
        self.assertEqual(len(m["ecarts"]), 1)
        self.assertIn("1500 €", m["ecarts"][0])

    def test_repere_fragile_ne_suffit_jamais(self):
        e = accueil.ecarts_profil(offre(source="repère " + ventes.FRAGILE), PROFIL)
        self.assertEqual(e, ["revente sur un repère fragile"])

    def test_vide(self):
        self.assertIsNone(accueil.meilleure_offre([], PROFIL))


class Acheteur(unittest.TestCase):
    def c(self, ecart, budget, travaux=True):
        return {"ecart": ecart, "dans_budget": budget, "tient_avec_travaux": travaux}

    def test_dans_le_budget_avant_budget_inconnu(self):
        P = [({"id": 1, "date": "2026-09-01"}, self.c(None, False, False)),
             ({"id": 2, "date": "2026-01-01"}, self.c(300, True, False)),
             ({"id": 3, "date": "2026-01-01"}, self.c(200, True, True))]
        self.assertEqual(accueil.meilleur_acheteur(P)["demande"]["id"], 3)

    def test_sans_budget_la_plus_recente(self):
        P = [({"id": 1, "date": "2026-03-01"}, self.c(None, False, False)), ({"id": 2, "date": "2026-09-01"}, self.c(None, False, False))]
        self.assertEqual(accueil.meilleur_acheteur(P)["demande"]["id"], 2)
        self.assertIsNone(accueil.meilleur_acheteur([]))


class PrixParModele(unittest.TestCase):
    def test_medianes_et_ordre(self):
        L = [offre(prix_eur=4000, cout=4500, revente=8000), offre(prix_eur=6000, cout=6500, revente=8000),
             offre(prix_eur=5000, cout=5600, revente=7000), offre(modele="Golf", prix_eur=9000, cout=9500, revente=9000)]
        R = accueil.prix_par_modele(L)
        self.assertEqual(R[0], {"modele": "Mercedes 190", "n": 3, "achat": 5000, "cout": 5600, "revente": 8000, "ecart": 2400})
        self.assertEqual(R[1]["ecart"], -500)


class VraiesAnnonces(unittest.TestCase):
    """Sur les annonces du dépôt : chaque offre a un risque, l'accueil est rempli et la page s'affiche."""
    @classmethod
    def setUpClass(cls):
        conf = charger_config(None)
        cls.chiffrees = gestion.build.construire(gestion.build.charger_annonces(), charger_fiches(), conf)[0]
        dems = gestion.acheteurs.recentes(gestion.acheteurs.preparer(gestion.acheteurs.charger(os.path.join(RACINE, "site", "acheteurs.jsonl")))[0])
        cls.haut = gestion.donnees_accueil(cls.chiffrees, dems, conf)
        cls.page = gestion.rendre([], "x", cls.haut)

    def test_risque_sur_100(self):
        self.assertTrue(self.chiffrees)
        self.assertTrue(all(0 <= o["risque"] <= 100 for o in self.chiffrees))

    def test_accueil_rempli(self):
        m = self.haut["meilleure"]["offre"]
        self.assertTrue(set(gestion.CHAMPS) <= set(m))
        self.assertEqual(sum(r["n"] for r in self.haut["modeles"]), len(self.chiffrees))
        self.assertIn("const ACCUEIL = {", self.page)
        # Ordre de l'accueil voulu par fye (CLAUDE.md) : offre, acheteur, étapes, prix par modèle.
        pos = [self.page.index(f'id="{i}"') for i in ("meilleure", "acheteur", "etapes", "modeles")]
        self.assertEqual(pos, sorted(pos))


if __name__ == "__main__":
    unittest.main()


class UneSeuleMeilleureOffre(unittest.TestCase):
    """Audit du 11/12/2026 (point 3, issue #161) : la tuile de la page Offres et l'accueil de Gestion
    montrent la même voiture, celle de accueil.meilleure_offre."""

    def test_page_offres_et_gestion_d_accord(self):
        import build
        conf = charger_config(None)
        out = build.construire(build.charger_annonces(), charger_fiches(conf), conf)[0]
        vedettes = [o for o in out if o.get("vedette")]
        self.assertEqual(len(vedettes), 1)
        self.assertIs(vedettes[0], accueil.meilleure_offre(out, conf["profil_cible"])["offre"])

    def test_plus_gros_benefice_hors_profil_n_est_pas_la_vedette(self):
        import build
        profil = {"marge_min_eur": 2000, "reserve_travaux_max_eur": 2000, "risque_max": 30}
        grosse = {"id": "g", "marge": 3800, "travaux": 4500, "risque": 20, "source": "x"}
        saine = {"id": "s", "marge": 2500, "travaux": 1000, "risque": 15, "source": "x"}
        build.marquer_vedette([grosse, saine], profil)
        self.assertTrue(saine.get("vedette") and saine["vedette_passe"])
        self.assertNotIn("vedette", grosse)


class AcheteursFranceBelgiqueDansGestion(unittest.TestCase):
    def test_gestion_ne_garde_que_france_et_belgique(self):
        import acheteurs
        dems = [{"pays": "GB", "date": "2026-10-01"}, {"pays": "FR", "date": "2026-10-01"}, {"pays": "BE", "date": "2026-10-01"}]
        self.assertEqual([d["pays"] for d in acheteurs.cibles(dems)], ["FR", "BE"])
        with open(os.path.join(RACINE, "site", "gestion.py"), encoding="utf-8") as f:
            self.assertIn("acheteurs.cibles(", f.read())
