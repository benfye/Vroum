# methodes/risque-crible-annonces.md
Pour quoi : classer un lot d'annonces repérées avant d'y passer du temps.

Recette à copier
1. Lire la page complète de chaque annonce, jamais le résumé du relevé. Noter : prix, km et sa formule (« showing », « indicated »), plaque, type de vendeur, nombre de photos, puis rouille et soudures, sinistre, contrôle technique, compteur, import, modifications, papiers, paiement, immobilisation, historique.
2. Relever les codes de `vroum_lib/signaux.py` qui s'appliquent. Un signal absent du code se note `P:nom` avec un poids proposé, et se propose sur la tâche #14.
3. Risque = somme des poids positifs, plafonnée à 100. Les points rassurants déclarés par le vendeur s'affichent à part et ne baissent pas le risque sans document.
4. Classes : 50 et plus = prudence forte ; 20 à 49 = à vérifier ; moins de 20 = rien relevé, non vérifié.
5. Pour chaque annonce : une raison en une phrase et une question à poser au vendeur. Marquer « hypothèse » toute déduction.
6. Faire reclasser un échantillon de 12 annonces par un lecteur qui n'a pas vu le classement, et publier l'accord.
7. Livrer le tableau (Markdown) et le CSV dans `coffre/resultats/risques/`, avec la date de lecture et la liste des plaques à croiser.

Pourquoi ça marche : version 1 « au jugé » (4/10 en chiffrage) → version 2 avec poids et seuils (6/10) ; les dires du vendeur ne font plus tomber une annonce à zéro.

Sources : grille de `amelioration/experts/inspection-risque.md` ; crible du 2026-12-10.

Limites : sans historique officiel (MOT, HistoVec), l'axe « preuve » reste à 4/10. Les poids ne sont calés sur aucun achat réel.
