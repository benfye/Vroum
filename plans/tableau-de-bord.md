# Plan : tableau de bord achat-revente (tâche #55)

Objectif : faire du site Vroum le tableau de bord de fye et Jerem pour tout le parcours (repérer, évaluer, acheter, rapatrier, immatriculer, remettre en état, revendre, compter). Besoins et sources : `docs/tableau-de-bord/carte-des-besoins.md`.

## La contrainte qui décide de tout
La page GitHub Pages est publique. Deux étages :
- **Public** (site statique, `site/`) : annonces, classement, risques, guide de la loi et listes de contrôle. Rien sur nos voitures, nos prix négociés, les vendeurs ou nos comptes.
- **Privé** (lots 3, 4, 6) : hypothèse retenue tant que fye n'a pas tranché : l'outil local (`vroum.py` + SQLite) lit et écrit des fichiers texte dans `data/suivi/` du dépôt privé, que fye et Jerem partagent par git. Jamais copié dans `_site/`. Autre voie possible : une page publique chiffrée par mot de passe (plus pratique sur téléphone, mais une fuite du mot de passe expose tout).

## Changement de cap du 10/12/2026 (fye)
« Il faut un dashboard de gestion, pas juste une page qui récupère les annonces. » La gestion passe donc en premier : la première PR livre la page `site/gestion.html` (suivi par étape, fiche par voiture, dépenses, vente, journal, comptes, solde entre associés), en plus de la page des annonces à appeler. Choix d'architecture retenu : la page est publique mais vide de données ; chacun saisit dans son navigateur (localStorage) et partage par export et import d'un fichier, la version la plus récente de chaque voiture gagne. Raison : aucune donnée privée sur GitHub Pages, aucun compte à connecter, aucune dépendance. Limite connue : pas de synchronisation automatique entre fye et Jerem (lot 3, suite).

## Ordre des lots (priorité = valeur × risque évité ÷ effort ; chaque lot marche seul)

| Lot | Contenu | Étage | Zone de fichiers | Dépend de |
|---|---|---|---|---|
| 1 | Accueil du tableau de bord : annonces à traiter d'abord (priorité expliquée, risque à côté), ce qui a bougé entre deux relevés, prix d'achat maximum | public | `site/tableau.py`, `site/tableau_page.html`, `site/tableau.html`, `vroum_lib/priorite.py`, `tests/test_priorite.py` | rien |
| 2 | Guide « loi, papiers, arnaques » par étape, chaque règle sourcée et datée, « non vérifié » visible, listes de contrôle à cocher | public | `data/guide.json`, `site/guide.py`, `site/guide.html`, `tests/test_guide.py` | rien |
| 3 | Suivi par voiture : étapes, responsable, prochaine action, échéance, journal. **Première version livrée** (`site/gestion.*`). Suite : synchronisation entre associés sans échange de fichier, documents et photos par voiture, liste des papiers à cocher par pays | privé (navigateur) | `site/gestion.js`, `site/gestion_ui.js`, `site/gestion_page.html`, `site/gestion.py`, `tests/test_gestion.py`, `tests/gestion_test.js` | décision de fye sur la synchronisation |
| 4 | Comptes : coût réel contre estimé, bénéfice réalisé, argent immobilisé, jours en stock, bilan par modèle et pays, solde entre associés. **Première version livrée** avec le lot 3. Suite : parts réglables, export pour le comptable, TVA sur la marge par voiture | privé (navigateur) | mêmes fichiers | lot 3, #20 |
| 5 | Annonces à jour toutes seules : collecte quotidienne publiée, doublons, historique des relevés | public | workflow de collecte, `site/releves/` | #11 (clés eBay), #12 |
| 6 | À deux : notifications sans donnée sensible, canaux de revente | privé | à préciser | lot 3, #21 |
| 7 | Risques : historique officiel croisé (MOT, HistoVec), vraie ou fausse version par modèle | mixte | `vroum_lib/mot.py`, fiches | #13, #7, #14 |

Publication : `.github/workflows/pages.yml` génère et publie `tableau.html` et `gestion.html` ; `site/verifier_public.py` refuse une page du tableau de bord qui contiendrait des coordonnées, une photo ou des données de gestion.

## Boucle d'experts, par lot
Grille : `amelioration/experts/tableau-de-bord.md`. Six regards notent sur 10 (marchand, juriste-fiscaliste, comptable, designer, développeur, débutant). Trois tours au plus, arrêt quand tout est à 7. Un auditeur cherche ensuite les oublis. Notes et leçons dans `amelioration/journal.md` et `coffre/resultats/`.

## Fini quand
Lot 1 : la page se génère sans réseau, tests verts, les six regards à 7 ou plus, lisible à 375 px sans défilement horizontal.
