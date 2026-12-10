# retours/chasseur-annonces.md
Rôle #28, boucle A du skill `amelioration-continue` sur la passe quotidienne (`python vroum.py quotidien`). Grille : `experts/collecte-annonces.md`. À fusionner dans `journal.md` par le rôle #32.

## Essais
2026-12-10 | passe quotidienne, tour 1 | relevé illisible toléré ; rapport en blocs de 3 lignes au lieu d'un tableau de 9 colonnes (9 Ko → 2,4 Ko pour 35 annonces) ; table `passes` ; tri eBay `newlyListed` ; doublon entre marchés eBay | regard neuf (agent sans contexte, essais réels) : couverture 5, fiabilité 5, justesse 5, lisibilité 6, respect 6, exploitable 6 | verdict humain : en attente | garder, tour 2
2026-12-10 | passe quotidienne, tour 2 | nouveautés comptées depuis la dernière passe terminée ; pannes réseau eBay converties ; CSV sans colonne `url` ou vide signalé ; notation répétée jusqu'à stabilité ; baisse seulement à devise égale ; rapport du matin non écrasé ; `nouvelles_ids` et `actives_par_pays` dans `passes` ; annonce eBay non déclarée disparue si la recherche était saturée ; annonces hors eBay inactives après 45 jours ; doublons probables et taux de bonnes affaires | notes de Claude, provisoires (pas de second regard neuf) : couverture 5, fiabilité 7, justesse 6, lisibilité 7, respect 6, exploitable 7 | verdict humain : en attente | garder ; arrêt de la boucle, les 3 axes sous 7 dépendent d'autres zones ou de fye

## Ce qui bloque les axes sous 7
- Couverture 5 : clés eBay de fye (#11), Espagne à 0 annonce (#9). Rien d'autre d'autorisé n'a d'API.
- Justesse 6 : une même annonce sous deux écritures d'adresse (http, www, paramètres) compte deux fois → normalisation à faire dans `importers.py` (#40, #12).
- Respect 6 → 7 (provisoire) : décision du 10/12/2026, déléguée par fye à un sous-agent Fable : annonce eBay disparue inactive à 3 jours, supprimée à 7 (`ebay.purger_disparues: true`). Risque accepté : moins de comparables, historique de prix perdu si suppression à tort. À revoir si la licence relue mot à mot dit autre chose. Non tranché : les § 9.5 et 8.1(d)(1) pourraient interdire d'utiliser des annonces eBay comme comparables de prix.

## Échecs
2026-12-10 | 4 tests écrits par l'auteur donnaient une fausse impression de solidité : passe interrompue, panne réseau, CSV à point-virgule et note instable n'étaient pas couverts | à la place : faire essayer l'outil par un agent sans contexte avant d'annoncer une note
2026-12-10 | rapport V1 : tableau de 9 colonnes, illisible sur téléphone, 31 annonces « Trop cher » détaillées | à la place : une phrase de tête, 3 lignes par annonce utile, le reste compté
2026-12-10 | une réplique « Prudence, marge 46 574 €, opportunité 100/100 » figurait parmi les annonces à regarder | à la place : rubrique à part « marge affichée mais risque élevé »

## Défauts trouvés hors de ma zone (signalés, non corrigés)
- `importers.importer_csv` : un prix « POA » ou « 8 000 » fait échouer tout le fichier ; « 7.500 » est lu 7,5 € ; séparateur point-virgule non reconnu (#40).
- `score.evaluer_tout` : le verdict change entre deux évaluations sans donnée nouvelle (190 2.5-16 de 1989 : +2 492 € puis −1 217 €) ; contourné dans la passe par une notation répétée (#41).
- Relevé du 10/12 : la Prelude 1993 de Faverges est annoncée deux fois (9 000 € et 11 900 €) ; 6 annonces hors FR/UK/ES notées sans pays connu.

## Prochain gain
Un vrai appel eBay dès que les clés sont là : vérifier filtres, `category_ids`, quotas, puis mesurer les annonces par pays sur 7 jours.
