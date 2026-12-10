# Plan : tableau de bord achat-revente (tâche #55)

Objectif : faire du site Vroum le tableau de bord de fye et Jerem pour tout le parcours (repérer, évaluer, acheter, rapatrier, immatriculer, remettre en état, revendre, compter). Besoins et sources : `docs/tableau-de-bord/carte-des-besoins.md`.

## La contrainte qui décide de tout
La page GitHub Pages est publique. Deux étages :
- **Public** (site statique, `site/`) : annonces, classement, risques, guide de la loi et listes de contrôle. Rien sur nos voitures, nos prix négociés, les vendeurs ou nos comptes.
- **Privé** (lots 3, 4, 6) : hypothèse retenue tant que fye n'a pas tranché : l'outil local (`vroum.py` + SQLite) lit et écrit des fichiers texte dans `data/suivi/` du dépôt privé, que fye et Jerem partagent par git. Jamais copié dans `_site/`. Autre voie possible : une page publique chiffrée par mot de passe (plus pratique sur téléphone, mais une fuite du mot de passe expose tout).

## Ordre des lots (priorité = valeur × risque évité ÷ effort ; chaque lot marche seul)

| Lot | Contenu | Étage | Zone de fichiers | Dépend de |
|---|---|---|---|---|
| 1 | Accueil du tableau de bord : annonces à traiter d'abord (priorité expliquée, risque à côté), ce qui a bougé entre deux relevés, prix d'achat maximum | public | `site/tableau.py`, `site/tableau_page.html`, `site/tableau.html`, `vroum_lib/priorite.py`, `tests/test_priorite.py` | rien |
| 2 | Guide « loi, papiers, arnaques » par étape, chaque règle sourcée et datée, « non vérifié » visible, listes de contrôle à cocher | public | `data/guide.json`, `site/guide.py`, `site/guide.html`, `tests/test_guide.py` | rien |
| 3 | Suivi par voiture : 9 étapes, responsable, prochaine action, échéances, notes et décisions, documents | privé | `vroum_lib/suivi.py`, `data/suivi/`, `web/suivi.html`, `tests/test_suivi.py` | choix de l'étage privé |
| 4 | Comptes : coût réel contre estimé, marge réalisée, trésorerie immobilisée, jours en stock, bilan par modèle et source, solde entre associés | privé | `vroum_lib/comptes.py`, `web/comptes.html`, `tests/test_comptes.py` | lot 3, #20 |
| 5 | Annonces à jour toutes seules : collecte quotidienne publiée, doublons, historique des relevés | public | workflow de collecte, `site/releves/` | #11 (clés eBay), #12 |
| 6 | À deux : notifications sans donnée sensible, canaux de revente | privé | à préciser | lot 3, #21 |
| 7 | Risques : historique officiel croisé (MOT, HistoVec), vraie ou fausse version par modèle | mixte | `vroum_lib/mot.py`, fiches | #13, #7, #14 |

Publication des pages des lots 1 et 2 : une ligne dans `.github/workflows/pages.yml` (fichier système, PR à part après la PR 52 qui le corrige).

## Boucle d'experts, par lot
Grille : `amelioration/experts/tableau-de-bord.md`. Six regards notent sur 10 (marchand, juriste-fiscaliste, comptable, designer, développeur, débutant). Trois tours au plus, arrêt quand tout est à 7. Un auditeur cherche ensuite les oublis. Notes et leçons dans `amelioration/journal.md` et `coffre/resultats/`.

## Fini quand
Lot 1 : la page se génère sans réseau, tests verts, les six regards à 7 ou plus, lisible à 375 px sans défilement horizontal.
