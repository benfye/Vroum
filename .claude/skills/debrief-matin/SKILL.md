---
name: debrief-matin
description: Débriefing du matin pour toute l'équipe d'un projet GitHub. Fait le point sur les dernières 24 h (fait, abandonné, erreurs oubliées), donne un verdict poursuivre/pause/arrêter, fait le ménage sans risque. À utiliser pour un débriefing, un point du matin, un ménage du projet ou la tâche planifiée du matin.
---

# Débriefing du matin

But : en moins de deux minutes de lecture, chaque membre sait ce qui s'est passé, ce qui traîne et ce qu'il faut décider. Rien d'abandonné, rien d'oublié, rien qui pourrira plus tard. Couvre **toute l'équipe** (tâches, PR, branches), depuis le dernier débriefing, sinon 24 h.

## 1. Relever les faits (lecture seule)
- Tâches : `scripts/coord.sh liste` et `etat`. Fermées et fusionnées sur la période (`gh api` `issues?state=closed&since=...`, `pulls?state=closed`).
- PR ouvertes : âge, contrôles, conflit avec `main`. Contrôles rouges sur `main`.
- Branches distantes déjà fusionnées, ou sans commit depuis 3 jours et sans PR.
- Relais : tâches `relais` / `relais-de-<login>`.
- Dépôt : `scripts/controle.sh --local`, `scripts/arbo.sh --check`, `TODO`/`FIXME` ajoutés, fichiers que rien ne cite.

Ne rien affirmer sans l'avoir lu ; sinon écrire « non vérifié ».

## 2. Classer
- **Fait** : par personne, une ligne par sujet.
- **Abandonné ou en panne** : prise sans 📍 ni commit depuis 48 h, PR immobile depuis 3 jours, relais depuis plus de 24 h, sans responsable depuis 7 jours. Verdict en une phrase : **poursuivre** (prochaine étape, qui), **pause** (ce qui débloque), **arrêter** (remplacée par quoi).
- **Erreurs oubliées** : contrôles rouges non traités, « à faire plus tard » jamais repris, « non testé » depuis 3 jours, accès ou clés à renouveler.
- **Fils de discussion** (si accessibles) : finis mais pas fermés, ou qui attendent une réponse (la question en une ligne + lien). Dix questions sur un sujet = une ligne avec la réponse proposée.
- **À supprimer** : branches fusionnées, doublons, orphelins, plans périmés, tâches de test.
- **Ce qui va pourrir** : doc qui ne dit plus ce que fait le code, deux fichiers qui font la même chose, réglage copié à plusieurs endroits, tâche planifiée qui échoue en silence, fichier qui grossit sans limite. Le risque en une phrase + la plus petite correction.

## 3. Remettre de l'ordre
- **Tout de suite** (sans risque, annulable) : `arbo.sh`, doc ou lien faux dans sa zone, label `relais` resté sur une tâche fermée, tâche restée ouverte alors que sa PR est fusionnée.
- **Une seule PR de ménage**, laissée ouverte pour le directeur : toute suppression, avec pour chaque fichier la preuve qu'il n'est cité nulle part.
- **Jamais, seulement proposé** : toucher la zone ou la branche d'un autre, fermer sa tâche, secrets, réglages GitHub/Discord, suppressions dans le Drive.

## Contre l'encombrement (tous les jours)
- Une question seulement si le choix change l'objectif ou ne peut pas être annulé ; sinon décider, faire, le dire.
- Plusieurs questions sur un sujet : une seule carte avec une option recommandée.
- Réponse reçue : fermer la carte. Travail fini : fermer le fil.

## 4. Publier
En commentaire sur la tâche « Débriefings du matin » (label `debrief`, à créer et s'assigner). Commencer par `📍` + une phrase (relayé sur Discord), puis, sans rubrique vide :

```
📍 Débriefing du JJ/MM : X choses faites, Y à décider, Z à nettoyer.
**Fait** (par personne)
**À décider** (verdict proposé et pourquoi)
**Erreurs oubliées**
**Fils à fermer / qui t'attendent**
**Ménage fait** / **Ménage proposé** (lien de la PR)
**À surveiller** (ce qui va pourrir)
```
25 lignes max. Les décisions du directeur en tête, trois au plus. Matin calme = deux lignes. Un point inchangé = « toujours ouvert depuis le JJ/MM » ; après trois matins sans réponse, le noter une fois « laissé sans suite » et le sortir.
