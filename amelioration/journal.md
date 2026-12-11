# journal.md
## Essais
2026-12-10 | V1 aperçu, 35 annonces Car & Classic (Prelude, 190) | première version | marge, risque, fiches | regard neuf : non fait (provisoire) | verdict humain : en attente | garder
## Échecs
2026-12-10 | Prix de 205 GTI jugés « trop beaux » contre un repère de cote de voitures en bel état | alerte prix assouplie quand la revente vient d'un repère (confiance faible)
2026-12-10 | 190 2.5-16 Evolution (135 000 €) comptée comme comparable d'une 2.5-16 normale | version Evolution séparée, voitures modifiées exclues des comparables
## Calibrage
## Règles
## Prompts

## Essais : 2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
## Échecs : 2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part

## Essais : 2026-12-10 | fiches fiabilité (data/modeles.json, 30 → 81 fiches) | 14 sous-agents : 5 vérifient les 30 fiches, 9 écrivent 51 fiches, chacun ne cite que des pages ouvertes ; validateur commun (schéma + titres de test + non-régression) | avant le tour 1 : exactitude 7, couverture 6, détection 7, repère de prix 6, utilité à la visite 7 | regard neuf (marchand, sans contexte) : 35 affirmations sur 42 retrouvées telles quelles dans la page citée (83 %), 0 contredite ; 38 titres inventés sur 40 bien classés | verdict humain : en attente | décision : tour 1 appliqué (ci-dessous), PR ouverte
## Essais : 2026-12-11 | fiches fiabilité, tour 1 | leviers : bonus de version recalés quand le repère est déjà celui de la version (E30 325i, Corrado VR6/G60, Integrale Evo) ; pannes chères ajoutées avec leur page (Seat 1.8T, Clio 16S, Boxster, W124) ; 2 motifs (Boxster année en tête, Impreza diesel ou récente) ; champ `carrosseries` sur 306, E36, W124, R129 | notes estimées après correctifs : couverture 7, repère de prix 6 à 7, autres inchangées (provisoire, pas de second regard neuf) | auditeur des oublis : non passé (limite d'usage atteinte pendant son lancement) | verdict humain : en attente
## Échecs : 2026-12-10 | motifs trop larges des fiches d'origine : `integra` prenait « intégrale » (toutes les Lancia Integrale partaient en Honda), `e ?30` « de 30 ans », `s ?124` « 124 000 km », `r\b` de la Volvo 850 prenait « BMW 850 CSi moteur », `sti` « Castilla » (+100 %) | à la place : bornes de mot, exclusions, et 726 titres rejoués par `test_titres_modeles`
## Échecs : 2026-12-10 | prix repère d'une version haute multiplié par son propre bonus (205 1.9 → 32 500 €, Clio Williams → 55 000 €, E30 325i +35 % sur une médiane 325i) | à la place : le repère est toujours celui de la version de base, la note le dit
## Échecs : 2026-12-10 | deux sous-agents ont écrit dans le même dossier de travail (/tmp/fiches/work) | à la place : un dossier de travail par agent, nommé dans le brief
## Règles : un motif de modèle ou de version ne s'ajoute qu'avec ses titres de test (bons et pièges) dans tests/titres_modeles.json | vu 2 fois (fiches d'origine, tour 1) | 2026-12-11
## Règles : `prix_repere.valeur` = version de base ; null quand la page mélange plusieurs générations | vu 2 fois (205/Clio, E30) | 2026-12-11
## À faire (regard neuf, non traité) : 15 versions dont le prix sort trop bas d'un facteur 2 selon le marchand (190 Evo, 850CSi, 928 GTS, 944 Turbo, 405 T16, R21 Turbo, BX Sport, 106 Rallye) : opinion non sourcée, à recaler sur des ventes réelles ; 6 repères toutes générations à passer à null ; Impreza non turbo d'avant 2008 encore prise par la fiche GT ; écrire le chiffre avec sa source dans la phrase quand il vient d'une autre page.
