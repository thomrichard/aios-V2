#!/usr/bin/env bash
# Garde en accord les copies du workspace (un ordinateur, un serveur) et GitHub, qui fait foi.
#   synchro.sh envoyer [message]  enregistre tout, fusionne GitHub, refait les fichiers générés, puis envoie.
#                                 La sauvegarde de nuit ; sur un serveur, la fermeture de la journée, après le « valide ».
#   synchro.sh recuperer          récupère GitHub sans fusion. Si quelque chose bloque, ne touche à rien et sort en échec.
#   synchro.sh enregistrer [message]  garde le travail dans Git, sur cette machine, sans rien envoyer.
#   synchro.sh maj                met à jour le socle : enregistre d'abord ton travail, fusionne la nouvelle version,
#                                 met à jour les plugins branchés, refait les fichiers générés, puis vérifie.
#                                 Un conflit : rien ne change, et la liste des fichiers s'affiche.
# Les fichiers générés (merge=ours dans .gitattributes) ne se fusionnent pas : index.py les refait après la fusion.
# Les journaux en ajout seul se fusionnent ligne à ligne (merge=union).
# Le dépôt visé : « prive » s'il existe, sinon « origin » (jamais le socle) ; la branche : main.
# Sans dépôt, « envoyer » enregistre sur cette machine seulement, et ce n'est pas un échec.
set -u
cd "$(dirname "$0")/../.." || exit 1

# Le socle s'appelait « aios-V2 » avant janvier 2027 : les deux noms comptent, une ancienne copie garde l'ancien.
est_le_socle() { git remote get-url "$1" 2>/dev/null | grep -qiE 'thomrichard/aios-(socle|v2)(\.git)?/?$'; }
DEPOT=""
if git remote get-url prive >/dev/null 2>&1; then DEPOT=prive
elif git remote get-url origin >/dev/null 2>&1 && ! est_le_socle origin; then DEPOT=origin; fi
# Git refuse d'enregistrer sans nom ni e-mail. Sur une machine où ils ne sont pas réglés, on signe « AIOS », pour ce passage.
if [ -z "$(git config user.email)" ] && [ -z "${GIT_AUTHOR_EMAIL:-}" ]; then
  export GIT_AUTHOR_NAME="AIOS" GIT_AUTHOR_EMAIL="aios@localhost" GIT_COMMITTER_NAME="AIOS" GIT_COMMITTER_EMAIL="aios@localhost"
fi
# Le Python : celui que donne lancer.py (PYTHON), sinon le premier qui marche vraiment. Sous Windows, « python3 » est
# souvent une coquille vide qui ouvre le Microsoft Store : la trouver ne suffit pas.
PY="${PYTHON:-}"
if [ -z "$PY" ]; then for PY in python3 python py; do "$PY" -c "" >/dev/null 2>&1 && break; done; fi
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

enregistrer() {
  sur_main || return 1
  "$PY" systeme/scripts/verifier.py --sauvegarde || return 1
  # Les fichiers générés partent à jour dans le même enregistrement que le travail du jour.
  "$PY" systeme/scripts/index.py >/dev/null || echo "index.py a échoué : les fichiers générés ne sont pas refaits"
  git add -A || return 1
  if ! git diff --cached --quiet; then git commit -q --no-verify -m "$1" || return 1; fi
}

envoyer() {
  local message="${1:-Sauvegarde de nuit}"
  enregistrer "$message" || return 1
  if [ -z "$DEPOT" ]; then
    echo "enregistré sur cette machine seulement : pas de dépôt privé, donc pas de copie ailleurs"
    return 0
  fi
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

mettre_a_jour() {
  sur_main || return 1
  # Un clone jamais renommé : le socle s'appelle encore « origin ».
  if ! git remote get-url socle >/dev/null 2>&1; then
    if est_le_socle origin; then git remote rename origin socle >/dev/null 2>&1; fi
    git remote get-url socle >/dev/null 2>&1 || { echo "le distant « socle » manque : git remote add socle https://github.com/thomrichard/aios-socle"; return 1; }
  fi
  git fetch -q socle main || { echo "GitHub injoignable : rien n'a changé"; return 1; }
  if git merge-base --is-ancestor socle/main HEAD; then
    echo "socle : déjà à jour"
  else
    enregistrer "Avant la mise à jour du socle" || { echo "ton travail n'a pas pu être enregistré : rien n'est mis à jour"; return 1; }
    DEPOT=socle
    if ! fusionner "Avant la mise à jour du socle"; then
      echo "rien n'est mis à jour : ton AIOS est resté comme avant, et ton travail est enregistré"
      return 1
    fi
    echo "socle : mis à jour ($(git rev-parse --short socle/main))"
  fi
  local code=0
  "$PY" systeme/scripts/plugins.py maj || { echo "les plugins n'ont pas pu se mettre à jour : relance plus tard « plugins.py maj »"; code=1; }
  enregistrer "Mise à jour du socle et des plugins" || code=1
  "$PY" systeme/scripts/verifier.py || code=1
  return $code
}

recuperer() {
  sur_main || return 1
  [ -n "$DEPOT" ] || { echo "pas de dépôt privé : rien à récupérer"; return 1; }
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
  enregistrer) enregistrer "${2:-Travail enregistré}" ;;
  maj) mettre_a_jour; exit $? ;;
  *) echo "usage : synchro.sh envoyer [message] | recuperer | enregistrer [message] | maj"; exit 2 ;;
esac
