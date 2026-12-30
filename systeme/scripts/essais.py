#!/usr/bin/env python3
"""Rejoue, dans une copie jetable du workspace, les pannes déjà rencontrées. À lancer avant de proposer un changement
au socle, ou après une mise à jour.

Usage : python3 systeme/scripts/essais.py [--garder]

Rien n'est touché dans le workspace : ses fichiers (suivis par Git, ou nouveaux et pas ignorés) sont copiés dans un
dossier temporaire, avec un faux dépôt privé à côté. Les essais y lancent les vrais scripts et la vraie commande de
la sauvegarde de nuit, lue dans systeme/routines.md.
  --garder : laisse le dossier temporaire en place, et donne son chemin, pour regarder ce qui s'est passé.
Code de sortie : 0 si tout passe, 1 si un essai échoue.
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import console  # noqa: E402
from lancer import bash_de_git  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASH = (bash_de_git() if os.name == "nt" else None) or "bash"  # sous Windows, « bash » seul lance WSL
ROUTINES = os.path.join("systeme", "routines.md")
ESSAI_ECHEC = "| Essai échec | — | `python3 -c \"raise SystemExit(1)\" && echo jamais` | à la demande | — | directe, passive : essai | sans IA | en place |"
ESSAI_MESURE = ("| Essai mesure | — | `python3 -c \"import os,json;json.dump({'skill':'essai','agent':'a','modele':'m'},"
                "open(os.environ['LANCER_MESURE'],'w'))\"` | à la demande | — | directe, passive : essai | sans IA | en place |")

resultats = []


def lancer(commande, dossier, **plus):
    r = subprocess.run(commande, cwd=dossier, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, **plus)
    return r.returncode, (r.stdout + r.stderr).strip()


def git(dossier, *args):
    return lancer(["git", *args], dossier)


def script(copie, nom, *args):
    return lancer([sys.executable, os.path.join("systeme", "scripts", nom), *args], copie)


def essai(nom, reussi, detail=""):
    resultats.append(reussi)
    print(("ok     " if reussi else "ÉCHEC  ") + nom + ("" if reussi or not detail else f" : {detail[-300:]}"))


def copier(base):
    """La copie du workspace, devenue un dépôt Git à elle, et son faux dépôt privé."""
    copie, prive = os.path.join(base, "workspace"), os.path.join(base, "prive.git")
    code, sortie = git(RACINE, "ls-files", "-co", "--exclude-standard", "-z")
    if code != 0:
        sys.exit("Ce dossier n'est pas un dépôt Git : les essais ont besoin de Git.")
    for rel in filter(None, sortie.split("\0")):
        source, cible = os.path.join(RACINE, rel), os.path.join(copie, rel)
        if not os.path.lexists(source):
            continue
        os.makedirs(os.path.dirname(cible), exist_ok=True)
        if os.path.islink(source):
            os.symlink(os.readlink(source), cible, target_is_directory=os.path.isdir(source))  # Windows distingue les deux
        elif os.path.isfile(source):
            shutil.copy2(source, cible)
    # un journal vierge : les essais ne dépendent pas de ce que les routines du workspace ont déjà fait
    for nom in ("routines.jsonl", "alertes.json", "alertes-routines.json"):
        try:
            os.remove(os.path.join(copie, "journal", nom))
        except OSError:
            pass
    git(base, "init", "-q", "--bare", prive)
    git(copie, "init", "-q", "-b", "main")
    code, sortie = lancer([BASH, "systeme/scripts/liens.sh"], copie)  # sans effet là où Git a déjà posé les liens
    essai("liens : .claude/skills et .agents/skills se posent", code == 0 and os.path.isdir(os.path.join(copie, ".claude", "skills")), sortie)
    for cle, valeur in (("user.name", "Essai"), ("user.email", "essai@example.invalid"), ("commit.gpgsign", "false")):
        git(copie, "config", cle, valeur)
    git(copie, "remote", "add", "prive", prive)
    git(copie, "add", "-A")
    git(copie, "commit", "-q", "--no-verify", "-m", "Départ")
    git(copie, "push", "-q", "prive", "main")
    # comme après l'installation : le vérificateur contrôle chaque commit fait à la main
    git(copie, "config", "core.hooksPath", os.path.join("systeme", "hooks"))
    return copie, prive


def envoyes(prive):
    return int(git(prive, "rev-list", "--count", "main")[1] or 0)


def ecrire(copie, rel, texte, ajouter=False):
    chemin = os.path.join(copie, rel)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "a" if ajouter else "w", encoding="utf-8") as f:
        f.write(texte)


def preparer_routines(copie):
    """Dans la copie : toutes les routines « en place », et deux routines d'essai à la fin du tableau."""
    with open(os.path.join(copie, ROUTINES), encoding="utf-8") as f:
        lignes = f.read().replace("| à construire |", "| en place |").splitlines()
    debut = next(i for i, l in enumerate(lignes) if l.startswith("| Routine |"))
    fin = debut
    while fin < len(lignes) and lignes[fin].startswith("|"):
        fin += 1
    lignes[fin:fin] = [ESSAI_ECHEC, ESSAI_MESURE]
    ecrire(copie, ROUTINES, "\n".join(lignes) + "\n")


def passages(copie, cle):
    try:
        with open(os.path.join(copie, "journal", "routines.jsonl"), encoding="utf-8") as f:
            return [p for p in map(json.loads, filter(str.strip, f)) if p.get("cle") == cle]
    except OSError:
        return []


def essais_premiere_sauvegarde(copie, base):
    """Un dépôt GitHub neuf, encore vide : la première nuit y crée la branche, la deuxième y ajoute."""
    vide = os.path.join(base, "vide.git")
    git(base, "init", "-q", "--bare", vide)
    git(copie, "remote", "set-url", "prive", vide)
    try:
        ecrire(copie, os.path.join("journal", "log.md"), "- essai · première nuit\n", ajouter=True)
        code, sortie = script(copie, "lancer.py", "sauvegarde-de-nuit")
        essai("sauvegarde : la première nuit crée la branche sur un dépôt vide", code == 0 and envoyes(vide) > 0, sortie)
        avant = envoyes(vide)
        ecrire(copie, os.path.join("journal", "log.md"), "- essai · deuxième nuit\n", ajouter=True)
        code, sortie = script(copie, "lancer.py", "sauvegarde-de-nuit")
        essai("sauvegarde : la deuxième nuit ajoute un seul enregistrement", code == 0 and envoyes(vide) == avant + 1, sortie)
    finally:
        git(copie, "remote", "set-url", "prive", os.path.join(base, "prive.git"))


def essais_sans_depot(copie, base):
    """Le cas de qui n'a pas de dépôt privé : la sauvegarde garde le travail sur la machine, et la mise à jour
    du socle passe par-dessus des fichiers personnalisés, jamais enregistrés, sans nom ni e-mail réglés dans Git."""
    local, amont = os.path.join(base, "sans-depot"), os.path.join(base, "socle-amont")
    for cible in (local, amont):
        git(base, "clone", "-q", copie, cible)
    git(local, "remote", "remove", "origin")
    env = dict(os.environ, HOME=base, XDG_CONFIG_HOME=base, GIT_CONFIG_NOSYSTEM="1", PYTHON=sys.executable)
    for cle in [c for c in env if c.startswith("GIT_AUTHOR") or c.startswith("GIT_COMMITTER")]:
        env.pop(cle)

    def synchro(*args):
        return lancer([BASH, "systeme/scripts/synchro.sh", *args], local, env=env)

    def compte():
        return int(git(local, "rev-list", "--count", "HEAD")[1] or 0)

    avant = compte()
    ecrire(local, os.path.join("journal", "log.md"), "- essai · sans dépôt\n", ajouter=True)
    code, sortie = synchro("envoyer")
    essai("sauvegarde : sans dépôt privé, le travail est enregistré sur la machine", code == 0 and compte() == avant + 1, sortie)

    # le socle avance sur le même fichier, à un autre endroit
    ecrire(amont, "AGENTS.md", "\nLigne de la prochaine version.\n", ajouter=True)
    for args in (("config", "user.name", "Essai"), ("config", "user.email", "essai@example.invalid"),
                 ("config", "commit.gpgsign", "false"), ("commit", "-qam", "Prochaine version")):
        git(amont, *args)
    git(local, "remote", "add", "socle", amont)
    agents = os.path.join(local, "AGENTS.md")
    with open(agents, encoding="utf-8") as f:
        texte = f.read()
    ecrire(local, "AGENTS.md", texte.replace("- Ton rôle :", "- Ton rôle (essai) :", 1))
    code, sortie = synchro("maj")
    with open(agents, encoding="utf-8") as f:
        texte = f.read()
    essai("mise à jour : elle passe sur un travail jamais enregistré, et garde les deux côtés",
          "socle : mis à jour" in sortie and "Ton rôle (essai)" in texte and "prochaine version" in texte, sortie)

    # un vrai conflit : la même ligne changée des deux côtés
    ecrire(amont, "AGENTS.md", texte.replace("Ligne de la prochaine version.", "Ligne du socle."))
    git(amont, "commit", "-qam", "Conflit")
    ecrire(local, "AGENTS.md", texte.replace("Ligne de la prochaine version.", "Ma ligne à moi."))
    code, sortie = synchro("maj")
    with open(agents, encoding="utf-8") as f:
        apres = f.read()
    essai("mise à jour : un conflit ne change rien et nomme le fichier",
          code == 1 and "AGENTS.md" in sortie and "Ma ligne à moi." in apres and "<<<<" not in apres, sortie)


def essais_syntaxe(copie):
    """Les scripts du socle doivent se compiler sans SyntaxWarning (Python 3.12+)."""
    mauvais = []
    dossier = os.path.join(copie, "systeme", "scripts")
    for nom in sorted(os.listdir(dossier)):
        if not nom.endswith(".py"):
            continue
        with open(os.path.join(dossier, nom), encoding="utf-8") as f:
            code = f.read()
        with warnings.catch_warnings(record=True) as vus:
            warnings.simplefilter("always", SyntaxWarning)
            compile(code, nom, "exec")
        for v in vus:
            mauvais.append(f"{nom}:{v.lineno}: {v.message}")
    essai("syntaxe : les scripts Python du socle se compilent sans SyntaxWarning", not mauvais, " ; ".join(mauvais))


# un faux « crontab » : comme le vrai, il refuse une ligne trop longue ; avec CRON_MUET, il dit oui et n'écrit rien
FAUX_CRONTAB = """#!/bin/sh
if [ "$1" = "-l" ]; then [ -f "$CRON_ESSAI" ] && cat "$CRON_ESSAI"; exit; fi
cat > "$CRON_ESSAI.nouveau"
if awk 'length($0) > 1000 { trop = 1 } END { exit !trop }' "$CRON_ESSAI.nouveau"; then
  echo '"-":1: command too long' >&2; exit 1
fi
[ -n "$CRON_MUET" ] || mv "$CRON_ESSAI.nouveau" "$CRON_ESSAI"
"""


def essais_routines(copie, base):
    """L'installation sous Linux, avec un faux crontab : un PATH de session trop long, et un planificateur qui ne fait rien."""
    if os.name == "nt":
        return
    outils, maison = os.path.join(base, "outils"), os.path.join(base, "maison")
    longs = [os.path.join(maison, "outils-" + "x" * 80 + str(i)) for i in range(30)]
    session = os.path.join(maison, ".claude", "rm-guard", "abc")
    for d in (outils, session, *longs):
        os.makedirs(d, exist_ok=True)
    faux = os.path.join(outils, "crontab")
    with open(faux, "w", encoding="utf-8") as f:
        f.write(FAUX_CRONTAB)
    os.chmod(faux, 0o755)
    cron = os.path.join(base, "crontab.txt")
    # dossier temporaire ailleurs : les faux dossiers de l'essai vivent dans le vrai, et seraient écartés pour ça
    ici = ("import sys, tempfile, platform; sys.path.insert(0, 'systeme/scripts'); platform.system = lambda: 'Linux'; "
           "import routines; vrai = routines.passager; maison = sys.argv.pop(1); "
           "routines.passager = lambda d: vrai(d) if not d.startswith(maison) or '.claude' in d else False; "
           "sys.exit(routines.main())")

    def poser(chemins, **plus):
        env = {**os.environ, "HOME": maison, "CRON_ESSAI": cron, "PATH": os.pathsep.join([outils, *chemins, "/usr/bin", "/bin"]), **plus}
        return lancer([sys.executable, "-c", ici, maison, "installer", "sauvegarde-de-nuit"], copie, env=env)

    def lignes():
        if not os.path.exists(cron):
            return []
        with open(cron, encoding="utf-8") as f:
            return f.read().splitlines()

    script(copie, "routines.py", "regler", "sauvegarde-de-nuit", "--etat", "à construire")
    code, sortie = poser([session], CRON_MUET="1")
    with open(os.path.join(copie, ROUTINES), encoding="utf-8") as f:
        ligne = next(l for l in f if "sauvegarde" in l.lower() and l.startswith("|"))
    essai("routines : pas « en place » quand le planificateur ne la montre pas", code == 1 and "| en place |" not in ligne, sortie)
    code, sortie = poser([session, longs[0]])
    l = "".join(lignes())
    essai("routines : le PATH garde tes dossiers, sans ceux de la session de l'agent",
          code == 0 and longs[0] in l and "rm-guard" not in l, sortie + l)
    code, sortie = poser([session, *longs])
    essai("routines : un PATH trop long pour cron est raccourci, et la routine s'installe",
          code == 0 and len(lignes()) == 1 and len(lignes()[0]) < 1000 and "/usr/bin" in lignes()[0], sortie)


def essais_sauvegarde(copie, prive):
    code, sortie = script(copie, "verifier.py")
    essai("le vérificateur passe sur la copie", code == 0, sortie)

    avant = envoyes(prive)
    ecrire(copie, os.path.join("journal", "log.md"), "- essai · une ligne de plus\n", ajouter=True)
    code, sortie = script(copie, "lancer.py", "sauvegarde-de-nuit")
    essai("sauvegarde : le travail du jour part vers le dépôt privé", code == 0 and envoyes(prive) == avant + 1, sortie)

    # la panne d'origine : une image sans sa ligne dans _images.md bloquait le commit, et le journal disait « succès »
    ecrire(copie, os.path.join("domaines", "essai-sans-ligne.png"), "image d'essai")
    code_verif, _ = script(copie, "verifier.py")
    avant = envoyes(prive)
    code, sortie = script(copie, "lancer.py", "sauvegarde-de-nuit")
    essai("sauvegarde : une erreur de rangement ne la bloque pas",
          code_verif == 1 and code == 0 and envoyes(prive) == avant + 1, f"vérificateur {code_verif}, sauvegarde {code} ; {sortie}")
    os.remove(os.path.join(copie, "domaines", "essai-sans-ligne.png"))

    gros = os.path.join(copie, "inbox", "essai-trop-gros.bin")
    os.makedirs(os.path.dirname(gros), exist_ok=True)
    with open(gros, "wb") as f:
        f.truncate(51 * 1024 * 1024)
    _, alerte = script(copie, "verifier.py")
    avant = envoyes(prive)
    code, sortie = script(copie, "lancer.py", "sauvegarde-de-nuit")
    essai("sauvegarde : un fichier de plus de 50 Mo l'arrête, et rien ne part",
          code == 1 and envoyes(prive) == avant and "essai-trop-gros.bin" in sortie, f"code {code} ; {sortie}")
    essai("vérificateur : le fichier trop gros est signalé", "essai-trop-gros.bin" in alerte, alerte)
    dernier = (passages(copie, "sauvegarde-de-nuit") or [{}])[-1]
    essai("journal : la sauvegarde arrêtée y laisse son vrai code", dernier.get("code") == 1, str(dernier)[:200])
    os.remove(gros)

    code, sortie = script(copie, "lancer.py", "sauvegarde-de-nuit")
    essai("sauvegarde : elle repart une fois le fichier retiré", code == 0, sortie)
    _, commande = script(copie, "lancer.py", "sauvegarde-de-nuit", "--essai")
    lancer(commande, copie, shell=True)
    code, sortie = lancer(commande, copie, shell=True)
    essai("sauvegarde : rien à enregistrer n'est pas un échec", code == 0, sortie)


def essais_journal(copie):
    code, _ = script(copie, "lancer.py", "essai-echec")
    dernier = (passages(copie, "essai-echec") or [{}])[-1]
    essai("journal : une commande qui échoue garde son code, même suivie d'une autre", code == 1 and dernier.get("code") == 1, str(dernier)[:200])

    script(copie, "lancer.py", "essai-mesure")
    vus = passages(copie, "essai-mesure")
    essai("journal : une routine directe qui lance une skill laisse un seul passage, avec sa mesure",
          len(vus) == 1 and vus[0].get("skill") == "essai", str(vus)[:200])


def essais_alerte(copie, base):
    maintenant = datetime.datetime.now().astimezone()
    faux = [{"cle": "rangement", "debut": maintenant - datetime.timedelta(hours=6), "code": 1, "sortie": ["essai d'échec"]},
            {"cle": "validation-de-nuit", "debut": maintenant - datetime.timedelta(days=5), "code": 0, "directe": True, "sortie": []}]
    for p in faux:
        p["debut"] = p["debut"].isoformat(timespec="seconds")
        p["fin"] = p["debut"]
        ecrire(copie, os.path.join("journal", "routines.jsonl"), json.dumps(p, ensure_ascii=False) + "\n", ajouter=True)
    agents = os.path.join(base, "agents")
    os.makedirs(agents, exist_ok=True)
    args = ("--sans-notification", "--attente", "0", "--agents", agents)
    _, sortie = script(copie, "alerte.py", *args)
    essai("alerte : une routine qui a échoué est signalée", "Rangement de nuit a échoué" in sortie, sortie)
    essai("alerte : une routine qui n'a pas tourné est signalée", "Validation de nuit n'a pas tourné" in sortie, sortie)
    with open(os.path.join(copie, "journal", "log.md"), encoding="utf-8") as f:
        essai("alerte : sa ligne arrive dans journal/log.md", "routine alerte-des-routines" in f.read())
    _, sortie = script(copie, "alerte.py", *args)
    essai("alerte : un même problème n'est signalé qu'une fois", sortie == "", sortie)


def essais_relecture(copie):
    """Ce qui évite que l'utilisateur croule sous la relecture : la validation de nuit dit « non lu », et une alerte
    qui dure devient une question dans les points ouverts."""
    vieux = (datetime.date.today() - datetime.timedelta(days=10)).isoformat()
    fiche = os.path.join("domaines", "operations", "essai-a-valider.md")
    ecrire(copie, fiche, f"---\ntype: livrable\nresume: Un livrable d'essai\nstatut: a-valider\ndomaine: operations\n"
                         f"cree: {vieux}\nmaj: {vieux}\n---\n# Essai\n")
    code, sortie = script(copie, "valider.py", "--jours", "3")
    with open(os.path.join(copie, fiche), encoding="utf-8") as f:
        entete = f.read()
    essai("validation de nuit : un fichier qui attend depuis 10 jours prend son statut de fin",
          code == 0 and "statut: a-valider" not in entete, sortie + entete[:200])
    try:
        with open(os.path.join(copie, "outbox", "ranges.md"), encoding="utf-8") as f:
            trace = f.read()
    except OSError:
        trace = ""
    essai("validation de nuit : sa trace dit « nuit, non lu »", "essai-a-valider.md · nuit, non lu" in trace, trace[-200:])
    with open(os.path.join(copie, "journal", "log.md"), encoding="utf-8") as f:
        essai("validation de nuit : le journal dit « sans lecture »", "par la nuit sans lecture" in f.read())
    os.remove(os.path.join(copie, fiche))

    # une erreur du vérificateur qui dure : le premier passage retient le jour où elle est apparue
    ecrire(copie, os.path.join("domaines", "essai-sans-ligne.png"), "image d'essai")
    code, sortie = script(copie, "points_ouverts.py")
    ouverts = os.path.join(copie, "systeme", "bureau", "points-ouverts.md")
    with open(ouverts, encoding="utf-8") as f:
        premier = f.read()
    essai("points ouverts : le fichier s'écrit, sans alerte le premier jour",
          code == 0 and "## Projets" in premier and "## Alertes à trancher" not in premier, sortie + premier[-300:])
    etat = os.path.join(copie, "journal", "alertes.json")
    with open(etat, encoding="utf-8") as f:
        vues = json.load(f)
    with open(etat, "w", encoding="utf-8") as f:
        json.dump({cle: (datetime.date.today() - datetime.timedelta(days=5)).isoformat() for cle in vues}, f)
    script(copie, "points_ouverts.py")
    with open(ouverts, encoding="utf-8") as f:
        second = f.read()
    essai("points ouverts : une alerte présente depuis 3 jours devient une question à trancher",
          "## Alertes à trancher" in second and "_images.md" in second, second[-300:])
    os.remove(os.path.join(copie, "domaines", "essai-sans-ligne.png"))


def essais_portes(copie):
    """Les deux portes et le bureau : un fichier validé quitte outbox/ pour rejoindre sa fiche, et un ancien bureau/ à
    la racine passe dans systeme/bureau/ sans rien écraser."""
    vieux = (datetime.date.today() - datetime.timedelta(days=10)).isoformat()
    fiche = os.path.join("domaines", "operations", "essai-facture.md")
    ecrire(copie, fiche, f"---\ntype: livrable\nresume: Une facture d'essai\nstatut: a-valider\ndomaine: operations\n"
                         f"cree: {vieux}\nmaj: {vieux}\nfichier: outbox/essai-facture.pdf (revient ici après l'envoi)\n---\n# Facture\n")
    ecrire(copie, os.path.join("outbox", "essai-facture.pdf"), "%PDF-1.4 essai")
    code, sortie = script(copie, "valider.py", "--jours", "3")
    with open(os.path.join(copie, fiche), encoding="utf-8") as f:
        entete = f.read()
    essai("outbox : le PDF validé quitte outbox/ et rejoint sa fiche",
          code == 0 and not os.path.exists(os.path.join(copie, "outbox", "essai-facture.pdf"))
          and os.path.exists(os.path.join(copie, "domaines", "operations", "essai-facture.pdf")), sortie)
    essai("outbox : le champ fichier suit le déplacement", "fichier: domaines/operations/essai-facture.pdf\n" in entete, entete[:300])
    # une fiche validée avant la règle : --ramener range son fichier resté dans outbox/
    ecrire(copie, fiche, entete.replace("fichier: domaines/operations/essai-facture.pdf", "fichier: outbox/essai-facture.pdf"))
    os.replace(os.path.join(copie, "domaines", "operations", "essai-facture.pdf"), os.path.join(copie, "outbox", "essai-facture.pdf"))
    code, sortie = script(copie, "valider.py", "--ramener")
    essai("outbox : --ramener range le fichier d'une fiche déjà validée",
          code == 0 and os.path.exists(os.path.join(copie, "domaines", "operations", "essai-facture.pdf")), sortie)
    os.remove(os.path.join(copie, fiche))
    os.remove(os.path.join(copie, "domaines", "operations", "essai-facture.pdf"))

    # ce qui traîne : plusieurs fichiers pour une fiche close, un fichier cité dans le texte, un double, un orphelin
    def poser_fiche(nom, statut, champ="", texte=""):
        ecrire(copie, os.path.join("domaines", "operations", nom + ".md"), f"---\ntype: livrable\nresume: Un essai\nstatut: {statut}\n"
               f"domaine: operations\ncree: {vieux}\nmaj: {vieux}\n{champ}---\n# Essai\n{texte}")

    def est(*parties):
        return os.path.exists(os.path.join(copie, *parties))

    noms = ("essai-a.png", "essai-b.svg", "essai-cite.pdf", "essai-double.pdf", "essai-seul.txt", "essai-neuf.txt", "essai-vivant.pdf")
    for nom in noms:
        ecrire(copie, os.path.join("outbox", nom), nom)
        if nom != "essai-neuf.txt":
            os.utime(os.path.join(copie, "outbox", nom), (time.time() - 10 * 86400,) * 2)
    poser_fiche("essai-lot", "clos", "fichier: [outbox/essai-a.png, outbox/essai-b.svg]\n")
    poser_fiche("essai-texte", "clos", texte="[Le PDF](../../outbox/essai-cite.pdf)\n")
    poser_fiche("essai-double", "clos", "fichier: outbox/essai-double.pdf\n")
    ecrire(copie, os.path.join("domaines", "operations", "essai-double.pdf"), "essai-double.pdf")
    poser_fiche("essai-en-cours", "en-cours", texte="À envoyer : `outbox/essai-vivant.pdf`\n")
    code, sortie = script(copie, "valider.py", "--jours", "3")
    ici = ("domaines", "operations")
    essai("outbox : tous les fichiers d'une fiche close la rejoignent",
          code == 0 and est(*ici, "essai-a.png") and est(*ici, "essai-b.svg") and not est("outbox", "essai-a.png"), sortie)
    with open(os.path.join(copie, *ici, "essai-texte.md"), encoding="utf-8") as f:
        texte = f.read()
    essai("outbox : un fichier cité dans le texte d'une fiche close la rejoint, et le lien suit",
          est(*ici, "essai-cite.pdf") and "](essai-cite.pdf)" in texte, sortie + texte[-120:])
    essai("outbox : un double et un fichier sans fiche vont à la poubelle, rien n'est supprimé",
          est("outbox", "poubelle", "essai-double.pdf") and est(*ici, "essai-double.pdf") and est("outbox", "poubelle", "essai-seul.txt"), sortie)
    essai("outbox : un fichier récent, ou cité par une fiche en cours, reste là",
          est("outbox", "essai-neuf.txt") and est("outbox", "essai-vivant.pdf"), sortie)
    shutil.rmtree(os.path.join(copie, "outbox", "poubelle"), ignore_errors=True)
    for nom in noms:
        for lieu in (("outbox",), ici):
            if est(*lieu, nom):
                os.remove(os.path.join(copie, *lieu, nom))
    for nom in ("essai-lot", "essai-texte", "essai-double", "essai-en-cours"):
        os.remove(os.path.join(copie, *ici, nom + ".md"))

    # un AIOS d'avant : son bureau/ à la racine passe dans systeme/bureau/, sans écraser ce qui y est déjà
    ecrire(copie, os.path.join("bureau", "points", "2000-01-01.md"), "# Point d'essai\n")
    ecrire(copie, os.path.join("bureau", "questions.md"), "# Questions d'essai, différentes\n")
    code, sortie = script(copie, "index.py")
    essai("bureau : index.py déplace un point du jour resté à la racine",
          os.path.exists(os.path.join(copie, "systeme", "bureau", "points", "2000-01-01.md"))
          and not os.path.exists(os.path.join(copie, "bureau", "points", "2000-01-01.md")), sortie)
    essai("bureau : un fichier présent des deux côtés n'est pas écrasé",
          os.path.exists(os.path.join(copie, "bureau", "questions.md")), sortie)
    _, alerte = script(copie, "verifier.py")
    essai("bureau : le vérificateur signale ce qui reste à la racine", "bureau/ existe encore" in alerte, alerte)
    shutil.rmtree(os.path.join(copie, "bureau"))
    os.remove(os.path.join(copie, "systeme", "bureau", "points", "2000-01-01.md"))


def essais_projet(copie):
    """Clore et rouvrir un projet, sans interface ni plugin."""
    rel, chemin = "projets/essai-salon.md", os.path.join(copie, "projets", "essai-salon.md")
    texte = ("---\ntype: projet\nresume: Un salon d'essai\nstatut: actif\ndomaine: operations\nprochaine_etape: Ranger\ncree: 2026-01-02\n"
             "maj: 2026-01-02\n---\n# Salon\nLe mot statut: actif reste ici.\n\n## Tâches\n- [x] Réserver\n- [ ] Ranger le stand\n")
    ecrire(copie, rel, texte)

    def lire(p=chemin):
        with open(p, encoding="utf-8") as f:
            return f.read()

    code, sortie = script(copie, "projet.py", "clore", "essai-salon", "--essai")
    essai("projet : --essai ne change rien et dit les tâches ouvertes", code == 0 and lire() == texte and "Ranger le stand" in sortie, sortie)
    code, sortie = script(copie, "projet.py", "clore", "essai-salon")
    jour = datetime.date.today().isoformat()
    attendu = texte.replace("statut: actif\ndomaine", "statut: clos\ndomaine").replace("maj: 2026-01-02", f"maj: {jour}")
    essai("projet : clore ne change que le statut et maj, et le sort des projets actifs",
          code == 0 and lire() == attendu and "essai-salon" not in lire(os.path.join(copie, "AGENTS.md")), sortie)
    code, sortie = script(copie, "projet.py", "rouvrir", rel)
    essai("projet : rouvrir le remet dans les projets actifs",
          code == 0 and "statut: actif\ndomaine" in lire() and "essai-salon" in lire(os.path.join(copie, "AGENTS.md")), sortie)
    refus = [script(copie, "projet.py", "clore", x)[0] for x in ("n-existe-pas", "../AGENTS", "_index")]
    essai("projet : ce qui n'est pas un projet est refusé", all(refus), str(refus))
    os.remove(chemin)
    script(copie, "index.py")


def essais_commentaires(copie):
    """Lire et régler les commentaires des fiches, sans interface."""
    rel = "systeme/bureau/commentaires.json"
    chemin = os.path.join(copie, *rel.split("/"))
    garde = None
    if os.path.isfile(chemin):
        with open(chemin, encoding="utf-8") as f:
            garde = f.read()
        os.remove(chemin)
    code, sortie = script(copie, "commentaires.py")
    essai("commentaires : aucun fichier, aucun commentaire", code == 0 and "Aucun" in sortie, sortie)
    deux = [{"id": "c-recent01", "fiche": "AGENTS.md", "cree": "2026-01-03 09:00", "texte": "Le second"},
            {"id": "c-ancien01", "fiche": "projets/perdu.md", "cree": "2026-01-02 09:00", "citation": "un passage", "ligne": 4, "texte": "Le premier"}]
    ecrire(copie, rel, json.dumps({"note": "à garder", "commentaires": deux}, ensure_ascii=False))
    code, sortie = script(copie, "commentaires.py")
    essai("commentaires : la liste, le plus ancien d'abord, avec son passage et sa fiche perdue",
          code == 0 and -1 < sortie.find("Le premier") < sortie.find("Le second") and "un passage" in sortie and "introuvable" in sortie, sortie)
    code, sortie = script(copie, "commentaires.py", "regler", "c-ancien01", "--fait", "corrigé")
    with open(chemin, encoding="utf-8") as f:
        reste = json.load(f)
    with open(os.path.join(copie, "journal", "log.md"), encoding="utf-8") as f:
        journal = f.read()
    essai("commentaires : regler ne retire que le sien et le note au journal",
          code == 0 and reste == {"note": "à garder", "commentaires": deux[:1]} and "commentaire projets/perdu.md | corrigé" in journal, sortie)
    ecrire(copie, rel, "{cassé")
    code, sortie = script(copie, "commentaires.py", "regler", "c-recent01")
    with open(chemin, encoding="utf-8") as f:
        essai("commentaires : un fichier illisible n'est jamais écrasé", code == 1 and f.read() == "{cassé", sortie)
    os.remove(chemin)
    if garde is not None:
        ecrire(copie, rel, garde)


def essais_accents(copie):
    """Une sortie Windows (cp1252), et un planificateur qui répond dans le codage de la console."""
    ecrire(copie, "projets/essai-accents.md", "---\ntype: projet\nresume: Un essai\nstatut: actif\ndomaine: operations\n"
           "prochaine_etape: Finir\ncree: 2026-01-02\nmaj: 2026-01-02\n---\n# Été\n\n- [ ] Fêter ça → bientôt\n")
    env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
    code, sortie = lancer([sys.executable, os.path.join("systeme", "scripts", "projet.py"), "clore", "essai-accents", "--essai"], copie, env=env)
    essai("accents : une commande lue par l'agent sous Windows garde é et →", code == 0 and "actif → clos" in sortie and "Fêter ça" in sortie, sortie)
    os.remove(os.path.join(copie, "projets", "essai-accents.md"))
    essai("accents : un dossier « Émilie » se relit quel que soit le codage",
          console.texte("C:\\Émilie".encode("utf-8")) == console.texte("C:\\Émilie".encode("cp850")) == "C:\\Émilie")


def main():
    base = tempfile.mkdtemp(prefix="aios-essais-")
    try:
        copie, prive = copier(base)
        preparer_routines(copie)
        essais_syntaxe(copie)
        essais_routines(copie, base)
        essais_sauvegarde(copie, prive)
        essais_premiere_sauvegarde(copie, base)
        essais_sans_depot(copie, base)
        essais_journal(copie)
        essais_alerte(copie, base)
        essais_relecture(copie)
        essais_portes(copie)
        essais_projet(copie)
        essais_commentaires(copie)
        essais_accents(copie)
    finally:
        if "--garder" in sys.argv[1:]:
            print(f"Copie gardée : {base}")
        else:
            shutil.rmtree(base, ignore_errors=True)
    rates = resultats.count(False)
    print(f"{len(resultats) - rates} essai(s) sur {len(resultats)} passent." if rates else f"Les {len(resultats)} essais passent.")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
