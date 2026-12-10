# Connecteurs et outils pour un nouveau projet

> Pour Vroum : GitHub, dossier du PC, navigateur intégré (pour lire une annonce que le cloud ne voit pas, sans extraction automatique) et recherche web sont les seuls utiles aujourd'hui. ElevenLabs, Canva et les MCP de logiciels métier sont sans objet tant que le projet ne fait pas de visuels.

Ce qui nous a vraiment servi, dans l'ordre d'utilité. Coût 0 € sauf mention.

## À brancher dès le départ
1. **GitHub** (dépôt + `gh`) : le code et la mémoire du projet. Une tâche = une issue, une branche et une PR par tâche, fusion auto quand les contrôles sont verts. Attention aux minutes d'Actions (voir plus bas).
2. **Accès au PC (dossier connecté) + navigateur intégré de Claude** : lire et ranger les fichiers locaux, ouvrir les pages que le cloud ne voit pas (vidéos Instagram/TikTok analysées image par image, sites qui bloquent le proxy). Remote Control quand il faut lancer un logiciel du PC.
3. **Google Drive** : un dossier partagé d'équipe pour les gros fichiers et ce qui ne va pas dans Git. Un seul éditeur par fichier.
4. **Recherche web** (WebSearch / WebFetch) : l'étape « devenir expert » en dépend. Chercher dans les forums du métier, pas seulement les blogs.
5. **Discord avec webhook** (gratuit) : notifications de l'équipe (tâche prise, PR fusionnée, relais). L'URL du webhook va dans un secret, jamais dans le chat.

## Selon le projet
- **ElevenLabs** : images et planches de référence, voix. Pour les bruitages d'interface, prendre de vrais enregistrements (banques CC0 type Kenney, Freesound) : le synthétique a été rejeté.
- **Claude Docs / Artifacts** : plans, rapports, aperçus HTML partageables.
- **Le MCP du logiciel métier** (ex. Blender, l'éditeur du moteur de jeu, DaVinci Resolve) : Claude teste dans le vrai outil au lieu de deviner.
- **Canva** : visuels marketing rapides.
- **Obsidian** : ouvrir le dépôt comme coffre pour lire les fiches expert, méthodes et échecs (skills `obsidian-markdown`, `obsidian-bases`, `json-canvas`).

## Skills utiles partout
- `amelioration-continue` (ce kit) : la boucle niveau 10.
- `skill-creator` et `find-skills` : créer ou trouver un skill au lieu de tout réécrire.
- `humanizer` : retirer le ton « IA » d'un texte public.
- Skills marketing (copywriting, publicité, réseaux sociaux, lancement) si le projet se vend.
- Règle : on n'ajoute un skill que s'il ne fait pas doublon. Les gros paquets de skills « tout-en-un » ont été retirés.

## Sous-agents (dossier `agents/` du kit)
`chercheur`, `constructeur`, `verificateur` sur Haiku : les recherches longues et les étapes mécaniques restent chez eux, seul le résumé revient. Le `verificateur` sert aussi de « regard neuf » dans la boucle.

## Écartés (pour ne pas refaire l'essai)
- Connecteurs sans rapport avec le projet (cartes, santé, sport) : à désactiver dans le projet plutôt que déconnecter du compte.
- Outils payants « indispensables » : rien n'a été indispensable avant d'avoir passé les 3 premiers micro-tests. Budget 0 € jusque-là.
- Doublons de stockage (une 2e « mémoire » en plus de Drive et du dépôt).
