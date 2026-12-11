---
name: coffre-lecons
description: Relire les règles du coffre (coffre/regles/) avant de produire un résultat noté, et transformer une cause vue deux fois ou une note de fye en règle durable.
---

# Coffre des leçons (version économe)

Le coffre (`coffre/`, voir `coffre/README.md`) garde seulement ce qui dure : règles, résultats notés par fye, références qu'il envoie.

## Avant de produire
`grep -l 'statut: active' coffre/regles/*.md`, puis lire seulement les règles dont `domaine` vaut le domaine visé ou `tous`. Ne pas parcourir le reste du coffre.

## Quand fye juge un résultat
- Une note dans `coffre/resultats/<categorie>/` (modèle `coffre/_modeles/Resultat.md`) : sa note, son verdict (`garder`, `refaire`, `référence`), son retour en une ligne datée.
- Une image ou un lien qu'il envoie comme modèle : `coffre/references/` (modèle `Reference`, 3 traits mesurables).

## Quand une cause revient
Une cause vue deux fois devient une règle : une ligne (la cause, pas le cas) dans `coffre/regles/<nom>.md` (modèle `Regle`) et dans la rubrique Règles de `amelioration/journal.md`.

## Ce qu'on n'écrit plus (fye, 10/12/2026)
Pas de note pour chaque essai que fye n'a pas jugé, pas de revue hebdomadaire sauf demande, pas de décision ici : les décisions vont dans l'issue GitHub. Les notes du coffre passent par une tâche et une PR.
