#!/usr/bin/env bash
# Lancé au démarrage de chaque session Claude (voir .claude/settings.json).
# Récupère les nouveautés de main quand c'est sans risque, puis affiche le contexte du projet.
# N'installe aucun logiciel et ne bloque jamais la session.
cd "$(dirname "$0")/.." || exit 0
[ -f .equipe.conf ] && . ./.equipe.conf
NOM="${NOM_PROJET:-le projet}"
t() { if command -v timeout >/dev/null; then timeout 15 "$@"; else "$@"; fi; }

echo "=== $NOM : mise en route de la session ==="
echo "Règles : CLAUDE.md (déjà chargé). COORDINATION.md seulement en cas de conflit ou de relais, PROJET.md pour trouver un dossier."

# --- Mise à jour automatique : skills, sous-agents et règles viennent de main ---
if t git fetch -q origin main 2>/dev/null; then
  retard=$(git rev-list --count HEAD..origin/main 2>/dev/null || echo 0)
  if [ "$retard" -gt 0 ]; then
    skills_maj=$(git diff --name-only HEAD...origin/main -- .claude/skills 2>/dev/null | awk -F/ 'NF>3 {print $3}' | sort -u | paste -sd, - | sed 's/,/, /g')
    if [ -z "$(git status --porcelain --untracked-files=no)" ] && git merge-base --is-ancestor HEAD origin/main &&
       git merge -q --ff-only origin/main 2>/dev/null; then
      echo "Mise à jour automatique : $retard nouveauté(s) récupérée(s) depuis main.${skills_maj:+ Skills mis à jour : $skills_maj.}"
    else
      echo "*** main a $retard nouveauté(s) que tu n'as pas.${skills_maj:+ Skills concernés : $skills_maj.} ***"
      echo "Tu as du travail en cours, donc rien n'a été touché. Claude : lance « git merge origin/main » avant de continuer, et préviens ton humain s'il y a un conflit."
    fi
  fi
fi

manque=""
for outil in git gh jq; do command -v "$outil" >/dev/null || manque="$manque $outil"; done
if [ -n "$manque" ]; then
  echo "Outils manquants :$manque. Sans eux scripts/coord.sh ne marche pas : demande à ton humain avant d'installer."
fi

login=$(t gh api user --jq .login 2>/dev/null)
case "$login" in
  "")     echo "Compte GitHub : non détecté. Demande à ton humain pour qui tu travailles avant de prendre une tâche." ;;
  "${COORD_DIRECTEUR:-}") echo "Compte GitHub : $login (directeur, prioritaire)." ;;
  *)      echo "Compte GitHub : $login (membre). preferences.md décrit les préférences du directeur, pas forcément celles de ton humain." ;;
esac

if [ -n "$login" ] && ! t scripts/coord.sh membre >/dev/null 2>&1; then
  cat <<PREMIERE
*** PREMIÈRE MISE EN ROUTE : à faire avant toute autre chose ***
Claude, pose ces deux questions à ton humain et attends ses réponses :
  1. « Tu es bien $login sur GitHub ? »
  2. « Tu acceptes que je me configure pour la coordination de $NOM ?
      Mes tâches passeront par les issues GitHub du dépôt, je publierai mon avancement
      pour l'autre session, et le directeur (${COORD_DIRECTEUR:-?}) reste prioritaire en cas de conflit. »
Deux oui : lance scripts/coord.sh rejoindre, puis continue.
Un non, ou ce n'est pas la bonne personne : ne modifie rien dans le dépôt et explique pourquoi.
PREMIERE
fi

echo "--- Contrôle du dépôt ---"
t scripts/controle.sh --local 2>/dev/null || true

# --- Relais : tâches laissées par quelqu'un qui a atteint sa limite ---
if [ -n "$login" ]; then
  miennes=$(t scripts/coord.sh retour --voir 2>/dev/null | grep '^#' || true)
  if [ -n "$miennes" ]; then
    echo "--- Tes tâches passées en relais ---"; echo "$miennes"
    echo "Claude : si tu lis ceci, la limite est levée. Lance « scripts/coord.sh retour » pour reprendre celles que personne n'a prises."
  fi
  a_prendre=$(t gh api "repos/${COORD_REPO:-}/issues?state=open&labels=relais&per_page=100" 2>/dev/null |
    jq -r --arg m "$login" '.[] | select((.pull_request | not) and ([.assignees[].login] | index($m) | not)) | "#\(.number)  laissée par \([.assignees[].login] | join(", ")) : \(.title)"' 2>/dev/null || true)
  if [ -n "$a_prendre" ]; then
    echo "*** RELAIS À PRENDRE : l'autre membre a atteint sa limite Claude ***"
    echo "$a_prendre"
    if t scripts/coord.sh relais-auto >/dev/null 2>&1; then
      echo "Relais automatique activé pour $login. Claude : lance « scripts/coord.sh reprendre <numéro> » pour chacune, récupère sa branche et continue là où il s'est arrêté, sans attendre."
    else
      echo "Claude : demande à ton humain s'il prend le relais. Si oui : « scripts/coord.sh reprendre <numéro> »."
    fi
  fi
fi

# --- Tâches : les tiennes en une ligne chacune, les autres en nombre (liste complète : scripts/coord.sh liste) ---
echo "--- Tâches ouvertes ---"
if ouvertes=$(t gh api "repos/${COORD_REPO:-}/issues?state=open&per_page=100" 2>/dev/null); then
  jq -r --arg m "$login" '
    map(select(.pull_request | not)) as $t
    | ($t | map(select([.assignees[].login] | index($m))) | sort_by(.number) | .[] | "#\(.number)  \(.title)"),
      "À toi : \($t | map(select([.assignees[].login] | index($m))) | length). Libres : \($t | map(select((.assignees | length) == 0)) | length). Prises par d'"'"'autres : \($t | map(select((.assignees | length) > 0 and ([.assignees[].login] | index($m) | not))) | length). Détail : scripts/coord.sh liste ; avancement : scripts/coord.sh etat."
  ' <<<"$ouvertes"
else
  echo "Lecture impossible pour l'instant. Lance scripts/coord.sh liste avant de commencer."
fi
exit 0
