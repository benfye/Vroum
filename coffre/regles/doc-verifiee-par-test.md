---
type: regle
domaine: documentation
source: amelioration/journal.md (Échecs du 2026-12-10), PR #35
date: 2026-12-10
statut: active
---
# Un chiffre de doc se vérifie par un test

**Règle** : une commande, un nombre (fiches, tests) ou un nom de fichier cité dans la doc est contrôlé par `tests/test_doc.py`, ou la doc renvoie à la source au lieu de la recopier.

**Pourquoi** : le défaut vu deux fois le 10/12/2026.
1. La commande de tests recopiée dans la doc est restée `python -m unittest tests/test_vroum.py` après le passage à toute la suite (PR #35, qui le signalait pour le CLAUDE.md) : le 10/12 au soir, le README la donnait encore, soit 1 fichier de tests sur 7.
2. Le README annonçait 30 puis 36 fiches modèles alors que `data/modeles.json` en contenait 31 puis 37, et sa liste de commandes oubliait `quotidien`.

**Comment vérifier** : `python -m unittest tests/test_doc.py`.
