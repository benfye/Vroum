# Retour : tests et intégration continue (boucle du 10-11/12/2026)

Rôle : ingénieur qualité logicielle. Objectif : une PR verte ne peut pas casser un calcul ni une commande sans qu'un test le dise.

## Grille ancrée
| Axe | 5 | 7 | 10 |
|---|---|---|---|
| Couverture | 70 % des lignes, points d'entrée non testés | 85 %, aucun module de calcul sous 90 %, CLI et serveur exécutés | 95 % et branches, JS compris |
| Détection des régressions de calcul | la moitié des régressions injectées passent | 8 sur 10 attrapées, fichier de référence sur vraies annonces | 10 sur 10, invariants (prix plus haut, marge jamais meilleure) |
| Défauts connus | liste ouverte, non corrigée | aucun plantage ni donnée fausse connu sans correction | zéro défaut ouvert, entrées hostiles testées |
| Fiabilité de la suite | dépend du jour ou du réseau | verte à 3 dates, hors ligne, ordre aléatoire | verte aussi sous Windows et Python 3.9 |
| Contrôle CI | un seul contrôle | compilation, construction du site, seuil de couverture | Windows, alerte quand `main` est rouge |
| Vitesse | moins de 60 s | moins de 10 s | moins de 2 s |

## Mesures
| Axe | Avant (10/12, PR #35 fusionnée) | Après ce tour | Preuve |
|---|---|---|---|
| Couverture | 6 (78,8 % des lignes, CLI à 0 %) | 6-7 (CLI exécutée de bout en bout, taux BCE testé) | module `trace` de la bibliothèque standard |
| Régressions de calcul | 5 (21 régressions injectées sur 39 passent) | 6 (CLI 3/3 et BCE 1/1 maintenant attrapées ; site et eBay inchangés) | mutations une par une |
| Défauts connus | 4 (une trentaine listés) | 7 (#38 à #41 corrigés avec un test par cas) | PR #88, #89, #91, #93 |
| Fiabilité | 7 (verte en 2027, 2028, 2031, `LC_ALL=C`, ordre aléatoire) | 7 | auditeur |
| Contrôle CI | 4 | 4 (rien changé, voir plus bas) | lecture des workflows |
| Vitesse | 10 (1 s) | 10 (3 s pour 390 tests) | `unittest` |

Notes provisoires : regard neuf fait par l'auditeur avant le tour, pas refait après. Niveau = 4 (contrôle CI).

## Ce qui a marché
- Écrire le test qui échoue avant la correction, puis vérifier qu'il échoue encore en remettant l'ancien fichier : 18 tests du score, 36 cas pour l'import, tous les cas du serveur.
- Mesurer l'effet sur les 61 annonces réelles du dépôt : score, 51 écarts entre passe 1 et passe 2 avant, 0 après, et le résultat final identique à l'ancien état stabilisé ; extraction, 0 kilométrage ni plaque changé.
- Injecter des régressions une par une pour juger la suite : 96 % de lignes couvertes dans `offres.py` n'attrapaient que 1 régression sur 8.
- Un worktree git par tâche (`git worktree add`), zones de fichiers disjointes : quatre corrections sans conflit entre elles.

## Ce qui n'a pas marché
- Quatre sous-agents lancés en même temps ont vidé le quota de 5 heures en quelques minutes et sont morts au milieu ; le travail a été repris à la main à partir de leurs fichiers à moitié écrits. À la place : un chantier à la fois, sous-agent seulement pour l'audit en lecture seule.
- Deux attentes écrites par un sous-agent étaient fausses (médianes recalculées à la main : 8 740 et 7 820, pas 9 200 et 8 280). Toujours refaire le calcul attendu.
- Un commit parti sans `server.py` après un `stash pop` en conflit : la CI l'a vu. Vérifier `git show --stat` avant de pousser.
- Le module `trace` confond `vroum_lib/server.py` avec `http/server.py` quand on lui donne `ignoredirs` : mesure à 0 %. Ne pas passer `ignoredirs`.

## Oublis de l'auditeur encore ouverts (par risque)
1. Calcul de la page publique : `offres.py` et `site/build.py` laissent passer 10 régressions sur 11. Il manque un fichier de référence sur vraies annonces et un test par règle.
2. Fusion automatique : elle n'exige que le contrôle `tests`. Ajouter au workflow `python3 -m compileall`, la construction du site hors ligne et un seuil de couverture, sans renommer le job `tests` (la fusion automatique cherche ce nom ; une matrice le renommerait).
3. Deux chaînes de calcul : sur les 31 offres du site, la revente diffère de plus de 10 % sur 13 et le verdict sur 5 (médiane des comparables contre repère de fiche).
4. Windows : un test attend le chemin `/tmp/v.db`, faux sous Windows avec Python 3.13 ; aucun job Windows.
5. JavaScript du marque-page et des pages : seule la réponse 200 est vérifiée. `node --check` et un aller-retour marque-page vers `depuis_capture` suffiraient.
6. Collecte eBay : 22 % de lignes, `collecter()` jamais exécutée ; simuler `ebay._requete` avec trois réponses.
7. Données : motifs des fiches non compilés par un test, fraîcheur de `site/index.html` non contrôlée.

## Prochain gain
Le contrôle CI (4/10) fixe le niveau : une PR sur `.github/workflows/tests.yml` avec compilation, construction du site et seuil de couverture, à fusionner à la main puisqu'elle touche au système.
