#!/usr/bin/env python3
"""Garde l'interface (interface/server.js) allumée en permanence : elle démarre avec ta session
et redémarre seule si elle s'arrête. Sur macOS, elle garde aussi le Mac éveillé tant qu'il est sur secteur
(caffeinate -s), pour que les routines de nuit partent à l'heure ; sur batterie, il peut dormir.

Usage : python3 systeme/scripts/interface.py installer | retirer | etat [--essai]
  (sous Windows : python ou py à la place de python3)
  installer : démarrage automatique (macOS : launchd ; Linux : systemd --user ;
              Windows : une garde lancée à l'ouverture de session, sans droits d'administrateur)
  retirer   : enlève le démarrage automatique et arrête l'interface
  etat      : dit si l'interface répond, et si le démarrage automatique est en place
  --essai   : affiche ce qui serait écrit, sans rien faire
"""
import errno
import json
import os
import platform
import plistlib
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INTERFACE = os.path.join(RACINE, "interface")
SERVEUR = os.path.join(INTERFACE, "server.js")
JOURNAL = os.path.join(INTERFACE, "os-runs", "serveur.log")
NOM = "com.sm4rt.interface"
PLIST = os.path.expanduser(f"~/Library/LaunchAgents/{NOM}.plist")
UNITE = os.path.expanduser("~/.config/systemd/user/sm4rt-interface.service")
CAFE = "/usr/bin/caffeinate"
# Windows : la clé « Run » de l'utilisateur lance la garde à chaque ouverture de session.
CLE_RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"
VALEUR_RUN = "SM4RT interface"
PID_GARDE = os.path.join(INTERFACE, "os-runs", "garde.pid")
SANS_FENETRE = 0x08000000  # CREATE_NO_WINDOW


def port():
    try:
        with open(os.path.join(INTERFACE, "os-config.json"), encoding="utf-8") as f:
            return int(json.load(f).get("port", 50000))
    except (OSError, ValueError):
        return 50000


def etat_port(p):
    """libre, occupe (l'interface tourne peut-être déjà) ou bloque (réservé par le système)."""
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", p))
        return "libre"
    except OSError as e:
        return "bloque" if e.errno == errno.EACCES or getattr(e, "winerror", None) == 10013 else "occupe"
    finally:
        s.close()


def verifier_ports(essai):
    """Windows réserve parfois des plages de ports (Hyper-V, WSL, Docker), et 50000 peut y tomber :
    l'interface ne démarrerait jamais. On passe alors sur une paire de ports libres."""
    chemin = os.path.join(INTERFACE, "os-config.json")
    try:
        with open(chemin, encoding="utf-8") as f:
            texte = f.read()
        cfg = json.loads(texte)
    except (OSError, ValueError):
        return
    p, b = int(cfg.get("port", 50000)), int(cfg.get("brainPort", 50201))
    if etat_port(p) != "bloque" and etat_port(b) != "bloque":
        return
    for q in (8650, 8750, 8850, 18650, 28650):
        if etat_port(q) == "libre" and etat_port(q + 1) == "libre":
            break
    else:
        sys.exit(f"Le système réserve le port {p}, et aucun port de secours n'est libre : "
                 "choisis-en un dans interface/os-config.json (champs port et brainPort).")
    print(f"Le système réserve le port {p} (Hyper-V, WSL ou Docker, souvent) : l'interface passe sur le port {q}.")
    if essai:
        return
    texte = re.sub(r'("port"\s*:\s*)\d+', rf"\g<1>{q}", texte, count=1)
    texte = re.sub(r'("brainPort"\s*:\s*)\d+', rf"\g<1>{q + 1}", texte, count=1)
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        f.write(texte)


def repond():
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port()}/api/health", timeout=2) as r:
            return r.status == 200
    except OSError:
        return False


def node():
    chemin = shutil.which("node")
    if not chemin:
        sys.exit("Node.js est introuvable : installe Node 18 ou plus (https://nodejs.org), puis relance.")
    return chemin


def installer_mac(essai):
    contenu = plistlib.dumps({
        "Label": NOM,
        # caffeinate -s garde le Mac éveillé sur secteur, sinon les routines de nuit partent au réveil.
        "ProgramArguments": ([CAFE, "-s"] if os.path.exists(CAFE) else []) + [node(), SERVEUR],
        "WorkingDirectory": INTERFACE,
        "RunAtLoad": True,
        "KeepAlive": True,
        "ThrottleInterval": 30,
        # Sans ça, macOS bride le service et ce qu'il lance : claude -p met plus d'une minute au lieu de quelques secondes.
        "ProcessType": "Interactive",
        "StandardOutPath": JOURNAL,
        "StandardErrorPath": JOURNAL,
        # launchd part avec un PATH minimal : on garde le tien, pour que le lanceur trouve claude.
        "EnvironmentVariables": {"PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin")},
    })
    if essai:
        print(f"Écrirait {PLIST} :\n{contenu.decode()}")
        return
    domaine = f"gui/{os.getuid()}"
    subprocess.run(["launchctl", "bootout", domaine, PLIST], capture_output=True)
    os.makedirs(os.path.dirname(PLIST), exist_ok=True)
    with open(PLIST, "wb") as f:
        f.write(contenu)
    subprocess.run(["launchctl", "bootstrap", domaine, PLIST], check=True)


def installer_linux(essai):
    contenu = "\n".join([
        "[Unit]", "Description=SM4RT, l'interface de l'AIOS", "",
        "[Service]", f'WorkingDirectory={INTERFACE}', f'ExecStart="{node()}" "{SERVEUR}"',
        "Restart=always", "RestartSec=30", f'Environment="PATH={os.environ.get("PATH", "/usr/bin:/bin")}"',
        f"StandardOutput=append:{JOURNAL}", f"StandardError=append:{JOURNAL}", "",
        "[Install]", "WantedBy=default.target", "",
    ])
    if essai:
        print(f"Écrirait {UNITE} :\n{contenu}")
        return
    os.makedirs(os.path.dirname(UNITE), exist_ok=True)
    with open(UNITE, "w", encoding="utf-8") as f:
        f.write(contenu)
    subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
    subprocess.run(["systemctl", "--user", "enable", "--now", "sm4rt-interface.service"], check=True)


def pythonw():
    """Le Python sans fenêtre de console (pythonw.exe), à côté de celui qui tourne."""
    w = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    return w if os.path.exists(w) else sys.executable


def garde_vivante():
    """Le numéro de la garde qui tourne déjà, ou None."""
    try:
        with open(PID_GARDE, encoding="utf-8") as f:
            pid = int(f.read().strip())
    except (OSError, ValueError):
        return None
    r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH", "/FO", "CSV"],
                       capture_output=True, text=True, creationflags=SANS_FENETRE)
    return pid if f'"{pid}"' in r.stdout and "python" in r.stdout.lower() else None


def arreter_garde():
    pid = garde_vivante()
    if pid:
        # /T arrête aussi l'interface qu'elle a lancée.
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, creationflags=SANS_FENETRE)
    if os.path.exists(PID_GARDE):
        os.remove(PID_GARDE)


def garder():
    """Windows : lance l'interface et la relance 30 s après un arrêt. Une seule garde à la fois."""
    if garde_vivante():
        return 0
    os.makedirs(os.path.dirname(PID_GARDE), exist_ok=True)
    with open(PID_GARDE, "w", encoding="utf-8") as f:
        f.write(str(os.getpid()))
    while True:
        if not repond():
            chemin = shutil.which("node")
            with open(JOURNAL, "a", encoding="utf-8") as log:
                if chemin:
                    subprocess.run([chemin, SERVEUR], cwd=INTERFACE, stdout=log, stderr=log,
                                   stdin=subprocess.DEVNULL, creationflags=SANS_FENETRE)
                else:
                    log.write("Node.js est introuvable : installe Node 18 ou plus (https://nodejs.org).\n")
        time.sleep(30)


def lancer_garde():
    """Lance la garde détachée, pour qu'elle survive à la fenêtre ou à l'agent qui l'a lancée."""
    base = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    for flags in (base | 0x01000000, base):  # 0x01000000 : sortir du job de l'agent, quand il le permet
        try:
            subprocess.Popen([pythonw(), os.path.abspath(__file__), "garder"], cwd=INTERFACE, creationflags=flags,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             close_fds=True)
            return
        except OSError:
            continue
    sys.exit("Impossible de lancer la garde de l'interface.")


def cle_run(valeur=None, effacer=False):
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, CLE_RUN) as k:
        if effacer:
            try:
                winreg.DeleteValue(k, VALEUR_RUN)
            except FileNotFoundError:
                pass
        elif valeur is not None:
            winreg.SetValueEx(k, VALEUR_RUN, 0, winreg.REG_SZ, valeur)
        else:
            try:
                return winreg.QueryValueEx(k, VALEUR_RUN)[0]
            except FileNotFoundError:
                return None


def installer_windows(essai):
    node()
    commande = f'"{pythonw()}" "{os.path.abspath(__file__)}" garder'
    if essai:
        print(f"Écrirait dans HKCU\\{CLE_RUN}, valeur « {VALEUR_RUN} » :\n{commande}")
        return
    cle_run(commande)
    arreter_garde()  # une garde d'avant tourne peut-être avec un ancien code
    lancer_garde()


def retirer():
    if systeme() == "Windows":
        cle_run(effacer=True)
        arreter_garde()
    elif systeme() == "Darwin":
        subprocess.run(["launchctl", "bootout", f"gui/{os.getuid()}", PLIST], capture_output=True)
        if os.path.exists(PLIST):
            os.remove(PLIST)
    else:
        subprocess.run(["systemctl", "--user", "disable", "--now", "sm4rt-interface.service"], capture_output=True)
        if os.path.exists(UNITE):
            os.remove(UNITE)
            subprocess.run(["systemctl", "--user", "daemon-reload"], capture_output=True)
    print("Démarrage automatique retiré, interface arrêtée.")


def systeme():
    nom = platform.system()
    if nom not in ("Darwin", "Linux", "Windows"):
        sys.exit(f"{nom} n'est pas pris en charge : lance l'interface à la main avec node \"{SERVEUR}\"")
    return nom


def etat():
    if systeme() == "Windows":
        installe = bool(cle_run())
        print(f"Démarrage automatique : {'en place' if installe else 'absent'}")
        print(f"Garde de l'interface : {'en marche' if garde_vivante() else 'arrêtée'}")
    else:
        installe = os.path.exists(PLIST) or os.path.exists(UNITE)
        print(f"Démarrage automatique : {'en place' if installe else 'absent'}")
    if os.path.exists(PLIST):
        with open(PLIST, "rb") as f:
            eveille = plistlib.load(f).get("ProgramArguments", [""])[0] == CAFE
        print(f"Mac gardé éveillé sur secteur : {'oui' if eveille else 'non (relance installer)'}")
    if repond():
        print(f"L'interface répond : http://localhost:{port()}")
    else:
        print(f"L'interface ne répond pas sur le port {port()}. Journal : {os.path.relpath(JOURNAL, RACINE)}")
    return 0


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    essai = "--essai" in sys.argv
    if action == "garder":
        return garder()
    if action == "etat":
        return etat()
    if action == "retirer":
        retirer()
        return 0
    if action != "installer":
        print(__doc__)
        return 1
    if not essai:
        os.makedirs(os.path.dirname(JOURNAL), exist_ok=True)
    verifier_ports(essai)
    {"Darwin": installer_mac, "Linux": installer_linux, "Windows": installer_windows}[systeme()](essai)
    if essai:
        return 0
    for _ in range(20):
        if repond():
            print(f"C'est en place : l'interface répond sur http://localhost:{port()} et redémarrera avec ta session.")
            return 0
        time.sleep(1)
    print(f"Le démarrage automatique est installé, mais l'interface ne répond pas encore. "
          f"Regarde le journal : {os.path.relpath(JOURNAL, RACINE)}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
