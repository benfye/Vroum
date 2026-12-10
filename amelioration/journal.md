# journal.md
Une ligne par entrée, dans sa rubrique, la plus récente en bas, avec sa source (PR ou fichier). Ne pas ajouter de nouveau titre `##` : `tests/test_doc.py` le refuse.
## Essais
<!-- date | sujet | levier changé | notes par axe | regard neuf | verdict humain | décision -->
2026-12-10 | V1 aperçu, 35 annonces Car & Classic (Prelude, 190) | première version | marge, risque, fiches | regard neuf : non fait (provisoire) | verdict humain : en attente | garder
2026-12-10 | site V3 | photos + bénéfice vs marché FR + filtre 9 000 € | lisibilité meilleure offre 7, clarté du pourquoi 7, confiance 6 (repères FR peu nombreux), sobriété 7 | regard neuf : passe à part, barre d'échelle redondante avec les 3 cases → retirée | verdict humain : en attente | décision : publié
2026-12-10 | repères de revente calés sur 276 ventes réelles (data/ventes/ventes.csv, 80 en France), PR #47 | repères codés en dur retirés de modeles.json, calcul dans vroum_lib/ventes.py, réutilisé par site/build.py | justesse de la revente : 27 modèles sur 30 ont un repère, 4 de niveau France ; écart médian ancien/nouveau 28 % sur 8 modèles | regard neuf : 4 lignes contrôlées sur la page du lot, conformes | verdict humain : en attente | décision : fusionné
2026-12-10 | une seule chaîne de calcul, PR #34 | site/build.py sans aucun chiffre, tout passe par vroum_lib/offres.py | fiabilité : 31 annonces avant et après, même ordre, 1 seule change de plus de 1 € (Prelude 4WS, −3 194 € → −2 885 €) | regard neuf : non fait | verdict humain : en attente (3 choix à valider dans la PR) | décision : fusionné
2026-12-10 | frais d'import vérifiés sur sources officielles, PR #27, docs/baremes-import.md | chaque frais comparé à sa source datée | coût rendu : 3 écarts corrigés (FFVE 75 → 90 €, carte grise forfait 350 € → barème par CV, contrôle technique UK 80 € ajouté), le reste confirmé ou écrit « non vérifié » | regard neuf : non fait | verdict humain : en attente | décision : fusionné
2026-12-10 | tests, PR #35 | 9 → 223 tests sans toucher au code | fiabilité : 19 modifications volontaires du calcul toutes détectées ; une trentaine de défauts du code relevés (#38 à #41) | regard neuf : non fait | verdict humain : en attente | décision : fusionné
2026-12-10 | onglet Acheteurs V1.1, PR #48, coffre/resultats/acheteurs-v1.md | classes CSS dédiées au lieu de « dernier span » | lisibilité : débordement nul à 375 et 1 100 px | regard neuf : non fait | verdict humain : en attente | décision : fusionné
2026-12-10 | documentation et journal, tour 1 (expert : experts/documentation.md) | test de doc + corrections du README, renvois, 2 règles | avant : exactitude 4 (5 affirmations fausses relevées), prise en main 6, complétude 5, orientation 5, journal 5 ; après, regard neuf : exactitude 6 (3 fausses sur 20), prise en main 7, complétude 6, orientation 6, journal 5 | regard neuf : sous-agent sans contexte, installation rejouée, 0 commande en échec | verdict humain : en attente | tour 2
2026-12-10 | documentation et journal, tour 2 | les 3 affirmations fausses et 5 oublis du regard neuf corrigés, journal remis en rubriques et sourcé, test contre les titres en trop | exactitude 7, prise en main 7, complétude 7, orientation 7, journal 7 (provisoire, pas de second regard neuf) | regard neuf : celui du tour 1 | verdict humain : en attente | décision : PR, arrêt (cible atteinte)
2026-12-10 | publication GitHub Pages (workflow, PR #33 puis #52) | tour 1 : retrait de configure-pages (déploiement en échec), contrôle du dossier public avant mise en ligne, relecture de la page en ligne, docs/publication.md | avant → après : confidentialité 7 → 8, fiabilité 3 → 7, fraîcheur 7 → 7, coût 7 → 7, prise en main 5 → 7 (provisoire : déploiement réel non vu) | regard neuf (verificateur) : fiabilité et confidentialité 5 tant que `| tee` masquait le refus du contrôle → pipefail ajouté, numéros et e-mails déguisés couverts | verdict humain : en attente | garder ; prochain gain : annonces renouvelées chaque jour
## Échecs
<!-- date | ce qui a fait baisser la note | à la place -->
2026-12-10 | Prix de 205 GTI jugés « trop beaux » contre un repère de cote de voitures en bel état | alerte prix assouplie quand la revente vient d'un repère (confiance faible)
2026-12-10 | 190 2.5-16 Evolution (135 000 €) comptée comme comparable d'une 2.5-16 normale | version Evolution séparée, voitures modifiées exclues des comparables
2026-12-10 | marge V2 incluait 2 000 € de travaux d'office → presque tout négatif | à la place : bénéfice avant travaux, travaux affichés à part
2026-12-10 | ventes françaises introuvables sans compte (Benzin.fr, Interenchères, Collecting Cars, CarJager masquent les prix) : 138 ventes sur 276 sont britanniques (PR #47) | à la place : saisie manuelle dans ventes.csv, niveau « dont Royaume-Uni » affiché, hypothèse des 25 % de conduite à droite recoupée (±20 % dans 4 cas sur 5)
2026-12-10 | repères de revente écrits à la main : 28 % d'écart médian avec les ventes conclues, jusqu'à 42 % (PR #47) ; la 190 E de Tigy passe d'affaire à −885 € avant travaux (PR #50) | repère = médiane des ventes conclues, plafond à 59 si fragile → règle
2026-12-10 | deux chaînes de calcul qui divergent : transport Espagne à 1 500 € sur le site, 900 € dans l'outil (PR #37, PR #34) | une seule source par constante, le site passe par vroum_lib
2026-12-10 | chiffres fiscaux écrits de mémoire : FFVE 75 € au lieu de 90, carte grise au forfait (PR #27) | source officielle datée pour chaque frais, sinon « non vérifié »
2026-12-10 | page Acheteurs qui déborde à 375 px, sélecteur CSS « dernier span » qui visait le titre (PR #48) | classes dédiées ; contrôler chaque page à 375 px avant de dire fini
2026-12-10 | déploiement Pages en échec sur main, étape que le jeton ne peut pas appeler, invisible avant fusion (PR #33, corrigé PR #52) | un workflow qui ne tourne que sur main se relit étape par étape contre les droits du job
2026-12-10 | 4 prix différents entre le relevé et la page relue, pages lues datant d'octobre (PR #45, coffre/resultats/risques/) | chaque relevé porte sa date ; revérifier le prix avant d'agir sur une annonce
2026-12-10 | demandes d'acheteurs : 4 sur 5 datées avaient plus d'un an (PR #44) | demandes de l'année seulement (PR #53)
2026-12-10 | doc fausse en 6 heures : commande de tests partielle (1 fichier sur 7), 36 fiches annoncées pour 37, `quotidien` absent de la liste des commandes (README) | tests/test_doc.py → règle
2026-12-10 | journal : entrées ajoutées en fin de fichier sous un titre « ## Essais : », deux fois (corrigé PR #26, revenu avec la PR #47) | test qui refuse tout titre hors des 5 rubriques
2026-12-10 | workflow Pages fusionné sans avoir pu tourner : configure-pages refusé par le jeton, puis un `| tee` qui masquait le code d'erreur du contrôle | à la place : pas d'étape qui lit un réglage sans le droit, `set -o pipefail` devant tout tube dont le code compte, vérificateur avant la PR
## Calibrage
<!-- date | ma note | sa note | écart | correction -->
## Règles
<!-- cause vue 2 fois : règle | source | date -->
Revente = ventes conclues, jamais un prix affiché ni une cote ; repère fragile plafonné | coffre/regles/revente-ventes-conclues.md (205 GTI, PR #47, PR #50) | 2026-12-10
Un chiffre, une commande ou un fichier cité dans la doc est vérifié par un test | coffre/regles/doc-verifiee-par-test.md (README, PR #35) | 2026-12-10
Le journal n'a que ses 5 rubriques ; une entrée = une ligne dans sa rubrique | PR #26, PR #47, tests/test_doc.py | 2026-12-10
## Prompts
<!-- date | avant /14 | après /14 | passes utiles | résultat au test | astuce -->

## Décisions
<!-- date | question | options en conflit | décision du sous-agent Fable et raisons (sources) | issue -->
