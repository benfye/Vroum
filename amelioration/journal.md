# journal.md
Une ligne par entrée, dans sa rubrique, la plus récente en bas. Ne pas ajouter de nouveau titre `##`.
## Essais
<!-- date | sujet | levier changé | notes par axe | regard neuf | verdict humain | décision -->
2026-12-10 | V1 aperçu, 35 annonces Car & Classic (Prelude, 190) | première version | marge, risque, fiches | regard neuf : non fait (provisoire) | verdict humain : en attente | garder
2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
2026-12-10 | unification site/vroum_lib (PR #34), boucle sur le résultat livré (#54) | tour 1 : validation des annonces + filet dans construire ; tour 2 : pays normalisé, doublons, dates, réserve relevée par les alertes de signaux | regard neuf avant : source unique 5, même coût 4, robustesse 3, justesse des règles 4, lisibilité 5 ; après tour 1 : 6, 5, 5, 5, 6 ; après tour 2 (ma note, provisoire) : 6, 6, 7, 6, 6 | regard neuf : 2 passes du vérificateur, 24 puis 15 annonces hostiles | verdict humain : en attente | décision : PR, cible 7 atteinte sur la robustesse seulement, le reste dépend de score.py, config.py et modeles.json (tâches #41, #5, #7)

## Échecs
<!-- date | ce qui a fait baisser la note | à la place -->
2026-12-10 | Prix de 205 GTI jugés « trop beaux » contre un repère de cote de voitures en bel état | alerte prix assouplie quand la revente vient d'un repère (confiance faible)
2026-12-10 | 190 2.5-16 Evolution (135 000 €) comptée comme comparable d'une 2.5-16 normale | version Evolution séparée, voitures modifiées exclues des comparables
2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part
2026-12-10 | site livré en ne testant que le cas normal : 8 plantages sur 24 annonces hostiles, prix 0 classé « à creuser » en tête, pays « gb » chiffré sans taxes UK | valider chaque champ à l'entrée (type, bornes, valeurs permises) et écarter avec la vraie raison ; un test par cas hostile
2026-12-10 | test qui figeait un comportement faux (pays « JP » chiffré comme un import de l'Union) | un test de tolérance ne vaut que si le résultat toléré est juste : sinon c'est un cas à écarter

## Calibrage
<!-- date | ma note | sa note | écart | correction -->
## Règles
<!-- cause vue 2 fois : règle | source | date -->
## Prompts
<!-- date | avant /14 | après /14 | passes utiles | résultat au test | astuce -->
