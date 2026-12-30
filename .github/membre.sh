# Joue un nouveau membre : son dossier a un espace et un accent, et rien n'est réglé d'avance.
rates=0
pas() { echo; echo "=== $1"; shift; "$@"; c=$?; if [ $c -eq 0 ]; then echo "--- ok"; else echo "--- ÉCHEC (code $c)"; rates=$((rates+1)); fi; }
D="$RUNNER_TEMP/Émilie/Mon AIOS"; mkdir -p "$(dirname "$D")"
git clone -q "$GITHUB_WORKSPACE" "$D"; cd "$D" || exit 1
git remote rename origin socle; git remote set-url socle https://github.com/thomrichard/aios-V2.git
git switch -q -C main; git config user.name Essai; git config user.email essai@example.invalid
pas "liens.sh" bash systeme/scripts/liens.sh
pas "les skills se lisent par .claude/skills" test -f .claude/skills/rangement/SKILL.md
pas "git ne voit rien changer après les liens" bash -c 'git status --short; test -z "$(git status --short)"'
pas "index.py" $PY systeme/scripts/index.py
pas "verifier.py" $PY systeme/scripts/verifier.py
pas "plugins : interface" $PY systeme/scripts/plugins.py telecharger interface
pas "plugins : pont" $PY systeme/scripts/plugins.py telecharger pont
pas "plugins : projets" $PY systeme/scripts/plugins.py telecharger projets
curl -fsSL "https://raw.githubusercontent.com/thomrichard/aios-plugin-interface/${INTERFACE_REF:-windows-service}/service.py" -o plugins/interface/service.py
pas "plugins : liste" $PY systeme/scripts/plugins.py liste
pas "la carte du second cerveau" node plugins/interface/refresh/run.mjs
printf -- '---\ntype: projet\nresume: Un essai\nstatut: actif\ndomaine: operations\nprochaine_etape: Finir\ncree: 2026-12-01\nmaj: 2026-12-01\n---\n# Été à Noël\n\n- [ ] Une tâche\n' > projets/essai-ete.md
pas "service : installer" $PY systeme/scripts/interface.py installer
pas "service : etat, reconnu" bash -c "$PY systeme/scripts/interface.py etat | tee '$RUNNER_TEMP/e.txt'; grep -q 'en place' '$RUNNER_TEMP/e.txt'"
pas "service : réinstaller" $PY systeme/scripts/interface.py installer
url=$($PY systeme/scripts/interface.py etat | grep -o 'http://localhost:[0-9]*' | head -1); url=${url:-http://localhost:50000}
for p in bureau outbox fichiers routines competences connecteurs reglages orbite plugins/projets plugins/pont local/files local/commentaires local/orbite/arbre; do
  pas "page $p" bash -c "c=\$(curl -s -o /dev/null -w '%{http_code}' '$url/$p'); [ \$c = 301 ] || [ \$c = 302 ] || [ \$c = 200 ] || c2=\$(curl -s -o /dev/null -w '%{http_code}' '$url/$p/'); echo \"\$c \$c2\"; [ \"\${c2:-\$c}\" = 200 ] || [ \$c = 302 ] || [ \$c = 301 ]"
done
poste() { r=$(curl -s -XPOST -H 'Content-Type: application/json' --data-binary "$2" "$url$1"); echo "$r" | cut -c1-400; echo "$r" | grep -q '"ok":true'; }
pas "clore le projet depuis l'interface" poste /local/projet '{"chemin":"projets/essai-ete.md","action":"clore"}'
pas "la fiche est close, ses accents intacts" bash -c 'cat projets/essai-ete.md; grep -q "^statut: clos" projets/essai-ete.md && grep -q "Été à Noël" projets/essai-ete.md'
printf '{"action":"ajouter","fiche":"projets/essai-ete.md","texte":"Vérifie l’été"}' > "$RUNNER_TEMP/c.json"
pas "laisser un commentaire" poste /local/commentaires "@$RUNNER_TEMP/c.json"
pas "le lire sans l'interface" bash -c "$PY systeme/scripts/commentaires.py | tee '$RUNNER_TEMP/l.txt'; grep -q 'essai-ete' '$RUNNER_TEMP/l.txt'"
pas "le régler" bash -c "$PY systeme/scripts/commentaires.py regler \$($PY systeme/scripts/commentaires.py --json | grep -o 'c-[0-9a-f]*' | head -1) --fait 'été vérifié'"
pas "rouvrir le projet" $PY systeme/scripts/projet.py rouvrir essai-ete
pas "routines : etat" $PY systeme/scripts/routines.py etat
pas "routines : installer" $PY systeme/scripts/routines.py installer points-ouverts validation-de-nuit alerte-des-routines
pas "routines : en place" bash -c "$PY systeme/scripts/routines.py etat"
[ "$RUNNER_OS" = Linux ] && crontab -l
if [ "$RUNNER_OS" = Windows ]; then export MSYS_NO_PATHCONV=1; schtasks /query /fo csv /nh | grep -i "sm4rt\|aios"; t=$(schtasks /query /fo csv /nh | grep -i "points-ouverts" | head -1 | cut -d'"' -f2); pas "le planificateur lance vraiment une routine ($t)" bash -c "schtasks /run /tn '$t' && sleep 20 && cat journal/routines.jsonl && grep -q points-ouverts journal/routines.jsonl"; unset MSYS_NO_PATHCONV
else pas "la ligne de crontab marche vraiment" bash -c 'l=$(crontab -l | grep points-ouverts | cut -d" " -f6-); echo "$l"; env -i HOME="$HOME" PATH=/usr/bin:/bin sh -c "$l"; cat journal/routines.jsonl; grep -q points-ouverts journal/routines.jsonl'; fi
pas "alerte des routines" $PY systeme/scripts/alerte.py
pas "routines : retirer" $PY systeme/scripts/routines.py retirer points-ouverts validation-de-nuit alerte-des-routines
pas "routines : bien retirées" bash -c "$PY systeme/scripts/routines.py etat | tee '$RUNNER_TEMP/r.txt'; ! grep -q 'autre AIOS\|machine : en place' '$RUNNER_TEMP/r.txt'"
mkdir -p "$RUNNER_TEMP/faux"; printf '#!/bin/sh\necho "Python was not found; run without arguments to install from the Microsoft Store" >&2\nexit 49\n' > "$RUNNER_TEMP/faux/python3"; chmod +x "$RUNNER_TEMP/faux/python3"
git config core.hooksPath systeme/hooks
echo "- essai" >> journal/log.md; git config core.safecrlf false
if [ "$RUNNER_OS" = Windows ]; then
  pas "commit à la main, avec le faux python3" env PATH="$RUNNER_TEMP/faux:$PATH" git commit -qm "à la main" journal/log.md
  echo "- essai" >> journal/log.md
  pas "enregistrer, avec le faux python3" env PATH="$RUNNER_TEMP/faux:$PATH" bash systeme/scripts/synchro.sh enregistrer "essai"
fi
pas "enregistrer son travail" bash systeme/scripts/synchro.sh enregistrer "essai"
git log --oneline -2
pas "mettre à jour en une commande" bash systeme/scripts/synchro.sh maj
pas "service : retirer" $PY systeme/scripts/interface.py retirer
echo; [ $rates -eq 0 ] && echo "TOUT PASSE" || echo "$rates ÉCHEC(S)"
[ $rates -eq 0 ]
