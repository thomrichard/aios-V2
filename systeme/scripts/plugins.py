#!/usr/bin/env python3
"""Les plugins du socle : chacun vit dans son propre dépôt GitHub, listé par plugins/catalogue.json,
et ne se télécharge que quand on le branche.

Usage : python3 systeme/scripts/plugins.py liste
        python3 systeme/scripts/plugins.py telecharger <nom>
        python3 systeme/scripts/plugins.py maj
        python3 systeme/scripts/plugins.py ranger <nom>

  liste        : les plugins du catalogue, branchés ou non, avec leur version et leur poids.
  telecharger  : pose la version du catalogue dans plugins/<nom>/ (l'archive du tag v<version>, sans
                 dépôt Git imbriqué : des fichiers normaux, que ta sauvegarde prend avec le reste) et
                 l'écrit dans plugins/<nom>/VERSION. Ensuite, l'agent suit plugins/<nom>/PLUGIN.md.
  maj          : à lancer après « git pull socle main ». Retélécharge un plugin branché quand le
                 catalogue annonce une version plus récente que son VERSION, et seulement les branchés.
                 Reprend aussi les plugins qui arrivaient avec le socle avant le 2026-12-17 : branchés,
                 ils sont retéléchargés ; sinon, leur ancien dossier part dans archives/plugins/<nom>/.
  ranger       : le dernier geste de « Débrancher » : plugins/<nom>/ part dans archives/plugins/<nom>/.

Un plugin est branché quand plugins/<nom>/VERSION existe. Une version remplacée reste dans
l'historique Git de ta sauvegarde.
"""
import datetime
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLUGINS = os.path.join(RACINE, "plugins")
CATALOGUE = os.path.join(PLUGINS, "catalogue.json")
ARCHIVES = os.path.join(RACINE, "archives", "plugins")
NOM = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def catalogue():
    with open(CATALOGUE, encoding="utf-8") as f:
        return {p["nom"]: p for p in json.load(f)["plugins"]}


def version_de(texte):
    return tuple(int(x) for x in re.findall(r"\d+", texte or "")) or (0,)


def version_branchee(nom):
    """La version écrite dans plugins/<nom>/VERSION, ou None si le plugin n'est pas branché."""
    try:
        with open(os.path.join(PLUGINS, nom, "VERSION"), encoding="utf-8") as f:
            return f.read().strip() or None
    except OSError:
        return None


def archive_url(p):
    return "https://github.com/%s/archive/refs/tags/v%s.tar.gz" % (p["depot"], p["version"])


def recuperer(url):
    """Les octets de l'archive ; curl si Python n'arrive pas à joindre GitHub (certificats sur macOS)."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "aios-plugins"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except Exception as e:  # noqa: BLE001
        try:
            return subprocess.run(["curl", "-fsSL", url], check=True, capture_output=True, timeout=120).stdout
        except Exception:  # noqa: BLE001
            raise SystemExit("Téléchargement impossible : %s (%s)" % (url, e))


def extraire(octets, dest):
    """Extrait l'archive dans dest, sans son dossier de tête ; refuse tout chemin qui sortirait de dest."""
    with tarfile.open(fileobj=io.BytesIO(octets), mode="r:gz") as tar:
        for m in tar.getmembers():
            parties = m.name.split("/")[1:]
            if not parties or not parties[-1]:
                continue
            rel = os.path.join(*parties)
            if os.path.isabs(rel) or ".." in parties:
                raise SystemExit("Archive refusée : chemin suspect %s" % m.name)
            cible = os.path.join(dest, rel)
            if m.isdir():
                os.makedirs(cible, exist_ok=True)
            elif m.isfile():
                os.makedirs(os.path.dirname(cible), exist_ok=True)
                with tar.extractfile(m) as src, open(cible, "wb") as out:
                    shutil.copyfileobj(src, out)
            # liens et fichiers spéciaux : ignorés


def poser(p):
    """Télécharge la version du catalogue de p dans plugins/<nom>/, en remplaçant ce qui s'y trouve."""
    nom = p["nom"]
    octets = recuperer(archive_url(p))
    tmp = tempfile.mkdtemp(prefix="plugin-" + nom + "-", dir=PLUGINS)
    try:
        extraire(octets, tmp)
        if not os.path.isfile(os.path.join(tmp, "PLUGIN.md")):
            raise SystemExit("L'archive de %s n'a pas de PLUGIN.md : rien n'a changé." % nom)
        with open(os.path.join(tmp, "VERSION"), "w", encoding="utf-8") as f:
            f.write(p["version"] + "\n")
        dossier = os.path.join(PLUGINS, nom)
        if os.path.isdir(dossier):
            shutil.rmtree(dossier)
        os.rename(tmp, dossier)
    finally:
        if os.path.isdir(tmp):
            shutil.rmtree(tmp)


def place_archive(nom):
    cible = os.path.join(ARCHIVES, nom)
    if os.path.exists(cible):
        cible = os.path.join(ARCHIVES, "%s-%s" % (nom, datetime.date.today().isoformat()))
    return cible


def git(*args):
    try:
        r = subprocess.run(["git", "-C", RACINE] + list(args), capture_output=True, timeout=60)
        return r.returncode, r.stdout
    except Exception:  # noqa: BLE001
        return 1, b""


def etait_branche(p):
    """Un plugin qui arrivait avec le socle était-il branché ? Le journal d'abord (sa dernière ligne
    « plugin <nom> branché / débranché »), puis un lien de skill vers lui, le réglage "accueil" de
    l'interface, ou un fichier que son branchement crée (signes du catalogue)."""
    nom = p["nom"]
    try:
        with open(os.path.join(RACINE, "journal", "log.md"), encoding="utf-8") as f:
            lignes = re.findall(r"plugin %s (débranché|branché)" % re.escape(nom), f.read())
        if lignes:
            return lignes[-1] == "branché"
    except OSError:
        pass
    skills = os.path.join(RACINE, "skills")
    if os.path.isdir(skills):
        for s in os.listdir(skills):
            lien = os.path.join(skills, s)
            if os.path.islink(lien) and ("plugins/%s/" % nom) in os.readlink(lien).replace("\\", "/"):
                return True
    try:
        with open(os.path.join(RACINE, "interface", "os-config.json"), encoding="utf-8") as f:
            accueil = str(json.load(f).get("accueil", ""))
        if accueil.split("#")[0] == nom:
            return True
    except (OSError, ValueError):
        pass
    return any(os.path.exists(os.path.join(RACINE, s)) for s in p.get("signes", []))


def archiver_depuis_git(nom):
    """Le dossier que la dernière mise à jour vient de retirer (ORIG_HEAD l'avait), remis dans les archives."""
    code, sortie = git("ls-tree", "-r", "--name-only", "ORIG_HEAD", "plugins/%s/" % nom)
    fichiers = [l for l in sortie.decode("utf-8", "replace").splitlines() if l]
    if code or not fichiers:
        return None
    cible = place_archive(nom)
    for chemin in fichiers:
        code, octets = git("show", "ORIG_HEAD:" + chemin)
        if code:
            continue
        rel = chemin[len("plugins/%s/" % nom):]
        dest = os.path.join(cible, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(octets)
    return cible


def rel(chemin):
    return os.path.relpath(chemin, RACINE)


def cmd_liste():
    for nom, p in catalogue().items():
        v = version_branchee(nom)
        if v:
            etat = "branché, version %s" % v + (" (la %s attend : plugins.py maj)" % p["version"]
                                                 if version_de(p["version"]) > version_de(v) else "")
        elif os.path.isdir(os.path.join(PLUGINS, nom)):
            etat = "ancien dossier du socle, sans VERSION (plugins.py maj le reprend)"
        else:
            etat = "pas branché"
        print("- %s · %s · %s · %s, version %s\n  %s" % (nom, p.get("titre", nom), etat, p.get("poids", "?"),
                                                    p["version"], p.get("description", "")))


def cmd_telecharger(nom):
    cat = catalogue()
    if nom not in cat:
        raise SystemExit("« %s » n'est pas dans plugins/catalogue.json. Plugins : %s" % (nom, ", ".join(cat)))
    p = cat[nom]
    v = version_branchee(nom)
    if v and version_de(v) >= version_de(p["version"]):
        print("%s est déjà là, version %s : rien à télécharger. Suis plugins/%s/PLUGIN.md." % (nom, v, nom))
        return
    poser(p)
    print("%s posé dans plugins/%s/, version %s (%s). Suis maintenant plugins/%s/PLUGIN.md, partie « Brancher »."
          % (nom, nom, p["version"], p.get("poids", "?"), nom))


def cmd_maj():
    faits = []
    for nom, p in catalogue().items():
        dossier = os.path.join(PLUGINS, nom)
        v = version_branchee(nom)
        if v:
            if not os.path.isfile(os.path.join(dossier, "PLUGIN.md")):
                poser(p)
                faits.append("%s : des fichiers manquaient, retéléchargé en version %s" % (nom, p["version"]))
            elif version_de(p["version"]) > version_de(v):
                poser(p)
                faits.append("%s : %s → %s, retéléchargé" % (nom, v, p["version"]))
            continue
        if os.path.isdir(dossier):
            # un ancien dossier du socle, encore là (la mise à jour ne l'a pas retiré)
            if etait_branche(p):
                poser(p)
                faits.append("%s : était branché, devient un plugin téléchargé, version %s" % (nom, p["version"]))
            else:
                cible = place_archive(nom)
                os.makedirs(ARCHIVES, exist_ok=True)
                shutil.move(dossier, cible)
                faits.append("%s : pas branché, l'ancien dossier part dans %s" % (nom, rel(cible)))
            continue
        code, _ = git("cat-file", "-e", "ORIG_HEAD:plugins/%s/PLUGIN.md" % nom)
        if code:
            continue  # jamais eu chez toi, ou déjà repris : rien à faire
        if etait_branche(p):
            poser(p)
            faits.append("%s : était branché, retéléchargé en version %s" % (nom, p["version"]))
        elif not os.path.exists(os.path.join(ARCHIVES, nom)):
            cible = archiver_depuis_git(nom)
            if cible:
                faits.append("%s : pas branché, l'ancien dossier part dans %s" % (nom, rel(cible)))
    print("\n".join("- " + f for f in faits) if faits else "Plugins : rien à mettre à jour.")


def cmd_ranger(nom):
    if not NOM.match(nom or ""):
        raise SystemExit("Nom de plugin invalide : %s" % nom)
    dossier = os.path.join(PLUGINS, nom)
    if not os.path.isdir(dossier):
        raise SystemExit("plugins/%s/ n'existe pas : rien à ranger." % nom)
    cible = place_archive(nom)
    os.makedirs(ARCHIVES, exist_ok=True)
    shutil.move(dossier, cible)
    print("plugins/%s/ rangé dans %s." % (nom, rel(cible)))


def main():
    a = sys.argv[1:]
    if a[:1] == ["liste"]:
        cmd_liste()
    elif a[:1] == ["telecharger"] and len(a) == 2:
        cmd_telecharger(a[1])
    elif a[:1] == ["maj"]:
        cmd_maj()
    elif a[:1] == ["ranger"] and len(a) == 2:
        cmd_ranger(a[1])
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
