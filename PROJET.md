# PROJET.md : plan du dépôt (à ouvrir pour trouver un dossier, pas à chaque session)

## Le projet
- **Objectif en une phrase** : trouver les youngtimers en vente en France, au Royaume-Uni et en Espagne qui laissent une vraie marge une fois rendus en France, et écarter les annonces douteuses.
- **Pour qui** : fye (achat-revente à des collectionneurs).
- **Fini quand** : la grille 10 de `amelioration/experts/achat-revente-youngtimer.md` est atteinte (3 pays alimentés chaque jour, historique officiel vérifié automatiquement, marge calibrée sur des ventes réelles).

## Équipe et règles
`CLAUDE.md` (credo : ton, autonomie, axes, règles du métier), `COORDINATION.md` (tâches, relais, fusion), `preferences.md` (préférences du directeur).

## Où se trouve quoi
| Dossier | Contenu |
|---|---|
| `vroum.py`, `vroum_lib/`, `web/` | outil : CLI, calculs, serveur local |
| `site/` | page statique « Meilleures offres » (`build.py`), onglet Acheteurs (`acheteurs.py`), publiée par `.github/workflows/pages.yml` |
| `data/`, `exemples/` | fiches modèles, relevés, ventes réelles (`data/ventes/`), annonces d'exemple |
| `docs/` | barèmes d'import sourcés (`baremes-import.md`), logistique de rapatriement (`logistique/`), canaux de revente et leurs frais (`revente/canaux.md`), publication de la page (`publication.md`) |
| `outputs/top-hebdo/` | top hebdo des opportunités |
| `tests/` | `python -m unittest discover -s tests` |
| `amelioration/` | carte des aspects, fiches expert, journal ; retours des boucles (`retours/`) ; `methodes/` créé au premier besoin (skill amelioration-continue) |
| `coffre/` | résultats notés, règles, prompts, références, revues (skill coffre-lecons) |
| `recherche/` | méthode de recherche et analyse de références |
| `docs/methode/` | prompt à coller hors Claude Code, connecteurs, liste des skills |
| `plans/`, `outputs/` | un plan par tâche non triviale (`plans/`, créé au premier besoin), livrables |
| `scripts/` | coord.sh, setup.sh, controle.sh, arbo.sh |
| `.claude/` | agents, skills, settings (hooks) |

## Arborescence
<!-- ARBO:DEBUT (généré par scripts/arbo.sh, ne pas modifier à la main) -->
```
.claude/
  agents/
  skills/
.github/
  workflows/
amelioration/
  experts/
  fiches-sources/
  methodes/
  retours/
coffre/
  _modeles/
  prompts/
  references/
  regles/
  resultats/
  revues/
data/
  releves/
  ventes/
docs/
  logistique/
  methode/
  revente/
  tableau-de-bord/
exemples/
outputs/
  top-hebdo/
plans/
recherche/
scripts/
site/
  photos/
tests/
  fixtures/
vroum_lib/
web/
.equipe.conf
.gitattributes
.gitignore
CLAUDE.md
COORDINATION.md
PROJET.md
README.md
config.example.json
preferences.md
vroum.py
```
<!-- ARBO:FIN -->

## Mise en route d'une nouvelle machine
1. Installer Python 3.9+, `git`, `gh` (`gh auth login`), `jq`, et Claude Code.
2. Cloner le dépôt, ouvrir Claude Code à la racine : `setup.sh` se lance seul.
3. Dans un projet claude.ai (cloud), les hooks ne tournent pas : demander au Claude de lancer `scripts/setup.sh` au début de chaque fil.
