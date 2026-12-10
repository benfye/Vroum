# journal.md
Une ligne par entrée, dans sa rubrique, la plus récente en bas. Ne pas ajouter de nouveau titre `##`.
## Essais
<!-- date | sujet | levier changé | notes par axe | regard neuf | verdict humain | décision -->
2026-12-10 | V1 aperçu, 35 annonces Car & Classic (Prelude, 190) | première version | marge, risque, fiches | regard neuf : non fait (provisoire) | verdict humain : en attente | garder
2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
2026-12-10 | interface, passage 1 (#56) | tuiles de chiffres clés + graphique du marché, jauge de coût rendu sur les fiches, bandeau sans photo | panel avant → après : designer 5 → 6, UX 4 → 6, accessibilité 5 → 5, marchand 3 → 6, débutant 3 → 4,5 (provisoire, tours 2-3 non renotés) | regard neuf : sous-agent sans contexte, 6 défauts dont 5 corrigés | verdict humain : en attente | décision : PR, détail dans coffre/resultats/interface/2026-12-10.md
## Échecs
<!-- date | ce qui a fait baisser la note | à la place -->
2026-12-10 | Prix de 205 GTI jugés « trop beaux » contre un repère de cote de voitures en bel état | alerte prix assouplie quand la revente vient d'un repère (confiance faible)
2026-12-10 | 190 2.5-16 Evolution (135 000 €) comptée comme comparable d'une 2.5-16 normale | version Evolution séparée, voitures modifiées exclues des comparables
2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part
## Calibrage
<!-- date | ma note | sa note | écart | correction -->
## Règles
<!-- cause vue 2 fois : règle | source | date -->
## Prompts

## Essais : 2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
## Échecs : 2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part
## Essais : 2026-12-10 | repères de revente calés sur 276 ventes réelles (data/ventes/ventes.csv, 80 en France) | repères codés en dur retirés de modeles.json, calcul dans vroum_lib/ventes.py, réutilisé par site/build.py | justesse de la revente : 27 modèles sur 30 ont un repère, 4 de niveau France ; écart médian ancien/nouveau 28 % sur 8 modèles | regard neuf : 4 lignes contrôlées sur la page du lot, conformes | verdict humain : en attente | décision : PR
## Échecs : 2026-12-10 | ventes françaises introuvables sans compte (Benzin.fr, Interenchères, Collecting Cars, CarJager masquent les prix) : 138 ventes sur 276 sont britanniques | à la place : saisie manuelle dans ventes.csv, niveau « dont Royaume-Uni » affiché, hypothèse des 25 % de conduite à droite recoupée (±20 % dans 4 cas sur 5)
<!-- date | avant /14 | après /14 | passes utiles | résultat au test | astuce -->
