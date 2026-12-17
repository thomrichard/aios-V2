#!/usr/bin/env bash
# Garde en accord les copies du workspace (un ordinateur, un serveur) et GitHub, qui fait foi.
#   synchro.sh envoyer [message]  enregistre tout, fusionne GitHub, refait les fichiers générés, puis envoie.
#                                 La sauvegarde de nuit ; sur un serveur, la fermeture de la journée, après le « valide ».
#   synchro.sh recuperer          récupère GitHub sans fusion. Si quelque chose bloque, ne touche à rien et sort en échec.
# Les fichiers générés (merge=ours dans .gitattributes) ne se fusionnent pas : index.py les refait après la fusion.
# Les journaux en ajout seul se fusionnent ligne à ligne (merge=union).
# Le dépôt visé : « prive » s'il existe, sinon « origin » ; la branche : main.
set -u
cd "$(dirname "$0")/../.." || exit 1

DEPOT=origin
if git remote get-url prive >/dev/null 2>&1; then DEPOT=prive; fi
# Le Python : celui que donne lancer.py (PYTHON), sinon python3, sinon python (Windows)
PY="${PYTHON:-}"
if [ -z "$PY" ]; then if command -v python3 >/dev/null 2>&1; then PY=python3; else PY=python; fi; fi
BRANCHE=main
# Le pilote « ours » nommé dans .gitattributes vit dans la config de chaque machine : on le déclare à chaque passage.
git config merge.ours.driver true

sur_main() {
  [ "$(git branch --show-current)" = "$BRANCHE" ] && return 0
  echo "pas sur la branche $BRANCHE : rien fait"
  return 1
}

# Fusionne ce qu'on vient de récupérer. Une autre routine peut écrire pendant ce temps (sa ligne de journal,
# quand plusieurs routines partent à la même seconde au réveil de la machine) : Git refuse alors de fusionner
# par-dessus un fichier pas enregistré. On enregistre donc juste avant de fusionner, et on recommence si ça arrive encore.
fusionner() {
  local message="$1" tour
  for tour in 1 2 3; do
    git add -A
    if ! git diff --cached --quiet; then git commit -q --no-verify -m "$message"; fi
    # un dossier renommé d'un côté emmène les fichiers que l'autre côté y a ajoutés (bureau/ → systeme/bureau/)
    if git -c merge.directoryRenames=true merge -q --no-edit "$DEPOT/$BRANCHE" >/dev/null 2>&1; then return 0; fi
    # Une fusion commencée puis arrêtée : un vrai conflit, pas une écriture en cours.
    if git rev-parse -q --verify MERGE_HEAD >/dev/null; then
      echo "en conflit : $(git diff --name-only --diff-filter=U | head -10 | tr '\n' ' ')"
      git merge --abort 2>/dev/null
      return 1
    fi
  done
  return 1
}

envoyer() {
  local message="${1:-Sauvegarde de nuit}"
  sur_main || return 1
  "$PY" systeme/scripts/verifier.py --sauvegarde || return 1
  # Les fichiers générés partent à jour dans le même enregistrement que le travail du jour.
  "$PY" systeme/scripts/index.py >/dev/null || echo "index.py a échoué : les fichiers générés ne sont pas refaits"
  git add -A
  if ! git diff --cached --quiet; then git commit -q --no-verify -m "$message"; fi
  # Deux essais : si une autre machine a envoyé entre la fusion et l'envoi, on refusionne une fois.
  local essai
  for essai in 1 2; do
    if ! git fetch -q "$DEPOT" "$BRANCHE" 2>/dev/null; then
      # Un dépôt neuf, encore vide : GitHub répond, mais la branche n'existe pas. Le premier envoi la crée.
      local code=0
      git ls-remote --exit-code --heads "$DEPOT" "$BRANCHE" >/dev/null 2>&1 || code=$?
      if [ "$code" = 2 ]; then
        if git push -q -u "$DEPOT" "$BRANCHE"; then echo "premier envoi : la branche $BRANCHE est créée sur GitHub"; return 0; fi
        echo "premier envoi refusé par GitHub : vérifie que l'ordinateur y est connecté (gh auth status)"
        return 1
      fi
      echo "GitHub injoignable : rien n'est envoyé, l'enregistrement reste sur cette machine"
      return 1
    fi
    local recu=0
    git merge-base --is-ancestor "$DEPOT/$BRANCHE" HEAD || recu=1
    if ! fusionner "$message"; then
      echo "fusion avec GitHub bloquée par un conflit : rien n'est envoyé, l'enregistrement reste sur cette machine"
      return 1
    fi
    # Refaits seulement si GitHub a apporté quelque chose : sinon, ils sont déjà à jour.
    if [ "$recu" = 1 ]; then
      "$PY" systeme/scripts/index.py >/dev/null || echo "index.py a échoué : les fichiers générés ne sont pas refaits"
      git add -A
      if ! git diff --cached --quiet; then git commit -q --no-verify -m "Fichiers générés, après fusion"; fi
    fi
    if git push -q "$DEPOT" "$BRANCHE"; then return 0; fi
  done
  echo "envoi GitHub refusé deux fois : l'enregistrement reste sur cette machine"
  return 1
}

recuperer() {
  sur_main || return 1
  git fetch -q "$DEPOT" "$BRANCHE" || { echo "GitHub injoignable : rien récupéré"; return 1; }
  local cible="$DEPOT/$BRANCHE"
  if git merge-base --is-ancestor "$cible" HEAD; then echo "déjà à jour"; return 0; fi
  if ! git merge-base --is-ancestor HEAD "$cible"; then
    echo "des enregistrements de cette machine ne sont pas sur GitHub : rien récupéré"
    return 1
  fi
  # Seuls les journaux en ajout seul peuvent attendre : ils se remettent en place ligne à ligne.
  local autres
  autres=$(git status --porcelain --untracked-files=no -- . ':!journal/log.md' ':!journal/routines.jsonl')
  if [ -n "$autres" ]; then
    echo "des changements non enregistrés attendent sur cette machine : rien récupéré"
    echo "$autres" | head -10
    return 1
  fi
  git merge -q --ff-only --autostash "$cible" || { echo "récupération échouée"; return 1; }
  echo "récupéré : $(git rev-parse --short HEAD)"
}

case "${1:-}" in
  envoyer) shift; envoyer "$@" ;;
  recuperer) recuperer ;;
  *) echo "usage : synchro.sh envoyer [message] | recuperer"; exit 2 ;;
esac
