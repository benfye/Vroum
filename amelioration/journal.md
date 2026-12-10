# journal.md
Une ligne par entrée, dans sa rubrique, la plus récente en bas. Ne pas ajouter de nouveau titre `##`.
## Essais
<!-- date | sujet | levier changé | notes par axe | regard neuf | verdict humain | décision -->
2026-12-10 | V1 aperçu, 35 annonces Car & Classic (Prelude, 190) | première version | marge, risque, fiches | regard neuf : non fait (provisoire) | verdict humain : en attente | garder
2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
2026-12-10 | repères de revente calés sur 276 ventes réelles (data/ventes/ventes.csv, 80 en France) | repères codés en dur retirés de modeles.json, calcul dans vroum_lib/ventes.py, réutilisé par site/build.py | justesse de la revente : 27 modèles sur 30 ont un repère, 4 de niveau France ; écart médian ancien/nouveau 28 % sur 8 modèles | regard neuf : 4 lignes contrôlées sur la page du lot, conformes | verdict humain : en attente | décision : PR
2026-12-10 | revente sur ventes réelles, tour 1 (PR 47 fusionnée) | kilométrage de l'annonce contre km médian des ventes + fourchette dans la note | justesse 4 (écart médian estimé/réel 28 % → 26 %, cible 10 %), sources 5, couverture France 4, confiance lisible 7, fiabilité 7 | regard neuf (sous-agent marchand) : justesse 5, sources 5, couverture 4, confiance 6, fiabilité 5 ; 10 repères de version absurdes, biais −28 % sur ventes françaises ; auditeur : 10 oublis | verdict humain : en attente | tour 2
2026-12-10 | revente sur ventes réelles, tour 2 | retrait de la décote de négociation sur les repères de ventes ; ventes propres à une version même à 1 ou 2 ; saisie du CSV contrôlée ligne par ligne ; mesure passée par score.repere ; fenêtre glissante de 3 ans ; tableau régénérable | justesse 5 (écart 27 %, biais −10 % → −2 % sur France et Europe à gauche), sources 5, couverture France 4, confiance lisible 7, fiabilité 7 (provisoire, pas de second regard neuf) | arrêt : aucun levier de calcul ne fait passer l'écart sous 25 %, il faut des ventes françaises et une colonne carrosserie | verdict humain : en attente | PR
2026-12-10 | publication GitHub Pages (workflow, PR #33 puis #52) | tour 1 : retrait de configure-pages (déploiement en échec), contrôle du dossier public avant mise en ligne, relecture de la page en ligne, docs/publication.md | avant → après : confidentialité 7 → 8, fiabilité 3 → 7, fraîcheur 7 → 7, coût 7 → 7, prise en main 5 → 7 (provisoire : déploiement réel non vu) | regard neuf (verificateur) : fiabilité et confidentialité 5 tant que `| tee` masquait le refus du contrôle → pipefail ajouté, numéros et e-mails déguisés couverts | verdict humain : en attente | garder ; prochain gain : annonces renouvelées chaque jour
## Échecs
<!-- date | ce qui a fait baisser la note | à la place -->
2026-12-10 | Prix de 205 GTI jugés « trop beaux » contre un repère de cote de voitures en bel état | alerte prix assouplie quand la revente vient d'un repère (confiance faible)
2026-12-10 | 190 2.5-16 Evolution (135 000 €) comptée comme comparable d'une 2.5-16 normale | version Evolution séparée, voitures modifiées exclues des comparables
2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part
2026-12-10 | ventes françaises introuvables sans compte (Benzin.fr, Interenchères, Collecting Cars, CarJager masquent les prix) : 138 ventes sur 276 sont britanniques | à la place : saisie manuelle dans ventes.csv, niveau « dont Royaume-Uni » affiché, hypothèse des 25 % de conduite à droite recoupée (±20 % dans 4 cas sur 5)
2026-12-10 | décote de négociation de 0,92 appliquée à des prix déjà conclus : biais médian de −10 % sur les ventes France et Europe | à la place : pas de décote sur un repère calculé depuis des ventes
2026-12-10 | version sans 3 ventes estimée par base × écart de version alors que le fichier avait 1 ou 2 ventes de cette version (Delta Evo 37 657 € pour des ventes à 119 600 €) | à la place : les ventes de la version d'abord, marquées fragiles
2026-12-10 | carrosseries mélangées dans une clé de version (306 « base » = 3 cabriolets, E36 328i = cabriolets 320i) | non corrigé : demande une colonne carrosserie et des clés plus fines dans data/modeles.json
2026-12-10 | leviers sans effet sur l'écart estimé/réel : majoration de 15 % des prix hors frais (25 %, taux non sourcé), lignes page seules (31 %), sans frais inconnu (28 %) | ne pas les refaire sans taux de frais sourcés par maison
2026-12-10 | workflow Pages fusionné sans avoir pu tourner : configure-pages refusé par le jeton, puis un `| tee` qui masquait le code d'erreur du contrôle | à la place : pas d'étape qui lit un réglage sans le droit, `set -o pipefail` devant tout tube dont le code compte, vérificateur avant la PR
## Calibrage
<!-- date | ma note | sa note | écart | correction -->
## Règles
<!-- cause vue 2 fois : règle | source | date -->
Mesurer ce que l'utilisateur voit (score.repere), pas un calcul intermédiaire : la première mesure (26 %) ignorait la décote et repere_fr | regard neuf et auditeur, PR 47 | 2026-12-10
## Prompts

## Essais : 2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
## Échecs : 2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part
<!-- date | avant /14 | après /14 | passes utiles | résultat au test | astuce -->
