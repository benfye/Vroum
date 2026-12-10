#!/usr/bin/env bash
# Régénère l'arborescence du dépôt dans PROJET.md (entre les marqueurs ARBO).
#   scripts/arbo.sh          met PROJET.md à jour
#   scripts/arbo.sh --check  sort en erreur si PROJET.md n'est pas à jour
#   ARBO_LISTE=fichiers.txt ARBO_FICHIER=PROJET.md scripts/arbo.sh --check
#       vérifie sans dépôt git : la liste des fichiers suivis vient d'ailleurs (arbre de la PR lu par l'API,
#       utile pour vérifier depuis un workflow sans checkout).
set -euo pipefail
export LC_ALL=C
[ -n "${ARBO_LISTE:-}" ] || cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"

FICHIER=${ARBO_FICHIER:-PROJET.md}
DEBUT='<!-- ARBO:DEBUT (généré par scripts/arbo.sh, ne pas modifier à la main) -->'
FIN='<!-- ARBO:FIN -->'

# Dossiers jusqu'à 2 niveaux, puis fichiers de la racine. Fichiers suivis par git ou nouveaux, hors .gitignore.
arbo() {
  if [ -n "${ARBO_LISTE:-}" ]; then fichiers=$(cat "$ARBO_LISTE")
  else fichiers=$(git ls-files --cached --others --exclude-standard | while IFS= read -r f; do [ -e "$f" ] && printf '%s\n' "$f"; done); fi
  printf '%s\n' "$fichiers" | awk -F/ 'NF>1 {print $1 "/"} NF>2 {print $1 "/" $2 "/"}' | sort -u |
    awk -F/ '{ if (NF==2) print $1 "/"; else print "  " $2 "/" }'
  printf '%s\n' "$fichiers" | awk -F/ 'NF==1' | sort
}

nouveau=$(mktemp); trap 'rm -f "$nouveau"' EXIT
awk -v debut="$DEBUT" -v fin="$FIN" -v arbo="$(arbo)" '
  $0 == debut { print; print "```"; print arbo; print "```"; saute=1; vu=1; next }
  $0 == fin   { saute=0 }
  !saute      { print }
  END         { if (!vu) exit 3 }
' "$FICHIER" > "$nouveau" || { echo "Marqueurs ARBO introuvables dans $FICHIER." >&2; exit 2; }

if cmp -s "$nouveau" "$FICHIER"; then
  echo "Arborescence à jour."
elif [ "${1:-}" = "--check" ]; then
  echo "Arborescence de $FICHIER pas à jour : lance scripts/arbo.sh et commite le résultat." >&2
  diff "$FICHIER" "$nouveau" >&2 || true
  exit 1
else
  cat "$nouveau" > "$FICHIER"
  echo "Arborescence mise à jour dans $FICHIER."
fi
