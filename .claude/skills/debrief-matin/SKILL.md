---
name: debrief-matin
description: Point du matin sur le dépôt (dernières 24 h) : ce qui attend une décision, ce qui est cassé ou abandonné, ménage sans risque. Ne publie que s'il y a quelque chose à faire.
---

# Débriefing du matin (seulement si besoin)

Depuis le dernier débriefing, sinon 24 h, pour toute l'équipe. Ne rien affirmer sans l'avoir lu.

## 1. Relever (lecture seule, peu d'appels)
- `scripts/coord.sh etat` (tâches et derniers 📍) et `scripts/controle.sh` (tâches qui traînent, zones qui se recoupent, PR en conflit ou en attente).
- PR ouvertes : contrôles rouges, conflit. Contrôle rouge sur `main`.
- Relais : tâches `relais` ou `relais-de-<login>`.

## 2. Garder seulement ce qui demande une action
- **À décider par fye** (3 au plus) : la question en une ligne, la réponse proposée.
- **Cassé** : contrôle rouge, PR en conflit, relais sans preneur depuis 24 h.
- **Abandonné** : tâche prise sans 📍 ni commit depuis 48 h, PR immobile depuis 3 jours. Verdict en une phrase : poursuivre (qui), pause (ce qui débloque) ou arrêter.
- Ce qui va bien ne se liste pas.

## 3. Ménage
- Tout de suite, sans risque : `scripts/arbo.sh`, label `relais` resté sur une tâche fermée, tâche ouverte dont la PR est fusionnée.
- Jamais seul : supprimer des fichiers ou des branches, toucher la zone d'un autre, secrets, réglages GitHub ou Discord. Le proposer dans le débriefing.

## 4. Publier
- Rien à décider, rien de cassé, rien d'abandonné : ne rien publier.
- Sinon, un commentaire sur la tâche « Débriefings du matin » (label `debrief`), 10 lignes au plus :
```
📍 Débriefing du JJ/MM : X à décider, Y cassé, Z abandonné.
**À décider** …
**Cassé** …
**Abandonné** …
**Ménage fait / proposé** …
```
- Un point déjà signalé et inchangé : « toujours ouvert depuis le JJ/MM » ; après trois matins sans réponse, le sortir.
