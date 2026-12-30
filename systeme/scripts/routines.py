#!/usr/bin/env python3
r"""Met en place les routines de systeme/routines.md : chacune part à l'heure de sa colonne Cron, par
systeme/scripts/lancer.py, sans que tu aies une discussion ouverte.

Usage : python3 systeme/scripts/routines.py installer <routine>... | --toutes
        python3 systeme/scripts/routines.py retirer <routine>... | --toutes
        python3 systeme/scripts/routines.py etat
        python3 systeme/scripts/routines.py regler <routine> [--cron "<cron>"] [--etat <état>] [--plafond <texte>]
                                                  [--niveau petit|moyen|grand]
  regler    : réécrit l'horaire, l'état ou le plafond de la routine dans systeme/routines.md, et le niveau de sa
              skill dans systeme/modeles.md. Rien d'autre ne change ; le planificateur ne relit pas le tableau :
              après un nouvel horaire, réinstalle la routine. L'onglet Routines de l'interface passe par lui.
  <routine> : ce que lance lancer.py, sa skill (rangement) ou son nom en minuscules avec des tirets
              (« Validation de nuit » → validation-de-nuit). `etat` les liste.
  --toutes  : toutes les routines du tableau, sauf celles « en pause » ou « à la demande ».
  --essai   : affiche ce qui serait écrit, sans rien faire.
  --prefixe : le début du nom des tâches (com.sm4rt par défaut), pour deux AIOS sur la même machine.

macOS : une tâche launchd par routine, ~/Library/LaunchAgents/<prefixe>.<routine>.plist ; son journal dans
~/Library/Logs/sm4rt-<routine>.log. Un Mac qui dort lance la routine à son réveil.
Linux : une ligne par routine dans ta crontab, repérée par « # <prefixe>.<routine> ».
Windows : une tâche par routine dans le Planificateur de tâches, nommée <prefixe>.<routine>, sans droits
d'administrateur ; son journal dans %LOCALAPPDATA%\sm4rt\<routine>.log. Un PC éteint ou en veille lance la
routine dès qu'il le peut. (Sous Windows, écris python au lieu de python3.)
L'état de la routine passe à « en place » (installer) ou « à construire » (retirer) dans systeme/routines.md.
"""
import os
import platform
import plistlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from xml.etree import ElementTree
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import console  # noqa: E402
from index import tableau  # noqa: E402
from lancer import cle_de  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TABLEAU = os.path.join(RACINE, "systeme", "routines.md")
LANCER = os.path.join(RACINE, "systeme", "scripts", "lancer.py")
HORS = ("en pause", "à la demande")


def routines():
    """Les routines du tableau : {id, nom, skill, commande, cron, etat}."""
    out = []
    for r in tableau(TABLEAU, "Routine"):
        skill = r.get("Skill", "").strip("` ")
        skill = "" if skill in ("—", "-") else skill
        commande = r.get("Commande", "").strip("` ")
        commande = "" if commande in ("—", "-") else commande
        out.append({"id": skill or cle_de(r["Routine"]), "nom": r["Routine"], "skill": skill, "commande": commande,
                    "cron": r.get("Cron", "").strip("` "), "etat": r.get("État", "").strip()})
    return out


def champ(texte, mini, maxi):
    """Un champ de cron : None pour « * », sinon la liste de ses valeurs (nombres et listes, sans pas ni plages)."""
    if texte == "*":
        return None
    valeurs = []
    for morceau in texte.split(","):
        if not re.fullmatch(r"\d+", morceau) or not mini <= int(morceau) <= maxi:
            raise ValueError(f"« {texte} » : seuls les nombres et les listes (1,4) sont pris en charge")
        valeurs.append(int(morceau))
    return valeurs


def calendrier(cron):
    """Le cron en StartCalendarInterval de launchd : une liste d'horaires."""
    parts = cron.split()
    if len(parts) != 5:
        raise ValueError(f"cron « {cron} » : il faut cinq champs")
    noms = [("Minute", 0, 59), ("Hour", 0, 23), ("Day", 1, 31), ("Month", 1, 12), ("Weekday", 0, 7)]
    horaires = [{}]
    for texte, (nom, mini, maxi) in zip(parts, noms):
        valeurs = champ(texte, mini, maxi)
        if valeurs is not None:
            horaires = [dict(h, **{nom: v}) for h in horaires for v in valeurs]
    return horaires


def verifier(r):
    """Ce qui empêche une routine de tourner, ou None."""
    if not r["cron"]:
        return "pas d'horaire dans la colonne Cron"
    if r["skill"] and not os.path.exists(os.path.join(RACINE, "skills", r["skill"], "SKILL.md")):
        return f"la skill {r['skill']} n'existe pas dans skills/"
    if not r["skill"] and not r["commande"]:
        return "ni skill ni commande"
    if re.search(r"\bpush\b.*\bprive\b", r["commande"]):
        git = subprocess.run(["git", "-C", RACINE, "remote", "get-url", "prive"], capture_output=True)
        if git.returncode:
            return "pas de dépôt privé (distant `prive`) : ajoute-le d'abord, avec `git remote add prive <adresse>`"
    return None


def changer_cases(chemin, premiere, trouve, valeurs, ajout=None):
    """Réécrit des cases d'une ligne du premier tableau de ce fichier dont la première colonne s'appelle premiere :
    la ligne dont la première case vérifie trouve(case). valeurs : {colonne: texte}. Sans ligne trouvée, ajout (une
    fonction des en-têtes qui rend les cases) ajoute une ligne au bout du tableau. Renvoie True si le fichier a changé."""
    with open(chemin, encoding="utf-8", newline="") as f:
        lignes = f.read().split("\n")
    entetes, derniere = None, -1
    for i, ligne in enumerate(lignes):
        if not ligne.startswith("|"):
            if entetes:
                break
            continue
        cases = ligne.rstrip("\r").strip().strip("|").split("|")
        if entetes is None:
            if cases[0].strip() == premiere:
                entetes = [c.strip() for c in cases]
            continue
        derniere = i
        if set(cases[0].strip()) <= set("-: "):
            continue
        if trouve(cases[0].strip()):
            if any(c not in entetes for c in valeurs):
                return False
            for c, v in valeurs.items():
                cases[entetes.index(c)] = f" {v} "
            lignes[i] = "|" + "|".join(cases) + "|" + ("\r" if ligne.endswith("\r") else "")
            break
    else:
        if not entetes or not ajout or derniere < 0:
            return False
        lignes.insert(derniere + 1, "| " + " | ".join(ajout(entetes)) + " |")
    if entetes is None:
        return False
    temporaire = chemin + ".tmp"
    with open(temporaire, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lignes))
    os.replace(temporaire, chemin)
    return True


def changer_etat(nom, etat):
    """Réécrit la case État de cette routine dans systeme/routines.md."""
    changer_cases(TABLEAU, "Routine", lambda c: c == nom, {"État": etat})


ETATS = ("à construire", "en place", "en pause", "à la demande")
NIVEAUX = ("petit", "moyen", "grand")
MODELES = os.path.join(RACINE, "systeme", "modeles.md")


def regler(args):
    """routines.py regler <routine> [--cron …] [--etat …] [--plafond …] [--niveau …]"""
    options, i, noms = {}, 0, []
    while i < len(args):
        if args[i] in ("--cron", "--etat", "--plafond", "--niveau") and i + 1 < len(args):
            options[args[i][2:]] = args[i + 1].strip()
            i += 2
        else:
            noms.append(args[i])
            i += 1
    if len(noms) != 1 or not options:
        sys.exit("Usage : routines.py regler <routine> [--cron \"<cron>\"] [--etat <état>] [--plafond <texte>] [--niveau petit|moyen|grand]")
    trouvees = [r for r in routines() if noms[0] in (r["nom"], r["id"])]
    if not trouvees:
        sys.exit(f"« {noms[0]} » n'est pas dans systeme/routines.md.")
    r = trouvees[0]
    if "cron" in options and not re.fullmatch(r"([0-9*/,-]+\s+){4}[0-9*/,-]+", options["cron"]):
        sys.exit("Un horaire cron a cinq champs : minute, heure, jour, mois, jour de la semaine.")
    if "etat" in options and options["etat"] not in ETATS:
        sys.exit("État inconnu : " + ", ".join(ETATS) + ".")
    if "plafond" in options and ("|" in options["plafond"] or "\n" in options["plafond"]):
        sys.exit("Pas de « | » dans un plafond : il casserait le tableau.")
    if "niveau" in options and (not r["skill"] or options["niveau"] not in NIVEAUX):
        sys.exit("Le niveau va de petit à grand, et seulement pour une routine qui lance une skill.")
    cases = {}
    if "cron" in options:
        cases["Cron"] = "`" + re.sub(r"\s+", " ", options["cron"]) + "`"
    if "etat" in options:
        cases["État"] = options["etat"]
    if "plafond" in options:
        cases["Plafond par semaine"] = options["plafond"] or "—"
    if cases and not changer_cases(TABLEAU, "Routine", lambda c: c == r["nom"], cases):
        sys.exit(f"La ligne de « {r['nom']} » (ou une de ses colonnes) est introuvable dans systeme/routines.md.")
    if "niveau" in options:
        niveau = options["niveau"]
        ok = changer_cases(MODELES, "Skill", lambda c: c.strip("`") == r["skill"], {"Niveau": niveau},
                           ajout=lambda cols: [r["skill"] if c == "Skill" else niveau if c == "Niveau" else "moyen" for c in cols])
        if not ok:
            sys.exit("Le tableau « Niveau de chaque skill » est introuvable dans systeme/modeles.md.")
    print(f"{r['nom']} : " + ", ".join(f"{k} {v}" for k, v in options.items()) + ".")
    return 0


# ---------------------------- le PATH des routines ----------------------------

# Le planificateur part avec un PATH minimal : la routine garde le tien, pour que lancer.py trouve claude, git et node.
# Sans les dossiers que la session d'un agent y ajoute : ils disparaissent avec elle, et leur nom change à chaque fois.
BASE_PATH = ("/usr/local/bin", "/usr/bin", "/bin", "/usr/local/sbin", "/usr/sbin", "/sbin")
OUTILS = ("claude", "codex", "gemini", "git", "node", "python3", "gh")
LIGNE_CRON_MAX = 900  # cron refuse une commande de plus de 1 000 caractères environ (« command too long »)


def passager(dossier):
    """Vrai pour un dossier qui ne vit que le temps d'une session : le temporaire, ceux des agents, ceux de fnm."""
    d = os.path.join(os.path.normpath(dossier), "")
    maison = os.path.join(os.path.expanduser("~"), "")
    if d.startswith(maison + ".claude" + os.sep):
        return not d.startswith(os.path.join(maison, ".claude", "local", ""))  # une ancienne installation de claude
    debuts = ["/tmp/", "/private/tmp/", "/var/tmp/", "/var/folders/", "/private/var/folders/", "/run/user/",
              os.path.join(maison, ".codex", "tmp", ""), os.path.join(maison, ".gemini", "tmp", ""),
              os.path.join(tempfile.gettempdir(), "")]
    return d.startswith(tuple(debuts)) or os.sep + "fnm_multishells" + os.sep in d


def dossiers_path():
    """Les dossiers de ton PATH qui existent et qui durent, dans leur ordre, puis ceux du système."""
    out = []
    for d in os.environ.get("PATH", "").split(os.pathsep):
        if d and passager(d):
            d = os.path.realpath(d)  # fnm : le dossier de la session est un lien vers la vraie installation
        if os.path.isabs(d) and "%" not in d and os.path.isdir(d) and not passager(d):
            out.append(os.path.normpath(d))
    return list(dict.fromkeys(out + [d for d in BASE_PATH if os.path.isdir(d)]))


def path_routine():
    return os.pathsep.join(dossiers_path())


def path_court():
    """Seulement les dossiers des outils dont une routine se sert, et ceux du système."""
    tous = dossiers_path()
    trouves = {os.path.dirname(t) for t in (shutil.which(o, path=os.pathsep.join(tous)) for o in OUTILS) if t}
    return os.pathsep.join(d for d in tous if d in trouves or d in BASE_PATH)


# ---------------------------- macOS ----------------------------

def plist(prefixe, r):
    return os.path.expanduser(f"~/Library/LaunchAgents/{prefixe}.{r['id']}.plist")


def autre_aios_mac(prefixe, r):
    """Le dossier de l'autre AIOS à qui appartient déjà cette tâche, ou None."""
    try:
        with open(plist(prefixe, r), "rb") as f:
            dossier = plistlib.load(f).get("WorkingDirectory", "")
    except (OSError, plistlib.InvalidFileException):
        return None
    return dossier if dossier and os.path.realpath(dossier) != os.path.realpath(RACINE) else None


def installer_mac(prefixe, r, essai):
    chemin = plist(prefixe, r)
    autre = autre_aios_mac(prefixe, r)
    if autre:
        raise ValueError(f"la tâche {prefixe}.{r['id']} appartient déjà à un autre AIOS ({autre}) : "
                         f"choisis un autre début de nom avec --prefixe")
    journal = os.path.expanduser(f"~/Library/Logs/{'sm4rt-' if prefixe == 'com.sm4rt' else prefixe + '.'}{r['id']}.log")
    contenu = plistlib.dumps({
        "Label": f"{prefixe}.{r['id']}",
        "ProgramArguments": [sys.executable, LANCER, r["id"]],
        "WorkingDirectory": RACINE,
        "StartCalendarInterval": calendrier(r["cron"]),
        "StandardOutPath": journal,
        "StandardErrorPath": journal,
        "EnvironmentVariables": {"PATH": path_routine()},
    })
    if essai:
        print(f"Écrirait {chemin} :\n{contenu.decode()}")
        return
    domaine = f"gui/{os.getuid()}"
    subprocess.run(["launchctl", "bootout", domaine, chemin], capture_output=True)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "wb") as f:
        f.write(contenu)
    subprocess.run(["launchctl", "bootstrap", domaine, chemin], check=True)


def retirer_mac(prefixe, r, essai):
    chemin = plist(prefixe, r)
    autre = autre_aios_mac(prefixe, r)
    if autre:
        raise ValueError(f"la tâche {prefixe}.{r['id']} appartient à un autre AIOS ({autre}) : je n'y touche pas")
    if essai:
        print(f"Retirerait {chemin}")
        return
    subprocess.run(["launchctl", "bootout", f"gui/{os.getuid()}", chemin], capture_output=True)
    if os.path.exists(chemin):
        os.remove(chemin)


def en_place_mac(prefixe, r):
    if not os.path.exists(plist(prefixe, r)):
        return "absente"
    autre = autre_aios_mac(prefixe, r)
    if autre:
        return f"prise par un autre AIOS ({autre})"
    charge = subprocess.run(["launchctl", "print", f"gui/{os.getuid()}/{prefixe}.{r['id']}"], capture_output=True)
    return "en place" if charge.returncode == 0 else "fichier présent, mais pas chargée (relance installer)"


# ---------------------------- Linux ----------------------------

def crontab():
    lu = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    return lu.stdout.splitlines() if lu.returncode == 0 else []


def ecrire_crontab(lignes):
    fait = subprocess.run(["crontab", "-"], input="\n".join(lignes) + "\n", text=True, capture_output=True)
    if fait.returncode:
        raise ValueError(f"cron a refusé : {(fait.stderr or fait.stdout).strip()}")


def ligne_cron(prefixe, r):
    journal = os.path.expanduser(f"~/.local/state/sm4rt/{'' if prefixe == 'com.sm4rt' else prefixe + '.'}{r['id']}.log")

    def ligne(chemins):
        return (f"{r['cron']} cd {shlex.quote(RACINE)} && PATH={shlex.quote(chemins)} "
                f"{shlex.quote(sys.executable)} {shlex.quote(LANCER)} {r['id']} >> {shlex.quote(journal)} 2>&1 # {prefixe}.{r['id']}")
    entiere = ligne(path_routine())
    return entiere if len(entiere.encode()) <= LIGNE_CRON_MAX else ligne(path_court())


def autre_aios_linux(prefixe, r):
    """Le dossier de l'autre AIOS à qui appartient déjà cette ligne de la crontab, ou None."""
    marque = f"# {prefixe}.{r['id']}"
    for l in crontab():
        if l.endswith(marque) and f"cd {shlex.quote(RACINE)} " not in l:
            m = re.search(r"\bcd ('[^']*'|\S+) ", l)
            return (shlex.split(m.group(1))[0] if m else None) or "dossier inconnu"
    return None


def installer_linux(prefixe, r, essai):
    calendrier(r["cron"])  # même contrôle que sur Mac
    marque = f"# {prefixe}.{r['id']}"
    autre = autre_aios_linux(prefixe, r)
    if autre:
        raise ValueError(f"la ligne {marque} de ta crontab appartient à un autre AIOS ({autre}) : choisis un autre début de nom avec --prefixe")
    nouvelle = ligne_cron(prefixe, r)
    if essai:
        print(f"Ajouterait à ta crontab :\n{nouvelle}")
        return
    os.makedirs(os.path.expanduser("~/.local/state/sm4rt"), exist_ok=True)
    ecrire_crontab([l for l in crontab() if not l.endswith(marque)] + [nouvelle])


def retirer_linux(prefixe, r, essai):
    marque = f"# {prefixe}.{r['id']}"
    autre = autre_aios_linux(prefixe, r)
    if autre:
        raise ValueError(f"la ligne {marque} de ta crontab appartient à un autre AIOS ({autre}) : je n'y touche pas")
    if essai:
        print(f"Retirerait de ta crontab la ligne {marque}")
        return
    ecrire_crontab([l for l in crontab() if not l.endswith(marque)])


def en_place_linux(prefixe, r):
    autre = autre_aios_linux(prefixe, r)
    if autre:
        return f"prise par un autre AIOS ({autre})"
    return "en place" if any(l.endswith(f"# {prefixe}.{r['id']}") for l in crontab()) else "absente"


# ---------------------------- Windows ----------------------------

TACHE_NS = "http://schemas.microsoft.com/windows/2004/02/mit/task"
JOURS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MOIS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
        "November", "December"]


def declencheurs(cron):
    """Le cron en déclencheurs du Planificateur de tâches (XML) : un par heure et minute."""
    parts = cron.split()
    if len(parts) != 5:
        raise ValueError(f"cron « {cron} » : il faut cinq champs")
    minutes, heures = champ(parts[0], 0, 59), champ(parts[1], 0, 23)
    jours, mois, semaine = champ(parts[2], 1, 31), champ(parts[3], 1, 12), champ(parts[4], 0, 7)
    if minutes is None or heures is None:
        raise ValueError(f"cron « {cron} » : sous Windows, la minute et l'heure doivent être des nombres")
    if semaine is not None:
        noms = sorted({JOURS[j] for j in semaine}, key=JOURS.index)
        regle = ("<ScheduleByWeek><WeeksInterval>1</WeeksInterval><DaysOfWeek>"
                 + "".join(f"<{n} />" for n in noms) + "</DaysOfWeek></ScheduleByWeek>")
    elif jours is not None or mois is not None:
        regle = ("<ScheduleByMonth><DaysOfMonth>"
                 + "".join(f"<Day>{j}</Day>" for j in (jours or range(1, 32)))
                 + "</DaysOfMonth><Months>"
                 + "".join(f"<{MOIS[m - 1]} />" for m in (mois or range(1, 13)))
                 + "</Months></ScheduleByMonth>")
    else:
        regle = "<ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay>"
    jour = date.today().isoformat()
    return "".join(f"<CalendarTrigger><StartBoundary>{jour}T{h:02d}:{m:02d}:00</StartBoundary>"
                   f"<Enabled>true</Enabled>{regle}</CalendarTrigger>"
                   for h in heures for m in minutes)


def nom_tache(prefixe, r):
    return f"{prefixe}.{r['id']}"


def journal_windows(prefixe, r):
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(base, "sm4rt", f"{'' if prefixe == 'com.sm4rt' else prefixe + '.'}{r['id']}.log")


def xml_tache(prefixe, r):
    """La tâche : cmd lance lancer.py dans le dossier de l'AIOS et garde sa sortie dans le journal."""
    # cmd /c "..." : avec plus de deux guillemets, cmd retire le premier et le dernier, et garde ceux du milieu
    ligne = f'/c ""{sys.executable}" "{LANCER}" {r["id"]} >> "{journal_windows(prefixe, r)}" 2>&1"'
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="{TACHE_NS}">
  <RegistrationInfo><Description>AIOS : routine {escape(r['nom'])} ({escape(RACINE)})</Description></RegistrationInfo>
  <Triggers>{declencheurs(r['cron'])}</Triggers>
  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <ExecutionTimeLimit>PT4H</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author"><Exec>
    <Command>cmd.exe</Command>
    <Arguments>{escape(ligne)}</Arguments>
    <WorkingDirectory>{escape(RACINE)}</WorkingDirectory>
  </Exec></Actions>
</Task>
"""


def schtasks(*args):
    r = subprocess.run(["schtasks", *args], capture_output=True)
    r.stdout, r.stderr = console.texte(r.stdout), console.texte(r.stderr)
    return r


def autre_aios_windows(prefixe, r):
    """Le dossier de l'autre AIOS à qui appartient déjà cette tâche, ou None."""
    lu = schtasks("/Query", "/TN", nom_tache(prefixe, r), "/XML")
    if lu.returncode:
        return None
    try:
        # la déclaration annonce UTF-16, mais le texte est déjà décodé : on l'enlève avant de lire
        racine = ElementTree.fromstring(re.sub(r"^\s*<\?xml[^>]*\?>", "", lu.stdout))
        dossier = racine.findtext(f".//{{{TACHE_NS}}}WorkingDirectory") or ""
    except ElementTree.ParseError:
        return None
    return dossier if dossier and os.path.normcase(os.path.realpath(dossier)) != os.path.normcase(os.path.realpath(RACINE)) else None


def installer_windows(prefixe, r, essai):
    autre = autre_aios_windows(prefixe, r) if not essai else None
    if autre:
        raise ValueError(f"la tâche {nom_tache(prefixe, r)} appartient déjà à un autre AIOS ({autre}) : "
                         f"choisis un autre début de nom avec --prefixe")
    contenu = xml_tache(prefixe, r)
    if essai:
        print(f"Créerait la tâche {nom_tache(prefixe, r)} dans le Planificateur de tâches :\n{contenu}")
        return
    os.makedirs(os.path.dirname(journal_windows(prefixe, r)), exist_ok=True)
    fd, chemin = tempfile.mkstemp(suffix=".xml")
    os.close(fd)
    try:
        with open(chemin, "w", encoding="utf-16") as f:
            f.write(contenu)
        fait = schtasks("/Create", "/TN", nom_tache(prefixe, r), "/XML", chemin, "/F")
    finally:
        os.remove(chemin)
    if fait.returncode:
        raise ValueError(f"le Planificateur de tâches a refusé : {(fait.stderr or fait.stdout).strip()}")


def retirer_windows(prefixe, r, essai):
    autre = autre_aios_windows(prefixe, r)
    if autre:
        raise ValueError(f"la tâche {nom_tache(prefixe, r)} appartient à un autre AIOS ({autre}) : je n'y touche pas")
    if essai:
        print(f"Retirerait la tâche {nom_tache(prefixe, r)}")
        return
    schtasks("/Delete", "/TN", nom_tache(prefixe, r), "/F")


def en_place_windows(prefixe, r):
    if schtasks("/Query", "/TN", nom_tache(prefixe, r)).returncode:
        return "absente"
    autre = autre_aios_windows(prefixe, r)
    return f"prise par un autre AIOS ({autre})" if autre else "en place"


# ---------------------------- commandes ----------------------------

FONCTIONS = {
    "Darwin": (installer_mac, retirer_mac, en_place_mac),
    "Linux": (installer_linux, retirer_linux, en_place_linux),
    "Windows": (installer_windows, retirer_windows, en_place_windows),
}

def systeme():
    nom = platform.system()
    if nom not in FONCTIONS:
        sys.exit(f"{nom} n'est pas pris en charge : macOS, Linux et Windows seulement.")
    return nom


def choisir(noms, toutes):
    tout = routines()
    if toutes:
        return [r for r in tout if r["etat"] not in HORS]
    choix, ids = [], {r["id"]: r for r in tout}
    for nom in noms:
        r = ids.get(nom) or next((x for x in tout if cle_de(x["nom"]) == nom), None)
        if not r:
            sys.exit(f"Routine inconnue : {nom}. Celles du tableau : {', '.join(ids)}")
        choix.append(r)
    if not choix:
        sys.exit("Dis quelle routine (ou --toutes). La liste : python3 systeme/scripts/routines.py etat")
    return choix


def etat(prefixe):
    en_place = FONCTIONS[systeme()][2]
    print("Routines de systeme/routines.md :")
    prise = False
    for r in routines():
        ici = en_place(prefixe, r)
        prise = prise or ici.startswith("prise par")
        print(f"  {r['id']:<22} {r['cron']:<16} tableau : {r['etat']:<13} machine : {ici}")
    if prise:
        print("« prise par un autre AIOS » : un autre AIOS de cette machine (son dossier entre parenthèses) a déjà cette routine "
              "sous ce nom. Pour avoir aussi la tienne, installe-la avec un autre début de nom : --prefixe <nom>.")
    return 0


def main():
    args = sys.argv[1:]
    essai = "--essai" in args
    toutes = "--toutes" in args
    prefixe = "com.sm4rt"
    if "--prefixe" in args:
        i = args.index("--prefixe")
        prefixe = args[i + 1] if i + 1 < len(args) else prefixe
        del args[i:i + 2]
    if not re.fullmatch(r"[A-Za-z0-9.-]+", prefixe):
        sys.exit("--prefixe : lettres, chiffres, points et tirets seulement")
    noms = [a for a in args[1:] if not a.startswith("--")]
    action = args[0] if args else ""
    if action == "etat":
        return etat(prefixe)
    if action == "regler":
        return regler(args[1:])
    if action not in ("installer", "retirer"):
        print(__doc__)
        return 1
    installer, retirer, en_place = FONCTIONS[systeme()]
    code = 0
    for r in choisir(noms, toutes):
        if action == "installer":
            souci = verifier(r)
            if souci:
                print(f"{r['nom']} : pas installée, {souci}.")
                code = 1
                continue
            try:
                installer(prefixe, r, essai)
            except (ValueError, subprocess.CalledProcessError) as e:
                print(f"{r['nom']} : pas installée, {e}.")
                code = 1
                continue
            if not essai:
                # le tableau ne dit « en place » que si le planificateur la montre vraiment
                vu = en_place(prefixe, r)
                if vu != "en place":
                    print(f"{r['nom']} : pas installée, le planificateur ne la montre pas ({vu}).")
                    code = 1
                    continue
                changer_etat(r["nom"], "en place")
                print(f"{r['nom']} : en place ({r['cron']}).")
        else:
            try:
                retirer(prefixe, r, essai)
            except ValueError as e:
                print(f"{r['nom']} : pas retirée, {e}.")
                code = 1
                continue
            if not essai:
                changer_etat(r["nom"], "à construire")
                print(f"{r['nom']} : retirée.")
    return code


if __name__ == "__main__":
    sys.exit(main())
