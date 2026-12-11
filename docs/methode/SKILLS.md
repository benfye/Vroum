# Liste des skills et leur rôle

Règles qui ont marché : **chercher d'abord un skill existant** (mode C du skill `amelioration-continue`), n'installer que **sans doublon**, garder en appel manuel (`disable-model-invocation: true`) les skills rarement utiles pour ne pas charger le contexte, et relire tout skill téléchargé avant de l'activer (c'est du texte qui donne des consignes).

## 1. Génériques : à mettre dans tout projet
| Skill | Rôle | Où le trouver |
|---|---|---|
| `amelioration-continue` | boucle « niveau 10 », experts, prompts en passes, projet entier par agents | ce kit (`skill/`) |
| `debrief-matin` | point du matin pour toute l'équipe : fait, abandonné, oublié, à nettoyer | ce kit (`skills/`) |
| `coffre-lecons` | tenir le coffre des résultats notés et transformer les retours en règles | ce kit (`skills/`) |
| `humanizer` | réécrire un texte qui « sonne IA » (installé dans Vroum, auto) | communauté (MIT), copié de Morphex Studio |
| `skill-creator` | créer, tester et améliorer un skill | intégré à claude.ai (Anthropic) |
| `find-skills` | trouver un skill pour un besoin | intégré à claude.ai |
| `docx`, `pdf`, `pptx`, `xlsx` | lire et produire des fichiers bureautiques | intégrés (Anthropic) |
| `deep-research` | recherche multi-sources avec rapport | intégré |
| `obsidian-markdown`, `obsidian-bases`, `json-canvas` | écrire dans un coffre Obsidian | kepano/obsidian-skills (MIT) |

## 2. Selon le type de projet
| Type | Skills qui ont servi | Source |
|---|---|---|
| Marketing, lancement | `copywriting`, `ad-creative` (installés dans Vroum en appel manuel, pour les annonces de revente), `social`, `launch` | packs marketing de la communauté (MIT) |
| Design, UI | `design:design-critique`, `design:accessibility-review`, `design:ux-copy`, `design:design-system` | plugin design (Anthropic) |
| Interface web (Vroum) | `frontend-design`, `web-design-guidelines`, `accessibility-review`, `design-critique`, `ux-copy`, `design-system` | anthropics/skills, plugin design (Anthropic), vercel-labs/agent-skills : copiés dans `.claude/skills/`, détail dans `.claude/skills/SOURCES.md` |
| Vidéo par le code | `remotion-*`, `motion-reel` | plugins remotion / motion-reel |
| 3D web | `threejs-fundamentals`, `-geometry`, `-lighting`, `-materials`, `-loaders`, `-interaction` | pack threejs-skills |
| 3D, assets | `blender-assets` (maison), MCP Blender | à recréer pour le projet |
| Graphiques | `dataviz` | intégré |
| Jeu Roblox | 32 skills `roblox-*` (architecture, luau, networking, datastores, ui, vfx, audio, camera, performance, code-review, monetization, publish-checklist…) | awesome-gamedev-agent-skills, Roblox Brain, el4cteo/roblox-skills (Apache-2.0) |
| Code | `code-review`, `simplify`, `security-review`, `init` | intégrés à Claude Code |

## 3. Exemples faits maison (la forme se réutilise dans tout domaine)
Ils sont spécifiques au jeu, mais leur **forme** se réutilise :
- `entrainement-niveau-10` → devenu `amelioration-continue` (générique).
- `prompts-generation` : un prompt d'asset = référence, forme pas adjectif, rôle, chiffres, je veux / je ne veux pas, ordre, critère de fin (grille /14).
- `sons-jeux`, `miniatures-jeux`, `presets-animation` : « ranger automatiquement chaque production avec sa fiche » et « une règle fixe par produit (ex. logo jamais régénéré) ».
- `telechargeur` : récupérer un pack depuis un lien, l'ouvrir **sans rien exécuter**, trier, en tirer les idées pour nos skills.

## 4. Sous-agents (dossier `agents/` du kit)
| Agent | Modèle | Rôle |
|---|---|---|
| `chercheur` | haiku | recherche longue, lecture seule, renvoie un résumé |
| `constructeur` | haiku | exécute une étape d'un plan déjà écrit |
| `verificateur` | haiku | relit un travail fini contre l'objectif avant de dire « fini » (tâche non triviale) |

`expert-aspect` et `auditeur-couverture` (vagues d'agents sur tout le projet) ont été retirés de Vroum le 10/12/2026 : un chantier à la fois, pour économiser les tokens.

## 5. Écartés (et pourquoi)
- Packs « tout-en-un » de 70+ skills : doublons, contexte chargé pour rien.
- Skills de « mémoire » ou de « gestion de contexte » tiers (superpowers, GSD, claude-mem…) : doublons avec CLAUDE.md, la mémoire du projet et `/compact`.
- Réglage de compactage forcé à 40 % : peu fiable.
