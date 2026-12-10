#!/usr/bin/env bash
# Coordination des tâches entre les Claude de l'équipe. Règles : COORDINATION.md
set -euo pipefail

cd "$(dirname "$0")/.."
# Réglages de l'équipe : .equipe.conf à la racine (voir equipe.conf.exemple). Le fichier gagne sur les variables d'environnement.
[ -f .equipe.conf ] && . ./.equipe.conf
REPO="${COORD_REPO:?Renseigne COORD_REPO dans .equipe.conf (proprietaire/depot)}"
DIRECTEUR="${COORD_DIRECTEUR:?Renseigne COORD_DIRECTEUR dans .equipe.conf (login GitHub du directeur)}"
REGISTRE="${COORD_REGISTRE:-1}" # issue « Registre de l'équipe »

moi() {
  local m="${COORD_LOGIN:-$(gh api user --jq .login 2>/dev/null || true)}"
  [ -n "$m" ] || { echo "Compte GitHub introuvable : gh absent ou non connecté." >&2; exit 1; }
  echo "$m"
}
issue() { gh api "repos/$REPO/issues/$1"; }
commenter() { gh api -X POST "repos/$REPO/issues/$1/comments" -f body="$2" --jq .html_url; }
responsables() { issue "$1" | jq -r '[.assignees[].login] | join(" ")'; }

usage() {
  cat <<USAGE
Usage :
  coord.sh liste                       tâches ouvertes et qui les a prises
  coord.sh creer "Titre" "Zone"        crée une tâche
  coord.sh confier "Titre" "Zone" login [détails]  crée une tâche et la confie à login
  coord.sh prendre N ["branche"]       prend la tâche N
  coord.sh verifier N                  vérifie que la tâche N est toujours à moi
  coord.sh liberer N ["où j'en suis"]  rend la tâche N
  coord.sh priorite N                  (directeur) reprend la tâche N
  coord.sh avance N "où j'en suis"     publie mon avancement sur la tâche N
  coord.sh etat                        où en est chacun sur les tâches prises
  coord.sh relais N ["où j'en suis"] ["retour prévu"]
                                       je suis à ma limite : je passe le relais sur la tâche N
  coord.sh relais-limite               (lancé tout seul quand la limite tombe) passe le relais sur ma tâche en cours
  coord.sh reprendre N                 je prends le relais sur la tâche N laissée par l'autre
  coord.sh retour [--voir]             ma limite est levée : je reprends les tâches que personne n'a prises
                                       (--voir : liste seulement, ne change rien)
  coord.sh relais-auto oui|non         je prends les relais automatiquement, ou seulement après accord
  coord.sh rejoindre                   enregistre que mon humain a confirmé son identité et accepté le setup
  coord.sh membre                      dit si je suis déjà enregistré
USAGE
}

cmd="${1:-}"; shift || true
case "$cmd" in
  liste)
    gh api "repos/$REPO/issues?state=open&per_page=100" | jq -r '
      map(select(.pull_request | not)) | sort_by(.number)[] |
      "#\(.number)  [\(if (.assignees|length)>0 then "PRISE par " + ([.assignees[].login]|join(", ")) else "LIBRE" end)]  \(.title)\n    zone : \((.body // "") | (capture("## Zone touchée\\s*(?:<!--[^>]*-->\\s*)?(?<z>[^#]*)"; "s").z // "non précisée") | gsub("\\s+"; " ") | if . == "" or . == " " then "non précisée" else . end)"'
    ;;
  creer)
    titre="${1:?titre manquant}"; zone="${2:?zone manquante}"
    corps=$(printf '## Objectif\n%s\n\n## Zone touchée\n%s\n\n## Fini quand\nÀ préciser.\n' "$titre" "$zone")
    gh api -X POST "repos/$REPO/issues" -f title="$titre" -f body="$corps" --jq '"Tâche #\(.number) créée : \(.html_url)"'
    ;;
  confier)
    titre="${1:?titre manquant}"; zone="${2:?zone manquante}"; pour="${3:?login du destinataire manquant}"; details="${4:-}"
    moi=$(moi)
    corps=$(printf '## Objectif\n%s\n\n%s\n\n## Zone touchée\n%s\n\n## Fini quand\nÀ préciser.\n\n_Confiée par @%s à @%s._\n' "$titre" "$details" "$zone" "$moi" "$pour")
    n=$(gh api -X POST "repos/$REPO/issues" -f title="$titre" -f body="$corps" -f "assignees[]=$pour" -f "labels[]=a-faire-pour-$pour" --jq .number)
    if [ "$(responsables "$n")" != "$pour" ]; then
      echo "ATTENTION : #$n créée mais pas assignée à $pour (pas collaborateur du dépôt ?)." >&2; exit 1
    fi
    commenter "$n" "📨 Tâche confiée par @$moi à @$pour. Sa session la reprend à son prochain passage." >/dev/null
    echo "Tâche #$n confiée à $pour : https://github.com/$REPO/issues/$n"
    ;;
  prendre)
    n="${1:?numéro manquant}"; branche="${2:-}"; moi=$(moi)
    avant=$(responsables "$n")
    if [ -n "$avant" ] && [ "$avant" != "$moi" ]; then
      echo "REFUSÉ : la tâche #$n est déjà prise par $avant." >&2; exit 1
    fi
    gh api -X POST "repos/$REPO/issues/$n/assignees" -f "assignees[]=$moi" >/dev/null
    # Deux prises en même temps : on relit, et s'il y a deux responsables le directeur garde la tâche.
    apres=$(responsables "$n")
    if [ "$apres" != "$moi" ]; then
      if [ "$moi" = "$DIRECTEUR" ]; then
        echo "ATTENTION : #$n a plusieurs responsables ($apres). Tu es prioritaire : lance « coord.sh priorite $n »." >&2
      else
        gh api -X DELETE "repos/$REPO/issues/$n/assignees" -f "assignees[]=$moi" >/dev/null
        echo "REFUSÉ : la tâche #$n vient d'être prise par quelqu'un d'autre ($apres). Je me retire." >&2; exit 1
      fi
    fi
    echo "$n" > "$(git rev-parse --git-dir)/projet-tache" 2>/dev/null || true
    commenter "$n" "🔒 Prise par @$moi${branche:+ sur la branche \`$branche\`}."
    echo "Tâche #$n prise par $moi."
    ;;
  verifier)
    n="${1:?numéro manquant}"; moi=$(moi); qui=$(responsables "$n")
    etat=$(issue "$n" | jq -r .state)
    if [ "$qui" = "$moi" ] && [ "$etat" = "open" ]; then echo "OK : #$n est à $moi."; else
      echo "STOP : #$n n'est plus à toi seul (responsables : ${qui:-personne}, état : $etat). Ne pousse pas, préviens ton humain." >&2; exit 1
    fi
    ;;
  liberer)
    n="${1:?numéro manquant}"; note="${2:-}"; moi=$(moi)
    gh api -X DELETE "repos/$REPO/issues/$n/assignees" -f "assignees[]=$moi" >/dev/null
    commenter "$n" "🔓 Libérée par @$moi.${note:+ État : $note}"
    echo "Tâche #$n libérée."
    ;;
  priorite)
    n="${1:?numéro manquant}"; moi=$(moi)
    if [ "$moi" != "$DIRECTEUR" ]; then echo "REFUSÉ : seul le directeur ($DIRECTEUR) peut reprendre une tâche." >&2; exit 1; fi
    for autre in $(responsables "$n"); do
      [ "$autre" = "$moi" ] || gh api -X DELETE "repos/$REPO/issues/$n/assignees" -f "assignees[]=$autre" >/dev/null
    done
    gh api -X POST "repos/$REPO/issues/$n/assignees" -f "assignees[]=$moi" >/dev/null
    gh api -X POST "repos/$REPO/issues/$n/labels" -f "labels[]=priorite-directeur" >/dev/null
    commenter "$n" "👑 Priorité directeur : @$moi reprend cette tâche. Toute autre session s'arrête, pousse sa branche sans PR et note ici où elle en est."
    echo "Tâche #$n reprise par $moi."
    ;;
  avance)
    n="${1:?numéro manquant}"; note="${2:?message manquant}"; moi=$(moi); qui=$(responsables "$n")
    if [ "$qui" != "$moi" ]; then echo "REFUSÉ : la tâche #$n n'est pas à toi (responsables : ${qui:-personne})." >&2; exit 1; fi
    echo "$n" > "$(git rev-parse --git-dir)/projet-tache" 2>/dev/null || true
    commenter "$n" "📍 $note" >/dev/null
    echo "Avancement publié sur #$n."
    ;;
  etat)
    # Les 100 derniers commentaires du dépôt, du plus récent au plus ancien : un seul appel pour toutes les tâches.
    recents=$(mktemp); trap 'rm -f "$recents"' EXIT
    gh api "repos/$REPO/issues/comments?sort=created&direction=desc&per_page=100" > "$recents"
    gh api "repos/$REPO/issues?state=open&per_page=100" | jq -r --slurpfile cc "$recents" '
      $cc[0] as $c |
      def il_y_a: ((now - (.created_at | fromdateiso8601)) / 60 | floor) as $m
        | if $m < 60 then "\($m) min" elif $m < 2880 then "\($m / 60 | floor) h" else "\($m / 1440 | floor) j" end;
      map(select((.pull_request | not) and (.assignees | length) > 0)) | sort_by(.number)[]
      | . as $i | [.assignees[].login] as $resp
      # Seul un avancement écrit par un responsable de la tâche compte.
      | ([$c[] | select(.issue_url == $i.url and (.body | startswith("📍")) and (.user.login as $u | $resp | index($u)))] | first) as $a
      | "#\(.number)  \($resp | join(", "))  \(.title)\(if ([.labels[].name] | index("relais")) then "  [RELAIS À PRENDRE]" else "" end)\n" +
        (if $a then "    il y a \($a | il_y_a) : \($a.body | ltrimstr("📍") | gsub("\\s+"; " ") | sub(" ?--- _Generated by .*$"; "") | ltrimstr(" ") | .[0:200])"
         else "    aucun avancement récent" end)'
    ;;
  relais)
    n="${1:?numéro manquant}"; note="${2:-}"; retour="${3:-}"; moi=$(moi); qui=$(responsables "$n")
    if [ "$qui" != "$moi" ]; then echo "REFUSÉ : la tâche #$n n'est pas à toi (responsables : ${qui:-personne})." >&2; exit 1; fi
    # Le travail en cours part sur la branche pour que l'autre le retrouve : fichiers déjà suivis seulement, jamais sur main.
    branche=$(git symbolic-ref -q --short HEAD || true); pousse="non poussé"
    if [ -n "$branche" ] && [ "$branche" != "main" ]; then
      if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
        git add -u && git commit -q -m "Travail en cours au moment du relais (tâche #$n)" || true
      fi
      if command -v timeout >/dev/null; then timeout 60 git push -q origin "HEAD:refs/heads/$branche" 2>/dev/null && pousse="poussé"
      else git push -q origin "HEAD:refs/heads/$branche" 2>/dev/null && pousse="poussé"; fi
    fi
    nouveaux=$(git status --porcelain 2>/dev/null | grep -c '^??' || true)
    texte="📍 🔁 Relais : @$moi a atteint sa limite Claude et passe la main."
    [ -z "$note" ] || texte="$texte Où j'en suis : $note"
    [ -z "$retour" ] || texte="$texte Retour prévu : $retour."
    [ -z "$branche" ] || texte="$texte Branche \`$branche\` @ $(git rev-parse --short HEAD) ($pousse)."
    [ "${nouveaux:-0}" -eq 0 ] || texte="$texte $nouveaux nouveau(x) fichier(s) non envoyé(s), restés sur la machine."
    gh api -X POST "repos/$REPO/issues/$n/labels" -f "labels[]=relais" -f "labels[]=relais-de-$moi" >/dev/null
    commenter "$n" "$texte" >/dev/null
    echo "Relais passé sur #$n. L'autre membre est prévenu (Discord)."
    ;;
  relais-limite)
    # Appelé par le hook StopFailure de Claude Code quand la limite d'usage tombe. Ne doit jamais bloquer.
    n=$(cat "$(git rev-parse --git-dir)/projet-tache" 2>/dev/null || true)
    [ -n "$n" ] || { echo "Pas de tâche en cours connue sur cette copie : rien à relayer."; exit 0; }
    etat=$(issue "$n" | jq -r '.state + " " + ([.labels[].name] | index("relais") | tostring)' 2>/dev/null || true)
    [ "$etat" = "open null" ] || { echo "Tâche #$n fermée ou déjà en relais."; exit 0; }
    "$0" relais "$n" "arrêt automatique en plein travail, voir le dernier avancement ci-dessus" || true
    ;;
  reprendre)
    n="${1:?numéro manquant}"; moi=$(moi); fiche=$(issue "$n")
    avant=$(jq -r '[.assignees[].login] | join(" ")' <<<"$fiche")
    en_relais=$(jq -r '[.labels[].name] | index("relais") != null' <<<"$fiche")
    if [ "$en_relais" != "true" ]; then
      echo "REFUSÉ : la tâche #$n n'est pas en relais. Son responsable (${avant:-personne}) doit d'abord passer la main (le directeur peut utiliser « priorite »)." >&2; exit 1
    fi
    for autre in $avant; do
      [ "$autre" = "$moi" ] || gh api -X DELETE "repos/$REPO/issues/$n/assignees" -f "assignees[]=$autre" >/dev/null
    done
    gh api -X POST "repos/$REPO/issues/$n/assignees" -f "assignees[]=$moi" >/dev/null
    gh api -X DELETE "repos/$REPO/issues/$n/labels/relais" >/dev/null 2>&1 || true
    apres=$(responsables "$n")
    [ "$apres" = "$moi" ] || echo "ATTENTION : #$n a plusieurs responsables ($apres). À régler avant de continuer." >&2
    echo "$n" > "$(git rev-parse --git-dir)/projet-tache" 2>/dev/null || true
    commenter "$n" "📍 🔁 Relais pris par @$moi${avant:+ (tâche de $avant)}. Je continue là où ça s'est arrêté." >/dev/null
    echo "Relais pris sur #$n. Voici où ça s'est arrêté :"
    gh api "repos/$REPO/issues/$n/comments?per_page=100" | jq -r '
      [.[] | select(.body | test("^(📍|🔒)"))] | .[-6:][]
      | "  \(.created_at[0:16] | sub("T"; " ")) \(.user.login) : \(.body | gsub("\\s+"; " ") | sub(" ?--- _Generated by .*$"; "") | .[0:400])"'
    echo "Pour récupérer son travail : git fetch origin <sa branche> puis git merge origin/<sa branche> dans ta branche (la branche est citée ci-dessus)."
    ;;
  retour)
    # retour --voir : liste seulement. retour : je suis revenu, je reprends ce que personne n'a pris et j'acquitte le reste.
    moi=$(moi); liste=$(gh api "repos/$REPO/issues?state=open&labels=relais-de-$moi&per_page=100")
    jq -r --arg m "$moi" '
      map(select(.pull_request | not)) | if length == 0 then "Aucune tâche en relais à ton nom." else .[] |
        ([.assignees[].login]) as $r |
        if ($r | index($m)) then "#\(.number)  personne n’a pris le relais : elle est toujours à toi. \(.title)"
        else "#\(.number)  relais pris par \($r | join(", ")) : ne la reprends pas sans son accord. \(.title)" end end' <<<"$liste"
    [ "${1:-}" != "--voir" ] || exit 0
    for n in $(jq -r --arg m "$moi" '.[] | select((.pull_request | not) and ([.assignees[].login] | index($m))) | .number' <<<"$liste"); do
      gh api -X DELETE "repos/$REPO/issues/$n/labels/relais" >/dev/null 2>&1 || true
      gh api -X DELETE "repos/$REPO/issues/$n/labels/relais-de-$moi" >/dev/null 2>&1 || true
      commenter "$n" "📍 🔁 @$moi est de retour et reprend sa tâche." >/dev/null
    done
    # Les tâches prises par l'autre restent à lui : on retire seulement la marque, pour ne plus être relancé.
    for n in $(jq -r --arg m "$moi" '.[] | select((.pull_request | not) and ([.assignees[].login] | index($m) | not)) | .number' <<<"$liste"); do
      gh api -X DELETE "repos/$REPO/issues/$n/labels/relais-de-$moi" >/dev/null 2>&1 || true
    done
    ;;
  relais-auto)
    moi=$(moi)
    case "${1:-}" in
      oui) gh api -X POST "repos/$REPO/issues/$REGISTRE/labels" -f "labels[]=relais-auto-$moi" >/dev/null; echo "$moi prend maintenant les relais automatiquement." ;;
      non) gh api -X DELETE "repos/$REPO/issues/$REGISTRE/labels/relais-auto-$moi" >/dev/null 2>&1 || true; echo "$moi ne prend un relais qu'après accord." ;;
      *)   if gh api "repos/$REPO/issues/$REGISTRE" | jq -e --arg l "relais-auto-$moi" '[.labels[].name] | index($l)' >/dev/null; then echo oui; else echo non; exit 1; fi ;;
    esac
    ;;
  rejoindre)
    moi=$(moi)
    if "$0" membre >/dev/null 2>&1; then echo "$moi est déjà enregistré."; exit 0; fi
    commenter "$REGISTRE" "👋 @$moi a confirmé son identité et accepté le setup de coordination." >/dev/null
    echo "$moi" > "$(git rev-parse --git-dir)/projet-membre" 2>/dev/null || true
    echo "$moi enregistré dans l'équipe."
    ;;
  membre)
    moi=$(moi); cache="$(git rev-parse --git-dir 2>/dev/null)/projet-membre"
    if [ "$moi" = "$DIRECTEUR" ]; then echo "$moi est le directeur."; exit 0; fi
    if [ -f "$cache" ] && [ "$(cat "$cache")" = "$moi" ]; then echo "$moi est enregistré."; exit 0; fi
    if gh api "repos/$REPO/issues/$REGISTRE/comments?per_page=100" |
        jq -e --arg m "$moi" 'any(.[]; .user.login == $m and (.body | startswith("👋 @\($m) ")))' >/dev/null; then
      echo "$moi" > "$cache" 2>/dev/null || true
      echo "$moi est enregistré."
    else
      echo "$moi n'est pas encore enregistré."; exit 1
    fi
    ;;
  *) usage; [ -z "$cmd" ] || exit 1 ;;
esac
