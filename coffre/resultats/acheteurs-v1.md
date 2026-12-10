# Onglet Acheteurs, V1 (10/12/2026)
- Quoi : 7 demandes publiques (FR 2, UK 3, ES 2) rapprochées des 31 voitures de la base ; tâche #42.
- Mesures : 5 demandes vérifiées à la main (date, budget, modèle), 2 Forocoches non lisibles sans compte ; 4 des 5 datées ont plus d'un an (2015-2020) : repères de demande, pas des acheteurs actifs.
- Rapprochement : même modèle, années demandées, écart = budget max − coût rendu. Version spéciale (190E 2.5-16) jamais rapprochée des 190 normales.
- Non couvert : groupes Facebook, Instagram, « recherche » leboncoin (compte requis, extraction interdite).
- Prochain gain : demandes récentes (2025-2026) ; ajout à la main par lien.

## V1.1, lisibilité (10/12/2026)
- Défaut mesuré : à 375 px la page débordait en largeur (lignes sans budget en gras, sans retour à la ligne). Cause : la règle CSS visait « le dernier span », qui est le titre quand il n'y a pas d'écart. Corrigé avec des classes dédiées ; débordement nul à 375 et 1100 px.
- Ajouts : titre de chaque voiture cliquable vers l'annonce, pays en toutes lettres, résumé en tête, légende dite une fois, voitures au-delà de 4 dépliables au lieu d'être seulement comptées, pluriels justes.
- Inchangé : données, règles de rapprochement, mode `--fusion`.
