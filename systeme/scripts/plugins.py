#!/usr/bin/env python3
"""Les plugins du socle : chacun vit dans son propre dépôt GitHub, listé par plugins/catalogue.json,
et ne se télécharge que quand on le branche.

Usage : python3 systeme/scripts/plugins.py liste
        python3 systeme/scripts/plugins.py telecharger <nom>
        python3 systeme/scripts/plugins.py maj [<nom>]
        python3 systeme/scripts/plugins.py ranger <nom>

  liste        : les plugins du catalogue, branchés ou non, avec leur version et leur poids.
  telecharger  : pose dans plugins/<nom>/ la dernière version du plugin qui comprend ton AIOS (l'archive
                 du tag v<version>, sans dépôt Git imbriqué : des fichiers normaux, que ta sauvegarde prend
                 avec le reste) et l'écrit dans plugins/<nom>/VERSION. Ensuite, l'agent suit
                 plugins/<nom>/PLUGIN.md.
  maj          : retélécharge un plugin branché quand une version plus récente qui comprend ton AIOS
                 existe, et seulement les branchés ; avec un nom, ce plugin seul. Pas besoin de mettre le
                 socle à jour d'abord. Reprend aussi les plugins qui arrivaient avec le socle : branchés,
                 ils sont retéléchargés ; sinon, leur ancien dossier part dans archives/plugins/<nom>/.
                 L'interface (interface/ jusqu'au 2026-12-18) : voir reprendre_interface.

La version : le plugin la demande à GitHub (ses tags v<x.y.z>), et prend la plus récente dont le
PLUGIN.md comprend le contrat de ton AIOS (systeme/contrat.json ; un plugin sans « contrat » les
comprend tous). Sans réseau vers l'API de GitHub, celle du catalogue. Ce que le plugin écrit en marchant
(la liste « garder » de l'en-tête de son PLUGIN.md) passe d'une version à l'autre.
  ranger       : le dernier geste de « Débrancher » : plugins/<nom>/ part dans archives/plugins/<nom>/.

Tes plugins à toi : plugins/catalogue-perso.json, même forme que le catalogue du socle, que le socle ne livre
pas et n'écrase jamais. Avec "prive": true, le dépôt est privé : tout passe par la CLI de GitHub (gh),
connectée à un compte qui y a accès ; aucun jeton n'est lu ni écrit ici.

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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import console  # noqa: E402,F401

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLUGINS = os.path.join(RACINE, "plugins")
CATALOGUE = os.path.join(PLUGINS, "catalogue.json")
CATALOGUE_PERSO = os.path.join(PLUGINS, "catalogue-perso.json")
ARCHIVES = os.path.join(RACINE, "archives", "plugins")
NOM = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DEPOT = re.compile(r"^[A-Za-z0-9][\w.-]*/[A-Za-z0-9][\w.-]*$")


def catalogue():
    """Les plugins du socle, puis les tiens (plugins/catalogue-perso.json, s'il existe). À nom égal, le socle gagne."""
    with open(CATALOGUE, encoding="utf-8") as f:
        cat = {p["nom"]: p for p in json.load(f)["plugins"]}
    if os.path.isfile(CATALOGUE_PERSO):
        try:
            with open(CATALOGUE_PERSO, encoding="utf-8") as f:
                for p in json.load(f)["plugins"]:
                    if not NOM.match(p["nom"]) or not DEPOT.match(p["depot"]) or not p["version"]:
                        raise ValueError("nom, depot ou version invalide")
                    cat.setdefault(p["nom"], p)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
            print("plugins/catalogue-perso.json est illisible (%s) : tes plugins à toi sont ignorés." % e, file=sys.stderr)
    return cat


def contrat_aios():
    """Le contrat que ton AIOS annonce (systeme/contrat.json), ou None s'il date d'avant les contrats."""
    try:
        with open(os.path.join(RACINE, "systeme", "contrat.json"), encoding="utf-8") as f:
            n = json.load(f).get("contrat")
        return n if isinstance(n, int) else None
    except (OSError, ValueError):
        return None


def entete_plugin(texte):
    """Les champs simples de l'en-tête d'un PLUGIN.md ; une liste [a, b] devient une liste Python."""
    champs, lignes = {}, (texte or "").splitlines()
    if not lignes or lignes[0].strip() != "---":
        return champs
    for ligne in lignes[1:]:
        if ligne.strip() == "---":
            break
        if ":" not in ligne or ligne.startswith((" ", "\t", "-")):
            continue
        cle, valeur = ligne.split(":", 1)
        valeur = valeur.strip()
        if valeur.startswith("[") and valeur.endswith("]"):
            valeur = [v.strip().strip("\"'") for v in valeur[1:-1].split(",") if v.strip()]
        champs[cle.strip()] = valeur
    return champs


def comprend(entete, contrat):
    """Ce PLUGIN.md comprend-il ce contrat ? « contrat: 1 » ou « contrat: 1-2 » ; sans le champ, oui."""
    m = re.fullmatch(r"\s*(\d+)\s*(?:-\s*(\d+))?\s*", str(entete.get("contrat", "")))
    if not m:
        return True
    if contrat is None:
        return False
    return int(m.group(1)) <= contrat <= int(m.group(2) or m.group(1))


def version_compatible(p):
    """(version, None) : la plus récente version du plugin qui comprend ton AIOS, d'après ses tags sur GitHub ;
    la version du catalogue si GitHub ne répond pas ; (None, raison) si aucune ne le comprend."""
    contrat = contrat_aios()
    try:
        tags = json.loads(lire_depot(p, "tags"))
        versions = sorted({t["name"][1:] for t in tags if re.fullmatch(r"v\d+(\.\d+)*", t.get("name", ""))},
                          key=version_de, reverse=True)
    except Exception:  # noqa: BLE001
        versions = []
    if not versions:
        return p["version"], None
    for v in versions:
        try:
            texte = lire_depot(p, "PLUGIN.md", v)
        except Exception:  # noqa: BLE001
            continue
        if comprend(entete_plugin(texte.decode("utf-8", "replace")), contrat):
            return v, None
    return None, ("aucune version de %s ne comprend ton AIOS (contrat %s) : mets d'abord ton AIOS à jour avec le socle"
                  % (p["nom"], contrat if contrat is not None else "absent, systeme/contrat.json manque"))


def version_de(texte):
    return tuple(int(x) for x in re.findall(r"\d+", texte or "")) or (0,)


def version_branchee(nom):
    """La version écrite dans plugins/<nom>/VERSION, ou None si le plugin n'est pas branché."""
    try:
        with open(os.path.join(PLUGINS, nom, "VERSION"), encoding="utf-8") as f:
            return f.read().strip() or None
    except OSError:
        return None


def archive_url(p, version):
    return "https://github.com/%s/archive/refs/tags/v%s.tar.gz" % (p["depot"], version)


def recuperer(url, silencieux=False):
    """Les octets de l'adresse ; curl si Python n'arrive pas à joindre GitHub (certificats sur macOS)."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "aios-plugins"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except Exception as e:  # noqa: BLE001
        try:
            return subprocess.run(["curl", "-fsSL", url], check=True, capture_output=True, timeout=120).stdout
        except Exception:  # noqa: BLE001
            if silencieux:
                raise
            raise SystemExit("Téléchargement impossible : %s (%s)" % (url, e))


def par_gh(chemin, *options):
    """Une lecture de l'API de GitHub par la CLI gh, avec le compte qui y est connecté."""
    return subprocess.run(["gh", "api", *options, chemin], check=True, capture_output=True, timeout=120).stdout


def lire_depot(p, quoi, version=None):
    """Les octets de quoi (« tags » ou « PLUGIN.md ») dans le dépôt de p ; par gh si le dépôt est privé."""
    if p.get("prive"):
        if quoi == "tags":
            return par_gh("repos/%s/tags?per_page=100" % p["depot"])
        return par_gh("repos/%s/contents/%s?ref=v%s" % (p["depot"], quoi, version), "-H", "Accept: application/vnd.github.raw")
    if quoi == "tags":
        return recuperer("https://api.github.com/repos/%s/tags?per_page=100" % p["depot"], silencieux=True)
    return recuperer("https://raw.githubusercontent.com/%s/v%s/%s" % (p["depot"], version, quoi), silencieux=True)


def lire_archive(p, version):
    """L'archive de cette version ; par gh si le dépôt est privé."""
    if not p.get("prive"):
        return recuperer(archive_url(p, version))
    try:
        return par_gh("repos/%s/tarball/refs/tags/v%s" % (p["depot"], version))
    except FileNotFoundError:
        raise SystemExit("%s est dans un dépôt privé : il faut la CLI de GitHub (gh), installée et connectée (gh auth login)." % p["nom"])
    except Exception:  # noqa: BLE001
        raise SystemExit("%s est dans un dépôt privé (%s), et GitHub ne l'ouvre pas : vérifie ton compte avec « gh auth status »."
                         % (p["nom"], p["depot"]))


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


def poser(p, version=None, depuis=None):
    """Télécharge cette version de p (celle du catalogue par défaut) dans plugins/<nom>/, en remplaçant ce qui s'y
    trouve. Ce que la nouvelle version dit de garder (« garder » dans l'en-tête de son PLUGIN.md : ce que le plugin
    écrit en marchant) passe de l'ancien dossier (ou de depuis) au nouveau."""
    nom, version = p["nom"], version or p["version"]
    octets = lire_archive(p, version)
    os.makedirs(PLUGINS, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="plugin-" + nom + "-", dir=PLUGINS)
    try:
        extraire(octets, tmp)
        if not os.path.isfile(os.path.join(tmp, "PLUGIN.md")):
            raise SystemExit("L'archive de %s n'a pas de PLUGIN.md : rien n'a changé." % nom)
        with open(os.path.join(tmp, "VERSION"), "w", encoding="utf-8") as f:
            f.write(version + "\n")
        dossier = os.path.join(PLUGINS, nom)
        ancien = depuis or dossier
        with open(os.path.join(tmp, "PLUGIN.md"), encoding="utf-8") as f:
            garder = entete_plugin(f.read()).get("garder", [])
        for rel_g in garder if isinstance(garder, list) else []:
            parties = rel_g.replace("\\", "/").strip("/").split("/")
            if not parties or ".." in parties or os.path.isabs(rel_g):
                continue
            src, dst = os.path.join(ancien, *parties), os.path.join(tmp, *parties)
            if not os.path.lexists(src):
                continue
            if os.path.isdir(dst) and not os.path.islink(dst):
                shutil.rmtree(dst)
            elif os.path.lexists(dst):
                os.remove(dst)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.move(src, dst)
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
    for reglages in (("systeme", "interface", "os-config.json"), ("interface", "os-config.json")):
        try:
            with open(os.path.join(RACINE, *reglages), encoding="utf-8") as f:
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
        print("- %s · %s%s · %s · %s, version %s\n  %s" % (nom, p.get("titre", nom), " (privé)" if p.get("prive") else "", etat, p.get("poids", "?"),
                                                    p["version"], p.get("description", "")))


def manque(p):
    """Les plugins dont p a besoin (« requiert » du catalogue) et qui ne sont pas branchés."""
    return [r for r in p.get("requiert", []) if not version_branchee(r)]


def cmd_telecharger(nom):
    cat = catalogue()
    if nom not in cat:
        raise SystemExit("« %s » n'est ni dans plugins/catalogue.json, ni dans plugins/catalogue-perso.json. Plugins : %s" % (nom, ", ".join(cat)))
    p = cat[nom]
    besoin = manque(p)
    if besoin:
        raise SystemExit("%s a besoin du plugin %s : branche-le d'abord (« branche le plugin %s »)."
                         % (nom, ", ".join(besoin), besoin[0]))
    version, souci = version_compatible(p)
    if souci:
        raise SystemExit(souci + ".")
    v = version_branchee(nom)
    if v and version_de(v) >= version_de(version):
        print("%s est déjà là, version %s : rien à télécharger. Suis plugins/%s/PLUGIN.md." % (nom, v, nom))
        return
    poser(p, version)
    print("%s posé dans plugins/%s/, version %s (%s). Suis maintenant plugins/%s/PLUGIN.md, partie « Brancher »."
          % (nom, nom, version, p.get("poids", "?"), nom))


# ---------------------------- l'interface, qui arrivait avec le socle (interface/) ----------------------------
ANCIENNE = os.path.join(RACINE, "interface")
REGLAGES = os.path.join(RACINE, "systeme", "interface", "os-config.json")


def reglages_changes():
    """systeme/interface/os-config.json a-t-il déjà autre chose que les valeurs de base que pose le socle ?"""
    try:
        with open(REGLAGES, encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        return False
    return any(not k.startswith("_") and k not in ("port", "accueil") for k in cfg) \
        or cfg.get("port", 50000) != 50000 or cfg.get("accueil", "bureau") != "bureau"


def alleger_reglages():
    """Ne garde dans systeme/interface/os-config.json que ce qui diffère des valeurs par défaut du plugin (plus le port
    et l'accueil) : une valeur par défaut qui change dans une nouvelle version arrive alors chez toi."""
    try:
        with open(REGLAGES, encoding="utf-8") as f:
            cfg = json.load(f)
        with open(os.path.join(PLUGINS, "interface", "os-config.json"), encoding="utf-8") as f:
            base = json.load(f)
    except (OSError, ValueError):
        return
    garde = {k: v for k, v in cfg.items() if k in ("port", "accueil") or k.startswith("_") or base.get(k) != v}
    garde.setdefault("_lire", "Tes réglages de l'interface : ils passent par-dessus ses valeurs par défaut "
                     "(plugins/interface/os-config.json) et restent quand l'interface se met à jour.")
    if garde != cfg:
        with open(REGLAGES, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(garde.items(), key=lambda kv: not kv[0].startswith("_"))), f, indent=2, ensure_ascii=False)
            f.write("\n")


def en_conflit():
    """Les chemins encore en conflit d'une fusion en cours."""
    code, sortie = git("diff", "--name-only", "--diff-filter=U")
    return [l for l in sortie.decode("utf-8", "replace").splitlines() if l] if not code else []


def reprendre_interface(cat, faits):
    """Jusqu'au 2026-12-18, l'interface arrivait avec le socle, dans interface/. La mise à jour qui la retire peut
    laisser trois choses : des conflits (des fichiers que ton AIOS avait changés, comme ses réglages générés), ce
    que l'interface écrivait en marchant (ses données, ses journaux, tes jetons Google : Git ne les suit pas), et
    tes réglages (interface/os-config.json). Rien ne se perd : tes réglages vont dans systeme/interface/os-config.json,
    ce que l'interface écrivait passe dans le plugin, et ce que tu avais changé d'autre part dans archives/interface/."""
    conflits = [c for c in en_conflit() if c.startswith("interface/")]
    if not conflits and not os.path.isdir(ANCIENNE):
        return False
    # seulement après la mise à jour du socle qui retire interface/ : avant, ses fichiers sont encore suivis
    code, suivi = git("ls-files", "--", "interface/server.js")
    if not conflits and (code or suivi.strip()):
        return False
    archives = os.path.join(RACINE, "archives", "interface")
    gardes = []
    for chemin in conflits:
        code, notre = git("show", ":2:" + chemin)
        if not code and chemin == "interface/os-config.json":
            # tes réglages remplacent ceux que le socle pose (les valeurs de base) ; déjà changés à la main : archivés
            os.makedirs(os.path.dirname(REGLAGES), exist_ok=True)
            if reglages_changes():
                os.makedirs(archives, exist_ok=True)
                with open(os.path.join(archives, "os-config.json"), "wb") as f:
                    f.write(notre)
                gardes.append(chemin)
            else:
                with open(REGLAGES, "wb") as f:
                    f.write(notre)
        elif not code:
            code_base, base = git("show", ":1:" + chemin)
            genere = chemin in ("interface/config/departments.json", "interface/config/apps.json",
                                "interface/config/workspace.json", "interface/snapshots/routines.json")
            if not genere and (code_base or base != notre):
                dest = os.path.join(archives, *chemin.split("/")[1:])
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "wb") as f:
                    f.write(notre)
                gardes.append(chemin)
        git("rm", "-q", "-f", "--", chemin)
    # tes réglages, s'ils sont encore sur le disque (pas de conflit, ou un fichier que Git ne suivait plus)
    reste = os.path.join(ANCIENNE, "os-config.json")
    if os.path.isfile(reste):
        if not reglages_changes():
            os.makedirs(os.path.dirname(REGLAGES), exist_ok=True)
            shutil.move(reste, REGLAGES)
        else:
            os.makedirs(archives, exist_ok=True)
            shutil.move(reste, os.path.join(archives, "os-config.json"))
    # le plugin, avec ce que l'interface écrivait en marchant (sa liste « garder »)
    p = cat.get("interface")
    if p and not version_branchee("interface"):
        version, souci = version_compatible(p)
        if souci:
            faits.append("interface : " + souci)
            return True
        poser(p, version, depuis=ANCIENNE if os.path.isdir(ANCIENNE) else None)
        alleger_reglages()
        faits.append("interface : sortie du socle, devient le plugin plugins/interface/, version %s ; "
                     "tes réglages sont dans systeme/interface/os-config.json" % version)
    # ce qui reste de l'ancien dossier (ce que tu y avais ajouté) part dans les archives
    if os.path.isdir(ANCIENNE):
        restants = [os.path.join(d, f) for d, _, fs in os.walk(ANCIENNE) for f in fs]
        if restants:
            os.makedirs(archives, exist_ok=True)
            for f in restants:
                dest = os.path.join(archives, os.path.relpath(f, ANCIENNE))
                if os.path.exists(dest):
                    dest += "." + datetime.date.today().isoformat()
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.move(f, dest)
            gardes += [rel(f) for f in restants]
        shutil.rmtree(ANCIENNE, ignore_errors=True)
    if gardes:
        faits.append("interface : %d fichier(s) que tu avais changés ou ajoutés dans interface/ sont dans archives/interface/"
                     % len(gardes))
    # dans le commit de la fusion : le plugin, tes réglages, ce qui est parti dans les archives, l'ancien dossier retiré
    # un chemin à la fois : un chemin qui n'existe plus ferait échouer tout l'ajout
    for c in ("interface", "plugins/interface", "systeme/interface", "archives/interface"):
        git("add", "-A", "--", c)
    if conflits:
        autres = en_conflit()
        faits.append("interface : %d conflit(s) de interface/ réglés ; " % len(conflits)
                     + ("il en reste ailleurs (%s) : règle-les, puis git commit --no-edit" % ", ".join(autres[:5])
                        if autres else "finis la fusion : git commit --no-edit"))
    faits.append("interface : relance-la à sa nouvelle place, python3 plugins/interface/service.py installer")
    return True


def cmd_maj(seul=None):
    faits, cat = [], catalogue()
    if seul and seul not in cat:
        raise SystemExit("« %s » n'est ni dans plugins/catalogue.json, ni dans plugins/catalogue-perso.json. Plugins : %s" % (seul, ", ".join(cat)))
    avant = {nom: version_branchee(nom) for nom in cat}
    if seul in (None, "interface"):
        reprendre_interface(cat, faits)
    for nom, p in cat.items():
        if seul and nom != seul:
            continue
        dossier = os.path.join(PLUGINS, nom)
        v = version_branchee(nom)
        if v:
            version, souci = version_compatible(p)
            if souci:
                faits.append("%s : reste en version %s, %s" % (nom, v, souci))
            elif not os.path.isfile(os.path.join(dossier, "PLUGIN.md")):
                poser(p, version)
                faits.append("%s : des fichiers manquaient, retéléchargé en version %s" % (nom, version))
            elif version_de(version) > version_de(v):
                poser(p, version)
                faits.append("%s : %s → %s, retéléchargé" % (nom, v, version))
            continue
        if os.path.isdir(dossier):
            # un ancien dossier du socle, encore là (la mise à jour ne l'a pas retiré)
            if etait_branche(p):
                version, souci = version_compatible(p)
                if souci:
                    faits.append("%s : %s" % (nom, souci))
                    continue
                poser(p, version)
                faits.append("%s : était branché, devient un plugin téléchargé, version %s" % (nom, version))
            else:
                cible = place_archive(nom)
                os.makedirs(ARCHIVES, exist_ok=True)
                shutil.move(dossier, cible)
                faits.append("%s : pas branché, l'ancien dossier part dans %s" % (nom, rel(cible)))
            continue
        code, _ = git("cat-file", "-e", "ORIG_HEAD:plugins/%s/PLUGIN.md" % nom)
        if code:
            if seul:
                faits.append("%s : pas branché ; pour le brancher : plugins.py telecharger %s" % (nom, nom))
            continue  # jamais eu chez toi, ou déjà repris : rien à faire
        if etait_branche(p):
            version, souci = version_compatible(p)
            if souci:
                faits.append("%s : %s" % (nom, souci))
                continue
            poser(p, version)
            faits.append("%s : était branché, retéléchargé en version %s" % (nom, version))
        elif not os.path.exists(os.path.join(ARCHIVES, nom)):
            cible = archiver_depuis_git(nom)
            if cible:
                faits.append("%s : pas branché, l'ancien dossier part dans %s" % (nom, rel(cible)))
    # un écran sorti d'un plugin (« sortie_de » au catalogue) suit qui l'avait : la mise à jour qui passe ce plugin
    # au-delà de la version de la sortie branche aussi le nouveau, s'il ne l'est pas déjà
    for nom, p in cat.items():
        s = p.get("sortie_de") or {}
        origine, seuil = s.get("plugin"), s.get("version")
        if not origine or not seuil or version_branchee(nom) or (seul and seul not in (nom, origine)):
            continue
        a, b = avant.get(origine), version_branchee(origine)
        if b and version_de(b) >= version_de(seuil) and (a is None or version_de(a) < version_de(seuil)):
            version, souci = version_compatible(p)
            if souci:
                faits.append("%s : sort de %s, mais %s" % (nom, origine, souci))
                continue
            poser(p, version)
            faits.append("%s : sort de %s %s et devient un plugin, branché en version %s (pour t'en passer : déplace plugins/%s dans archives/)"
                         % (nom, origine, seuil, version, nom))
    # ce qui vient d'être posé entre dans le prochain commit (celui de la fusion, par « synchro.sh maj »)
    for nom in cat:
        if (not seul or nom == seul) and os.path.isdir(os.path.join(PLUGINS, nom)):
            git("add", "-A", "--", "plugins/" + nom)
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
    elif a[:1] == ["maj"] and len(a) <= 2:
        cmd_maj(a[1] if len(a) == 2 else None)
    elif a[:1] == ["ranger"] and len(a) == 2:
        cmd_ranger(a[1])
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
