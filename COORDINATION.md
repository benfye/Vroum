# Coordination de l'équipe

Plusieurs personnes travaillent ici en même temps, chacune avec son propre Claude. Les Claude ne se parlent pas directement : ils se coordonnent par les **issues GitHub** du dépôt. Discord sert seulement à voir en direct ce qui se passe. Réglages : `.equipe.conf`.

## Équipe
| Personne | Login GitHub | Rôle |
|---|---|---|
| fye | `benfye` | Directeur, prioritaire |
| Jerem | `Jerem6-tech` | Membre |

## Le principe
- **Une tâche = une issue.** Elle dit l'objectif, la zone touchée (fichiers, dossiers, fichiers Drive) et quand c'est fini.
- **Une tâche prise = une issue assignée.** Seule la personne assignée (ou son Claude) y travaille.
- **Une tâche = une branche = une PR.** Personne ne pousse directement sur `main`.

## Rejoindre l'équipe (une fois par personne)
Au premier lancement, `scripts/setup.sh` fait poser deux questions à l'humain : est-il bien le compte GitHub détecté, accepte-t-il la coordination. Deux oui : `scripts/coord.sh rejoindre` l'inscrit au registre (issue `COORD_REGISTRE`). Sans cet accord, le Claude ne modifie rien.

## Avant de travailler (obligatoire pour chaque Claude)
1. `scripts/coord.sh liste` : ce qui est pris.
2. Pas d'issue ? `scripts/coord.sh creer "Titre" "Zone touchée"`.
3. La zone recoupe une tâche prise par quelqu'un d'autre : ne pas commencer, prévenir son humain.
4. `scripts/coord.sh prendre <n> "<branche>"` (échoue si quelqu'un l'a déjà).
5. Au début, en cas de blocage et à la fin (en poussant la branche) : `scripts/coord.sh avance <n> "où j'en suis"`. C'est ce que lit l'autre session, et ça part sur Discord.
6. Rester dans la zone annoncée ; si elle s'élargit, le dire sur l'issue avant.
7. Avant chaque push : `scripts/coord.sh verifier <n>`.
8. PR avec `Closes #<n>` : l'issue se ferme à la fusion.
9. Abandon : `scripts/coord.sh liberer <n> "où j'en suis"`.

Pas besoin d'issue pour lire ou répondre à une question. Il en faut une pour toute modification.

## Savoir où en est l'autre
`scripts/coord.sh etat` : qui a quoi et son dernier avancement (📍). le démarrage de chaque session affiche tes tâches et le nombre des autres ; lancer `etat` avant de toucher une zone proche de celle de l'autre. Pour poser une question à l'autre : un commentaire sur sa tâche + prévenir son humain.

## Confier une tâche à l'autre
`scripts/coord.sh confier "Titre" "Zone" <login> "détails"` : issue assignée au destinataire, label `a-faire-pour-<login>` (à créer une fois par membre). Garder la tâche courte et bien délimitée pour ménager les tokens de l'autre.

## Passage de relais (limite Claude atteinte)
- **Passer** : `scripts/coord.sh relais <n> "où j'en suis" "retour prévu"`. Labels `relais` + `relais-de-<login>`, commit et push de la branche de la tâche (jamais `main`).
- **Automatique** : quand la limite coupe une session Claude Code, le hook `StopFailure` (`.claude/settings.json`) lance `scripts/coord.sh relais-limite`. Le hook ne sait pas résumer : d'où l'importance des 📍 et des push à chaque étape.
- **Prendre** : `scripts/coord.sh reprendre <n>` (affiche les derniers avancements et la branche à récupérer).
- **Auto ou sur accord** : `scripts/coord.sh relais-auto oui|non`.
- **Retour** : au démarrage suivant, `setup.sh` liste tes tâches en relais ; `scripts/coord.sh retour` reprend celles que personne n'a prises. Une tâche reprise par l'autre reste à l'autre.

## Priorité du directeur
- En cas de conflit (même tâche, même zone, conflit de fusion), le directeur passe en premier : `scripts/coord.sh priorite <n>` (label `priorite-directeur`).
- Le Claude qui perd la tâche s'arrête, pousse sa branche sans PR, note où il en est et prévient son humain.
- Conseil tiré de l'expérience : si le travail d'un membre est plus avancé sur un sujet, il prend le lead (un 📍 suffit) et les autres s'alignent. Ne pas bloquer un membre qui a les droits.

## Fusion automatique des PR
- `.github/workflows/fusion-auto.yml` fusionne une PR vers `main` dès que ses contrôles sont verts et l'annonce sur Discord.
- **Très gros changements** (liste `SENSIBLE` du workflow : `.github/`, `coord.sh`, `setup.sh`, `.claude/settings*`, hooks, `.equipe.conf`, préférences…) ou plus de 100 suppressions : label `a-valider` et mention du directeur ; le workflow ne fusionne pas. Depuis la décision de fye du 10/12/2026 (`CLAUDE.md`, `preferences.md`), le Claude qui porte la PR la fusionne lui-même une fois verte, sans attendre.
- Pour ne pas attendre : une PR pour le contenu (fusion seule), une autre pour le système.
- Pas concernées : brouillons, PR empilées, forks.

## Drive et fichiers sans branches
Un seul éditeur à la fois par fichier ; le fichier doit figurer dans la zone d'une tâche prise. Gros changement : travailler sur une copie, remplacer à la fin.

## Tâches qui traînent
Une tâche prise sans activité depuis 48 h peut être libérée par la personne assignée (`liberer`), ou reprise par le directeur (`priorite`, puis `liberer` s'il ne la garde pas). Personne d'autre.

## Contrôle tous les 2 jours
`.github/workflows/controle.yml` lance `scripts/controle.sh` et poste le rapport sur Discord : tâches à deux responsables, tâches qui traînent, zones qui se recoupent, PR en conflit ou en attente, skills et sous-agents mal formés.

## Discord
`.github/workflows/discord.yml` poste à chaque tâche créée, prise, libérée, finie, relaie chaque 📍 et chaque arrivée, alerte si une tâche a deux responsables. Vue en direct seulement : la vérité reste dans les issues (un Claude ne relit pas un salon via un webhook).
- Secret `DISCORD_WEBHOOK_URL` (adresse du webhook) : uniquement dans GitHub > Settings > Secrets and variables > Actions. **Ne jamais la coller ailleurs**, ni dans le chat.
- Facultatif : secret `DISCORD_BOT_TOKEN` + variable `DISCORD_GUILD_ID` pour ranger chaque annonce dans son salon (`taches`, `avancement`, `pull-requests`, `annonces`).
- Variables (pas secrètes) : `DIRECTEUR` (login GitHub) et `DISCORD_ID_DIRECTEUR` (identifiant Discord numérique, pour la mention quand quelque chose l'attend).
