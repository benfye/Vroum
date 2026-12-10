---
name: coffre-lecons
description: Tenir le coffre des leçons (coffre/) pour que la qualité monte dans la durée : relire règles, prompts et références avant de produire, noter chaque résultat même raté, enregistrer la note et les retours de l'humain, transformer une cause vue deux fois en règle, revue de fin de semaine. À utiliser avant et après toute production notée.
---

# Coffre des leçons

Structure et règles d'écriture : `coffre/README.md`. Modèles : `coffre/_modeles/`. La boucle d'amélioration elle-même : skill `amelioration-continue`.

## 1. Avant de produire
1. Règles actives du domaine : `grep -l 'statut: active' coffre/regles/*.md` puis celles dont `domaine` vaut le domaine visé ou `tous`. Les reporter dans « je veux / je ne veux pas » du prompt.
2. Un prompt qui a marché : `coffre/prompts/` (même `famille`, meilleure note d'abord). Partir de son tronc commun.
3. La référence (`coffre/references/`) : ses 3 traits mesurables.
4. Les résultats mal notés de la même catégorie (`grep -l '^note: [12]$' coffre/resultats/<categorie>/*.md`) : lire « ce qui a raté ».

## 2. Après
- Une note par résultat dans `coffre/resultats/<categorie>/` (modèle `Resultat`), **ratés compris** (verdict `refaire`).
- Remplir `prompt`, `reference`, `regles` (celles relues), `note_claude`.

## 3. Quand l'humain juge
- `note:`, `verdict: garder | refaire | référence`, son retour en une ligne datée.
- Comparer à `note_claude` : l'écart se note au journal (Claude note en moyenne ~1 point trop sévèrement ; recalibrer sur l'humain).
- **Une cause vue deux fois devient une règle** : une ligne (la cause, pas le cas), montrée à l'humain, puis `coffre/regles/<nom>.md` (modèle `Regle`) liée aux résultats concernés.
- Un prompt bien noté deux fois → `coffre/prompts/` (modèle `Prompt`).
- Une image ou un lien envoyé par l'humain = une référence (modèle `Reference`, 3 traits mesurables, ce qu'on n'en garde pas).

## 4. Revue de fin de semaine
`coffre/revues/<AAAA-MM-JJ>.md` (modèle `Revue-hebdo`) : à noter, à refaire, règles créées, prompts promus, écart de calibrage. Résumer en 5 lignes à l'humain.

## Règles fixes
- Garder la méthode des références, jamais leur contenu.
- Préférer le réel au synthétique quand l'humain l'a demandé (ex. vrais enregistrements plutôt que sons générés).
- Les notes du coffre passent par une tâche et une PR.
