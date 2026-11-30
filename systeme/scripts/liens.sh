#!/bin/sh
# Crée .claude/skills et .agents/skills, deux liens vers skills/.
# Mac / Linux : des liens symboliques. Windows (Git Bash) : des jonctions, sans droits d'administrateur.
# Sous Windows, Git dépose ces liens comme de simples fichiers texte (« ../skills ») : on les remplace.
cd "$(dirname "$0")/../.." || exit 1
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) windows=1 ;; esac
mkdir -p .claude .agents
for d in .claude .agents; do
  lien="$d/skills"
  if [ -f "$lien" ] && [ ! -L "$lien" ]; then rm "$lien"; fi
  [ -e "$lien" ] && continue
  if [ -n "$windows" ]; then
    # MSYS_NO_PATHCONV : sinon Git Bash prend /c et /J pour des chemins.
    MSYS_NO_PATHCONV=1 cmd /c mklink /J "$d\\skills" skills >/dev/null || exit 1
  else
    ln -s ../skills "$lien"
  fi
done
# Windows : Git verrait la jonction à la place du fichier texte, et ramasserait les skills à travers elle.
# On lui dit de ne pas y toucher, et d'ignorer ce qu'elle contient.
if [ -n "$windows" ] && [ -d .git ]; then
  git update-index --skip-worktree .claude/skills .agents/skills 2>/dev/null
  for m in /.claude/skills/ /.agents/skills/; do
    grep -qxF "$m" .git/info/exclude 2>/dev/null || echo "$m" >> .git/info/exclude
  done
fi
echo "Liens en place : .claude/skills et .agents/skills pointent vers skills/"
