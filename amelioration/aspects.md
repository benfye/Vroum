# aspects.md
Type : outil de décision achat-revente (Python, SQLite, page statique) · référence : grille de `experts/achat-revente-youngtimer.md` · cible : 7 · vagues : 1 (mise à jour le 10/12/2026, 21 h)

Carte tenue par le chef de projet. Une ligne = un aspect = une ou plusieurs tâches GitHub. Zones exclusives : deux tâches prises en même temps ne partagent pas de fichier.

| Aspect | Expert (sous-agent) | Actuel | Visé | Priorité | Zone exclusive | Tâches | État |
|---|---|---|---|---|---|---|---|
| Une seule chaîne de calcul | dev-python | non mesuré | 7 | 1 | site/build.py, vroum_lib/score.py, config.py | #4 | fait (PR #34) |
| Coût rendu en France | expert-import | non mesuré | 7 | 1 | docs/baremes-import.md, `DEFAUT` | #5 | fait (PR #27, #58) |
| Revente estimée vs réelle | expert-cote | 5 (écart médian 27 % pour une cible de ±10 %, biais −2 %, 4 repères solides) | 7 | 1 | data/ventes/ | #6, #21 | #6 fait (PR #47, 276 ventes réelles) ; #21 à faire |
| Fiches modèles et repères | inspecteur-risque | non mesuré | 7 | 2 | data/modeles.json | #7 | en cours |
| Tests et CI | dev-python | 7 (263 tests) | 7 | 2 | tests/, workflow tests | #8 | fait (PR #35) |
| Sources Espagne | expert-sourcing | non mesuré | 7 | 2 | extract.py (ES), fixtures/es | #9 | PR #46 en cours de fusion (décision CT Espagne tranchée) |
| Onglet Acheteurs | expert-ux | 7 (coffre/resultats/acheteurs-v1.md) | 7 | 2 | site/acheteurs.* | #42 | fait (PR #44, #48, #53) |
| Rapatriement | expert-import | non mesuré | 7 | 2 | docs/logistique/ | #31 | comparatif fait (PR #37, #60) |
| Sources FR/UK (marque-page) | expert-sourcing | non mesuré | 7 | 2 | marque-page.js, extract.py (FR/UK) | #10 | à faire (Jerem) |
| Collecte eBay | expert-sourcing | non mesuré | 7 | 2 | ebay.py | #11 | à faire (fye : clés) |
| Doublons | dev-python | non mesuré | 7 | 2 | db.py, importers.py | #12 | à faire |
| Import CSV et capture | dev-python | non mesuré | 7 | 1 | importers.py | #40 | à faire (avant ou après #12) |
| Extraction km et plaque UK | expert-sourcing | non mesuré | 7 | 1 | extract.py (parse_km, parse_immat_uk) | #39 | à faire |
| Stabilité du score | dev-python | non mesuré | 7 | 1 | score.py | #41 | à faire (#4 fait ; question FFVE à trancher soi-même, décision notée dans l'issue) |
| Historique officiel (MOT) | inspecteur-risque | non mesuré | 7 | 2 | mot.py | #13 | à faire (fye : inscription) |
| Signaux d'alerte | inspecteur-risque | non mesuré | 7 | 2 | signaux.py, tests/test_signaux.py | #14 | à faire (Jerem) |
| Tableau de bord | expert-ux | non mesuré | 7 | 2 | web/index.html, ajouter.html | #15 | à faire |
| Page « Meilleures offres » et GitHub Pages | expert-ux | 6-7 (journal V3) | 7 | 2 | site/page.html, publication | #16 | publiée sur GitHub Pages (PR #33, #52, #57, #71) ; amélioration en cours |
| Publication | expert-ux | sans objet | — | 3 | — | #17 | fait : GitHub Pages (visible par qui a l'adresse) |
| Sécurité, données | dev-python | non mesuré | 7 | 2 | server.py | #18, #38 | à faire (une seule personne) |
| Processus d'achat | expert-import | non mesuré | 7 | 2 | docs/processus-achat.md | #19 | à faire (Jerem) |
| Marge réelle (achats suivis) | dev-python | non mesuré | 7 | 2 | db.py (table achats) | #20 | après #12 |
| Documentation, prise en main | dev-python | non mesuré | 7 | 3 | README.md | #22 | à faire (Jerem) |
| Suivi d'équipe | chef de projet | — | — | 3 | commentaires | #23, #24 | en place |
| Rôle : chasseur d'annonces | expert-sourcing | — | — | 1 | data/releves/ | #28 | permanent |
| Rôle : détection des risques | inspecteur-risque | — | — | 1 | coffre/resultats/risques/ | #29 | permanent |
| Rôle : top hebdo | expert-cote | — | — | 2 | outputs/top-hebdo/ | #30 | permanent |
| Rôle : logistique de rapatriement | expert-import | — | — | 2 | docs/logistique/ | #31 | permanent |
| Rôle : documentation et journal | chef de projet | — | — | 3 | amelioration/journal.md, coffre/ | #32 | permanent |

## Oublis trouvés (date, aspect, preuve)
- 10/12/2026, publication et accès téléphone : rien ne dit où la page est consultée → #17.
- 10/12/2026, boucle achat réel : aucune donnée de vraie marge → #20.

- 10/12/2026, une trentaine de défauts relevés par les tests de la PR #35 → #38 à #41, et #14 pour les signaux.

## Cohérence (conflits, arbitrage)
- 10/12/2026, CT pour une voiture d'Espagne : PR #27 (jamais) contre PR #46 (sauf ITV récente) → tranché par l'expert import (Fable) : compté sauf ITV de 4 mois ou moins (F34300). Voir journal, Décisions.
- `vroum_lib/db.py` : #12 avant #20.
