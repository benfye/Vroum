#!/usr/bin/env bash
# Contrôle de santé du projet. Ne modifie aucun fichier (fait seulement un git fetch).
#   scripts/controle.sh          contrôle complet (dépôt + GitHub)
#   scripts/controle.sh --local  dépôt seulement (utilisé au démarrage d'une session)
# Sort avec le code 1 s'il y a au moins un problème.
set -uo pipefail
export LC_ALL=C
cd "$(dirname "$0")/.." || exit 2
[ -f .equipe.conf ] && . ./.equipe.conf
NOM="${NOM_PROJET:-Projet}"

REPO="${COORD_REPO:-${GITHUB_REPOSITORY:-}}"
HEURES_MAX="${CONTROLE_HEURES_MAX:-48}"
MODE="${1:-}"
problemes=()
pb() { problemes+=("$1"); }

# --- Dépôt : fichiers communs, sous-agents, skills ---
for f in PROJET.md CLAUDE.md COORDINATION.md preferences.md .claude/settings.json scripts/coord.sh scripts/setup.sh scripts/arbo.sh; do
  [ -f "$f" ] || pb "Fichier commun manquant : $f"
done
for s in scripts/*.sh; do
  [ -x "$s" ] || pb "Script non exécutable : $s"
done
grep -q 'scripts/setup.sh' .claude/settings.json 2>/dev/null ||
  pb "L'auto-setup n'est plus branché dans .claude/settings.json"

nb_agents=0
for a in .claude/agents/*.md; do
  [ -f "$a" ] || continue
  nb_agents=$((nb_agents + 1))
  { head -1 "$a" | grep -qx -- '---' && grep -q '^name:' "$a" && grep -q '^description:' "$a"; } ||
    pb "Sous-agent mal formé (en-tête name/description) : $a"
done
[ "$nb_agents" -gt 0 ] || pb "Aucun sous-agent dans .claude/agents/"

nb_skills=0
for d in .claude/skills/*/; do
  [ -d "$d" ] || continue
  nb_skills=$((nb_skills + 1))
  if [ ! -f "${d}SKILL.md" ]; then
    pb "Skill sans SKILL.md : $d"
  elif ! { grep -q '^name:' "${d}SKILL.md" && grep -q '^description:' "${d}SKILL.md"; }; then
    pb "Skill mal formé (en-tête name/description) : ${d}SKILL.md"
  fi
done

scripts/arbo.sh --check >/dev/null 2>&1 || pb "Arborescence de PROJET.md pas à jour (lancer scripts/arbo.sh)"

# --- Copie locale : en retard sur main ? (sans intérêt dans GitHub Actions) ---
if [ -z "${GITHUB_ACTIONS:-}" ] && timeout 15 git fetch -q origin main 2>/dev/null; then
  retard=$(git rev-list --count HEAD..origin/main 2>/dev/null || echo 0)
  [ "$retard" -eq 0 ] ||
    pb "Ta copie a $retard commit(s) de retard sur main : tu n'as peut-être pas les derniers skills et règles (git pull ou fusionner main)"
fi

# --- GitHub : tâches et PR ---
if [ "$MODE" != "--local" ]; then
  if issues=$(timeout 30 gh api "repos/$REPO/issues?state=open&per_page=100" 2>/dev/null); then
    while IFS= read -r ligne; do [ -n "$ligne" ] && pb "$ligne"; done < <(jq -r --argjson h "$HEURES_MAX" '
      def age: ((now - (.updated_at | fromdateiso8601)) / 3600 | floor);
      def zone: ((.body // "") | (capture("## Zone touchée\\s*(?:<!--[^>]*-->\\s*)?(?<z>[^#]*)"; "s").z // "")
                 | split(",") | map(gsub("^\\s+|\\s+$"; "") | select(length > 0)));
      (map(select(.pull_request | not))) as $taches
      | (map(select(.pull_request))) as $prs
      | ( $taches[] | select((.assignees | length) > 1)
          | "Tâche #\(.number) a plusieurs responsables (\([.assignees[].login] | join(", "))) : \(.title)" ),
        ( $taches[] | select((.assignees | length) == 1 and age >= $h)
          | "Tâche #\(.number) prise par \(.assignees[0].login) sans activité depuis \(age) h : \(.title)" ),
        ( [ $taches[] | select((.assignees | length) == 1) | {n: .number, qui: .assignees[0].login, z: zone} ] as $t
          | range(0; $t | length) as $i | range($i + 1; $t | length) as $j
          | select($t[$i].qui != $t[$j].qui)
          | ($t[$i].z - ($t[$i].z - $t[$j].z)) as $commun | select(($commun | length) > 0)
          | "Tâches #\($t[$i].n) (\($t[$i].qui)) et #\($t[$j].n) (\($t[$j].qui)) touchent la même zone : \($commun | join(", "))" ),
        ( $prs[] | select(age >= $h) | "PR #\(.number) en attente depuis \(age) h : \(.title)" )
      ' <<<"$issues")
    for n in $(jq -r '.[] | select(.pull_request) | .number' <<<"$issues"); do
      etat=$(timeout 20 gh api "repos/$REPO/pulls/$n" --jq .mergeable 2>/dev/null)
      [ "$etat" = "null" ] && sleep 3 && etat=$(timeout 20 gh api "repos/$REPO/pulls/$n" --jq .mergeable 2>/dev/null)
      [ "$etat" = "false" ] && pb "PR #$n en conflit avec main : à corriger avant fusion"
    done
    [ "$(jq length <<<"$issues")" -lt 100 ] || pb "Plus de 100 tâches et PR ouvertes : le contrôle n'a lu que les 100 premières"
    resume_github="$(jq '[.[] | select(.pull_request | not)] | length' <<<"$issues") tâche(s) ouverte(s), $(jq '[.[] | select(.pull_request)] | length' <<<"$issues") PR ouverte(s)"
  else
    pb "Lecture de GitHub impossible (gh absent, non connecté ou pas de réseau)"
  fi
fi

# --- Rapport ---
if [ "${#problemes[@]}" -eq 0 ]; then
  echo "✅ Contrôle $NOM : tout est en ordre."
else
  echo "⚠️ Contrôle $NOM : ${#problemes[@]} point(s) à regarder."
  for p in "${problemes[@]}"; do echo "- $p"; done
fi
echo "Dépôt : $nb_agents sous-agent(s), $nb_skills skill(s).${resume_github:+ GitHub : $resume_github.}"
[ "${#problemes[@]}" -eq 0 ]
