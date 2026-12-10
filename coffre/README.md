# Coffre des leçons (Obsidian ou simple dossier Markdown)

Le coffre garde **chaque résultat noté**, **chaque retour de l'humain** et **les règles qui en sortent**, pour que la qualité monte dans la durée au lieu de repartir de zéro à chaque session. On peut ouvrir le dépôt entier comme coffre Obsidian (graphe, tableaux), mais tout reste du Markdown lisible par Claude et sur GitHub.

```
coffre/
  resultats/<categorie>/   une note par production (même ratée), modèle Resultat
  regles/                  une règle par fichier, modèle Regle
  prompts/                 prompts qui ont eu 4-5/5 deux fois, modèle Prompt
  references/              ce qu'on imite (3 traits mesurables), modèle Reference
  revues/                  une revue par semaine, modèle Revue-hebdo
  _modeles/                les modèles ci-dessous
```
Les experts, méthodes et le journal de la boucle sont dans `amelioration/` (skill `amelioration-continue`) ; le coffre peut les lier.

## Règles du coffre (inspirées de Steph Ango, « How I use Obsidian »)
- **Un seul coffre** : le dépôt. Markdown standard, plugins de base seulement.
- **Dates `AAAA-MM-JJ`** partout.
- **Dossiers au pluriel**, propriétés courtes réutilisées partout (`categorie`, `note`, `date`, `statut`).
- **Des liens partout** : un résultat cite sa référence, ses règles, son prompt ; une règle cite le résultat qui l'a fait naître.
- **Note de 1 à 5** sur chaque résultat (les micro-tests de la boucle se notent /10) ; les essais ratés ont leur note (verdict `refaire`) : c'est ce qui évite de refaire l'erreur.
- **Un modèle par type de note** : jamais de page blanche.
- **Revue chaque fin de semaine**, puis une revue du mois.
- Les notes passent par une tâche et une PR comme tout fichier.
