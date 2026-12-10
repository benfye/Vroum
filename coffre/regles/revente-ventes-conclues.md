---
type: regle
domaine: revente
source: amelioration/journal.md (Échecs du 2026-12-10), PR #47, PR #50
date: 2026-12-10
statut: active
---
# Revente : des ventes conclues, pas des prix affichés

**Règle** : un repère de revente vient de ventes réellement conclues (`data/ventes/ventes.csv`). Un repère fragile (moins de 5 ventes, ventes britanniques, versions mélangées) ne donne jamais « À creuser » à lui seul.

**Pourquoi** : le défaut vu deux fois le 10/12/2026.
1. Des 205 GTI jugées « trop belles » parce que le repère était une cote de voitures en bel état (journal, Échecs).
2. Les 8 repères écrits à la main s'écartaient des ventes réelles de 28 % en médiane, jusqu'à 42 % (PR #47) ; la 190 E de Tigy est passée de « bonne affaire » à une perte de 885 € avant travaux une fois recalculée (PR #50, `outputs/top-hebdo/2026-12-10.md`).

**Comment vérifier** : `python -m unittest tests/test_vroum.py` (tests des repères et du plafond à 59) ; dans un rapport, chaque revente dit sur combien de ventes elle repose.
