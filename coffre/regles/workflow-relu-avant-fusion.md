---
type: regle
domaine: publication
source: amelioration/journal.md (Échecs du 2026-12-10), PR #33, PR #52, PR #57
date: 2026-12-10
statut: active
---
# Un workflow qui ne tourne que sur main se relit avant fusion

**Règle** : avant de fusionner un workflow qui ne se déclenche que sur `main`, relire chaque étape contre les droits du job (`permissions`) et mettre `set -o pipefail` devant tout tube dont le code de sortie compte.

**Pourquoi** : le défaut vu deux fois le 10/12/2026 sur la publication Pages.
1. `actions/configure-pages` refusé par le jeton du job (`contents: read`) : déploiement en échec, visible seulement après fusion (PR #33, corrigé par la PR #52).
2. Un `| tee` masquait le code d'erreur du contrôle du dossier public : le refus ne bloquait pas la mise en ligne (PR #57).

**Comment vérifier** : relecture par le sous-agent `verificateur` avant la PR ; après fusion, lire le résultat du premier passage du workflow.
