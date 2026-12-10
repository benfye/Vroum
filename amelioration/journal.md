# journal.md
Une ligne par entrée, dans sa rubrique, la plus récente en bas. Ne pas ajouter de nouveau titre `##`.
## Essais
<!-- date | sujet | levier changé | notes par axe | regard neuf | verdict humain | décision -->
2026-12-10 | V1 aperçu, 35 annonces Car & Classic (Prelude, 190) | première version | marge, risque, fiches | regard neuf : non fait (provisoire) | verdict humain : en attente | garder
2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
2026-12-10 | publication GitHub Pages (workflow, PR #33 puis #52) | tour 1 : retrait de configure-pages (déploiement en échec), contrôle du dossier public avant mise en ligne, relecture de la page en ligne, docs/publication.md | avant → après : confidentialité 7 → 8, fiabilité 3 → 7, fraîcheur 7 → 7, coût 7 → 7, prise en main 5 → 7 (provisoire : déploiement réel non vu) | regard neuf (verificateur) : fiabilité et confidentialité 5 tant que `| tee` masquait le refus du contrôle → pipefail ajouté, numéros et e-mails déguisés couverts | verdict humain : en attente | garder ; prochain gain : annonces renouvelées chaque jour
2026-12-10 | onglet Acheteurs, tour 1 | écart compté chez l'acheteur + budget −25 % si volant à droite pour un acheteur FR/ES (constante de vroum_lib) | justesse 5 → 6,5 | regard neuf (sous-agent) : justesse 5,5 · honnêteté 6 · lisibilité 6 · utilité 6 · fiabilité 5 (5 plantages sur 17 saisies fautives) | verdict humain : en attente | tour 2 sur la fiabilité
2026-12-10 | onglet Acheteurs, tour 2, reporté sur la refonte (#53) | preparer() écarte ou neutralise une saisie fautive + devise inconnue non convertie + rendu hors de France non chiffré + travaux écrits sur la ligne | justesse 7 · honnêteté 7 (seules les demandes de 2026 restent) · lisibilité 6 · utilité 6 · fiabilité 7 (20 saisies fautives, 0 plantage) ; notes provisoires, sans second regard neuf | verdict humain : en attente | arrêt (fiabilité +2) ; niveau 6, reste lisibilité et utilité
## Échecs
<!-- date | ce qui a fait baisser la note | à la place -->
2026-12-10 | Prix de 205 GTI jugés « trop beaux » contre un repère de cote de voitures en bel état | alerte prix assouplie quand la revente vient d'un repère (confiance faible)
2026-12-10 | 190 2.5-16 Evolution (135 000 €) comptée comme comparable d'une 2.5-16 normale | version Evolution séparée, voitures modifiées exclues des comparables
2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part
2026-12-10 | workflow Pages fusionné sans avoir pu tourner : configure-pages refusé par le jeton, puis un `| tee` qui masquait le code d'erreur du contrôle | à la place : pas d'étape qui lit un réglage sans le droit, `set -o pipefail` devant tout tube dont le code compte, vérificateur avant la PR
2026-12-10 | onglet Acheteurs : devise inconnue convertie à 1 pour 1 (un budget en USD s'affichait en euros, avec un écart en couleur) | à la place : pas de taux, pas de chiffre ; « devise non convertie »
2026-12-10 | onglet Acheteurs : écart en vert sans les travaux (MR2 à +3 572 € avec 2 000 € de travaux) et au plein budget pour un volant à droite proposé en France | à la place : travaux écrits sur la ligne, budget baissé de la décote de vroum_lib
2026-12-10 | boucle menée sur une branche pendant qu'une refonte de la même page était fusionnée (#53) : un tour entier à reporter à la main | à la place : relire main avant chaque tour quand la fusion automatique est active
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
