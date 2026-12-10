# journal.md
Une ligne par entrée, dans sa rubrique, la plus récente en bas. Ne pas ajouter de nouveau titre `##`.
## Essais
<!-- date | sujet | levier changé | notes par axe | regard neuf | verdict humain | décision -->
2026-12-10 | V1 aperçu, 35 annonces Car & Classic (Prelude, 190) | première version | marge, risque, fiches | regard neuf : non fait (provisoire) | verdict humain : en attente | garder
2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
2026-12-10 | publication GitHub Pages (workflow, PR #33 puis #52) | tour 1 : retrait de configure-pages (déploiement en échec), contrôle du dossier public avant mise en ligne, relecture de la page en ligne, docs/publication.md | avant → après : confidentialité 7 → 8, fiabilité 3 → 7, fraîcheur 7 → 7, coût 7 → 7, prise en main 5 → 7 (provisoire : déploiement réel non vu) | regard neuf (verificateur) : fiabilité et confidentialité 5 tant que `| tee` masquait le refus du contrôle → pipefail ajouté, numéros et e-mails déguisés couverts | verdict humain : en attente | garder ; prochain gain : annonces renouvelées chaque jour
## Échecs
<!-- date | ce qui a fait baisser la note | à la place -->
2026-12-10 | Prix de 205 GTI jugés « trop beaux » contre un repère de cote de voitures en bel état | alerte prix assouplie quand la revente vient d'un repère (confiance faible)
2026-12-10 | 190 2.5-16 Evolution (135 000 €) comptée comme comparable d'une 2.5-16 normale | version Evolution séparée, voitures modifiées exclues des comparables
2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part
2026-12-10 | workflow Pages fusionné sans avoir pu tourner : configure-pages refusé par le jeton, puis un `| tee` qui masquait le code d'erreur du contrôle | à la place : pas d'étape qui lit un réglage sans le droit, `set -o pipefail` devant tout tube dont le code compte, vérificateur avant la PR
## Calibrage
<!-- date | ma note | sa note | écart | correction -->
## Règles
<!-- cause vue 2 fois : règle | source | date -->
## Prompts

## Essais : 2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
## Échecs : 2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part
## Essais : 2026-12-10 | sources espagnoles (7 sites par le marque-page) + coûts Espagne | lecture par libellés du texte visible, transport par zone, CT selon ITV, rapport DGT | couverture des sources 6 (pages de test reconstituées, pas encore de capture réelle), coût rendu 6 (transport non officiel) | regard neuf : non fait | verdict humain : en attente | décision : PR
## Échecs : 2026-12-10 | « 1995 259.000 km » lu comme 995 259 000 km (l'espace pris pour un séparateur de milliers) | à la place : nombre espagnol sans espace comme séparateur
## Échecs : 2026-12-10 | les sites espagnols bloquent la lecture hors navigateur : JSON-LD et données cachées non vérifiés | à la place : on ne lit que le texte visible, et `garder_captures` enregistre de vraies captures pour les tests
## Essais : 2026-12-10 | repères de revente calés sur 276 ventes réelles (data/ventes/ventes.csv, 80 en France) | repères codés en dur retirés de modeles.json, calcul dans vroum_lib/ventes.py, réutilisé par site/build.py | justesse de la revente : 27 modèles sur 30 ont un repère, 4 de niveau France ; écart médian ancien/nouveau 28 % sur 8 modèles | regard neuf : 4 lignes contrôlées sur la page du lot, conformes | verdict humain : en attente | décision : PR
## Échecs : 2026-12-10 | ventes françaises introuvables sans compte (Benzin.fr, Interenchères, Collecting Cars, CarJager masquent les prix) : 138 ventes sur 276 sont britanniques | à la place : saisie manuelle dans ventes.csv, niveau « dont Royaume-Uni » affiché, hypothèse des 25 % de conduite à droite recoupée (±20 % dans 4 cas sur 5)
<!-- date | avant /14 | après /14 | passes utiles | résultat au test | astuce -->

## Décisions (tranchées par un sous-agent expert, consigne de fye du 10/12/2026)
2026-12-10 | CT français pour une voiture achetée en Espagne | conflit entre PR 27 (jamais de CT, contrôle UE accepté) et PR 46 (CT sauf ITV de moins de 6 mois) | décision de l'expert import : CT de 80 € compté par défaut ; exonéré seulement si l'ITV a 4 mois ou moins à la date de l'annonce (le contrôle doit avoir moins de 6 mois au dépôt de la carte grise : service-public F34300 ; reconnaissance UE : F16539). Seuil de 4 mois = hypothèse prudente (achat + transport + quitus) | #5, #9
## Essais : 2026-12-10 | Espagne, tour 1 de la boucle | prix (exclusions avant et après le montant, « contado » prime sur les données cachées), km (le plus grand), année (dates parasites retirées), 6 alertes propres à l'Espagne, listes refusées par défaut, sources à l'écran | avant → après : lecture 5 → 7 (18 → 35 cas justes sur 38), coût 6 → 7, risque 5 → 7, couverture 6 → 6, fiabilité 6 → 7 | regard neuf : sous-agent sans contexte, notes « avant » de lui, notes « après » de moi (provisoires) | verdict humain : en attente | décision : arrêt, la couverture ne montera qu'avec de vraies captures
## Échecs : 2026-12-10 | premier prix de la page pris pour le prix (acompte, facture, prix financé placé avant) : 10 prix faux sans avertissement sur 38 cas | à la place : exclusions par le mot voisin, et alerte « plusieurs prix » quand rien n'est étiqueté
## Échecs : 2026-12-10 | ITV supposée annuelle pour une matrícula histórica : contrôle technique oublié à tort | à la place : pas de déduction si « histórica » figure dans l'annonce
## Échecs : 2026-12-10 | restent faux : prix barré sans libellé (« 9.900 € 9.000 € »), bloc d'annonces voisines placé avant le prix | l'alerte « plusieurs prix » les signale, pas de correction sûre sans capture réelle
