# Collecte Classic Driver depuis le PC

> **Abandonnée le 11/12/2026 (décision de fye)** : l'essai réel depuis le PC a aussi reçu le défi Cloudflare (#132). La source est coupée (`classicdriver.actif` à `false`) ; ce qui suit reste pour mémoire, si Classic Driver ouvre un jour l'accès.

**Pourquoi** : depuis le serveur cloud, l'API publique de Classic Driver répond par un défi anti-robot Cloudflare (HTTP 403, issue #130). Depuis une connexion domestique, elle répond normalement. Le PC lance donc la recherche ; la passe du matin dans le cloud importe le résultat.

**Chemin des données** : `scripts/collecte-pc.bat` lance `python vroum.py classicdriver`, qui écrit `data/releves/classicdriver_AAAA-MM-JJ.csv` (mêmes règles que la passe : années, budget, pays et modèles de `data/preferences.json`, une requête par seconde au plus, pas de photo). Le fichier est poussé sur la branche `releves-pc` (jamais sur `main`). La passe de 7 h 40 récupère `data/releves/` de cette branche et l'importe comme tout relevé ; la base partagée et le tableau de bord suivent.

## Installer une fois

1. Installer Python 3 (python.org, cocher « Add python.exe to PATH ») et Git for Windows.
2. Cloner le dépôt, par exemple dans `C:\Users\<toi>\Documents\vroum-depot` : `git clone https://github.com/benfye/Vroum.git vroum-depot`. Git demande de se connecter à GitHub la première fois (ton compte, qui peut pousser sur le dépôt).
3. Double-cliquer `scripts\collecte-pc.bat` pour un premier essai : il affiche le nombre d'annonces vues et gardées.

## Lancer chaque matin tout seul

Dans une invite de commandes, une fois (adapter le chemin) :

```
schtasks /Create /SC DAILY /ST 07:20 /TN "Vroum collecte Classic Driver" /TR "\"C:\Users\<toi>\Documents\vroum-depot\scripts\collecte-pc.bat\" auto"
```

7 h 20, pour que le relevé soit là avant la passe de 7 h 40. Le mot `auto` évite la pause finale. Le PC doit être allumé ; sinon le relevé est simplement repris le lendemain. Pour arrêter : `schtasks /Delete /TN "Vroum collecte Classic Driver"`.

## Problèmes

- `HTTP 403, défi anti-robot Cloudflare` : même le PC est bloqué (VPN ou trop de requêtes). Couper le VPN, attendre une heure.
- `git push` refusé : se reconnecter à GitHub (Gestionnaire d'identification Windows).
- `python` introuvable : réinstaller Python en cochant l'ajout au PATH.
