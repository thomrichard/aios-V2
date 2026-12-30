#!/usr/bin/env python3
"""Valide seul ce qui attend dans l'Outbox depuis trop longtemps : chaque fichier en statut a-valider dont la
dernière retouche (champ maj, sinon cree) a plus de N jours (3 par défaut) prend le statut de fin de son type
(clos, d'après systeme/metadonnees.md), et maj prend la date du jour. La fiche ne bouge pas ; le fichier qu'elle
faisait attendre dans outbox/ (champ fichier: outbox/<nom>, un PDF ou une image à joindre) la rejoint dans son
dossier, et le champ fichier: suit. outbox/ ne garde que ce qui n'est pas encore utilisé.

Puis il vide outbox/ de ce qui ne sert plus. Un fichier resté là alors que sa fiche est close la rejoint, même si la
fiche en a plusieurs, ou ne le cite que dans son texte. Un double, ou un fichier qu'aucune fiche ne cite depuis plus de
7 jours, va dans outbox/poubelle/ : l'utilisateur la parcourt et la vide lui-même, aucun script n'y supprime rien.

Validé par la nuit ne veut pas dire lu : la trace dans outbox/ranges.md porte « nuit, non lu », et la ligne de
journal/log.md dit combien sont passés sans lecture ; le point du jour la reprend. Sans IA : c'est une routine
directe (systeme/routines.md).

  python3 systeme/scripts/valider.py            valide ce qui attend depuis plus de 3 jours
  python3 systeme/scripts/valider.py --jours 7  depuis plus de 7 jours
  python3 systeme/scripts/valider.py --essai    dit ce qu'il validerait, sans rien écrire
  python3 systeme/scripts/valider.py --ramener  ramène à côté de sa fiche chaque fichier d'outbox/ dont la fiche
                                                a déjà son statut de fin (validée avant cette règle, ou à la main)
  python3 systeme/scripts/valider.py --fiche <chemin> [--fiche <chemin>…] [--json]
                                                valide tout de suite ces fiches, si elles sont en a-valider : le
                                                bouton « Valider » de l'interface (Outbox, Bureau) passe par là
"""
import argparse
import datetime
import filecmp
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from index import RACINE, lire_entete, types_regles  # noqa: E402

# ce que l'Outbox ne montre pas : le socle, les archives, l'interface (le même choix que interface/server.js)
HORS = ("archives/", "systeme/", "skills/", "interface/", "plugins/")
SAUTES = {"node_modules", "__pycache__", "venv", "os-runs"}
POUBELLE, JOURS_POUBELLE = "outbox/poubelle", 7
# les fichiers de service d'outbox/, qui ont leur place là
SERVICE = {"index.html", "ranges.md", "_images.md", "_index.md"}
IMAGES = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg")


def en_attente():
    """Les fichiers en a-valider : (chemin relatif, en-tête)."""
    for dossier, sous, fichiers in os.walk(RACINE):
        sous[:] = sorted(s for s in sous if not s.startswith(".") and s not in SAUTES)
        for nom in sorted(fichiers):
            if not nom.endswith(".md") or nom == "_index.md":
                continue
            rel = os.path.relpath(os.path.join(dossier, nom), RACINE).replace(os.sep, "/")
            if rel.startswith(HORS):
                continue
            e = lire_entete(os.path.join(RACINE, rel))
            if e.get("statut") == "a-valider":
                yield rel, e


def date_de(e):
    for champ in ("maj", "cree"):
        try:
            return datetime.date.fromisoformat(e.get(champ, ""))
        except ValueError:
            continue
    return None


def fin_de(type_, regles):
    """Le premier statut de fin du type, d'après systeme/metadonnees.md ; clos s'il n'en dit rien."""
    fins = regles.get(type_, ([], []))[1]
    return fins[0] if fins else "clos"


def poser(chemin, champs):
    """Réécrit ces champs dans l'en-tête, ajoute ceux qui manquent, et ne touche à rien d'autre."""
    with open(chemin, encoding="utf-8", newline="") as f:
        lignes = f.read().split("\n")
    fin = 1
    while fin < len(lignes) and lignes[fin].strip() != "---":
        fin += 1
    for cle, valeur in champs.items():
        for i in range(1, fin):
            if lignes[i].startswith(cle + ":"):
                lignes[i] = f"{cle}: {valeur}" + ("\r" if lignes[i].endswith("\r") else "")
                break
        else:
            lignes.insert(fin, f"{cle}: {valeur}" + ("\r" if lignes[0].endswith("\r") else ""))
            fin += 1
    temporaire = chemin + ".tmp"
    with open(temporaire, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lignes))
    os.replace(temporaire, chemin)


def fichiers_outbox(e):
    """Les fichiers que la fiche fait attendre dans outbox/ : les valeurs outbox/<nom> de son champ fichier:."""
    trouves = []
    for v in str(e.get("fichier", "")).strip("[]").split(","):
        v = re.sub(r"\s*\(.*$", "", v.strip())  # « outbox/x.pdf (revient ici après l'envoi) »
        if v.startswith("outbox/") and v.count("/") == 1 and len(v) > 7:
            trouves.append(v)
    return trouves


def fiches():
    """Les fiches du workspace : (chemin relatif, texte). Ni les journaux, ni les fichiers générés."""
    for dossier, sous, fichiers in os.walk(RACINE):
        sous[:] = sorted(s for s in sous if not s.startswith(".") and s not in SAUTES)
        for nom in sorted(fichiers):
            rel = os.path.relpath(os.path.join(dossier, nom), RACINE).replace(os.sep, "/")
            if not nom.endswith(".md") or nom.startswith("_") or rel.startswith(HORS + ("outbox/", "journal/", "vues/")):
                continue
            try:
                with open(os.path.join(RACINE, rel), encoding="utf-8", newline="") as f:
                    yield rel, f.read()
            except (OSError, UnicodeDecodeError):
                continue


def suivre(ancien, nouveau):
    """Les fiches qui citent le fichier déplacé citent sa nouvelle place : un lien part de la fiche, le reste de la racine."""
    nom = re.escape(ancien) + r"(?![\w-]|\.\w)"
    for rel, texte in fiches():
        if ancien not in texte:
            continue
        lien = os.path.relpath(nouveau, os.path.dirname(rel) or ".").replace(os.sep, "/")
        neuf = re.sub(r"\]\((?:\.\./)*" + nom, lambda _: "](" + lien, texte)
        neuf = re.sub(r"(?<![\w/.-])" + nom, lambda _: nouveau, neuf)
        if neuf != texte:
            with open(os.path.join(RACINE, rel), "w", encoding="utf-8", newline="") as f:
                f.write(neuf)


def suivre_image(ancien, nouveau):
    """La ligne d'une image, dans outbox/_images.md, part avec elle dans l'_images.md de son nouveau dossier."""
    source = os.path.join(RACINE, "outbox", "_images.md")
    if not ancien.lower().endswith(IMAGES) or not os.path.isfile(source):
        return
    with open(source, encoding="utf-8", newline="") as f:
        lignes = f.read().split("\n")
    k = next((i for i, l in enumerate(lignes) if l.startswith(f"| `{os.path.basename(ancien)}`")), None)
    if k is None:
        return
    dossier = os.path.dirname(nouveau)
    cible = os.path.join(RACINE, dossier, "_images.md")
    ligne = re.sub(r"\]\(\.\./([^)]+)\)",
                   lambda m: "](" + os.path.relpath(m[1], dossier or ".").replace(os.sep, "/") + ")", lignes.pop(k))
    if os.path.isfile(cible):
        with open(cible, encoding="utf-8", newline="") as f:
            table = f.read().rstrip("\n").split("\n")
    else:
        table = [f"# {os.path.basename(dossier)} · images", "", "| Fichier | Ce qu'elle montre | Origine | Sert à |", "|---|---|---|---|"]
    if not any(l.startswith(f"| `{os.path.basename(ancien)}`") for l in table):
        table.insert(max((i for i, l in enumerate(table) if l.startswith("|")), default=len(table) - 1) + 1, ligne)
        with open(cible, "w", encoding="utf-8", newline="") as f:
            f.write("\n".join(table) + "\n")
    with open(source, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lignes))


def jeter(ancien):
    """Le fichier passe dans outbox/poubelle/, sans rien y écraser. Rien n'est supprimé."""
    base, ext = os.path.splitext(os.path.basename(ancien))
    nouveau, n = f"{POUBELLE}/{base}{ext}", 2
    while os.path.exists(os.path.join(RACINE, nouveau)):
        nouveau, n = f"{POUBELLE}/{base}-{n}{ext}", n + 1
    os.makedirs(os.path.join(RACINE, POUBELLE), exist_ok=True)
    os.replace(os.path.join(RACINE, ancien), os.path.join(RACINE, nouveau))
    return nouveau


def deplacer(rel, ancien, essai=False):
    """Un fichier d'outbox/ rejoint le dossier de la fiche rel ; ce qui le cite suit. Renvoie (ancien, nouveau), None
    s'il n'est pas là, ou un message si un autre fichier du même nom est déjà à côté. Un double exact va à la poubelle."""
    if not os.path.isfile(os.path.join(RACINE, ancien)):
        return None
    nouveau = "/".join(filter(None, (os.path.dirname(rel), os.path.basename(ancien))))
    if os.path.exists(os.path.join(RACINE, nouveau)):
        if not filecmp.cmp(os.path.join(RACINE, ancien), os.path.join(RACINE, nouveau), shallow=False):
            return f"{ancien} reste dans outbox/ : {nouveau} existe déjà, et il est différent"
        if not essai:
            jeter(ancien)
    elif not essai:
        os.replace(os.path.join(RACINE, ancien), os.path.join(RACINE, nouveau))
        suivre_image(ancien, nouveau)
    if not essai:
        chemin = os.path.join(RACINE, rel)
        brut = str(lire_entete(chemin).get("fichier", ""))
        if ancien in fichiers_outbox({"fichier": brut}):
            valeur = re.sub(r"\s*\([^)]*\)", "", brut.strip("[]").replace(ancien, nouveau)).strip()
            poser(chemin, {"fichier": valeur if "," not in valeur else f"[{valeur}]"})
        suivre(ancien, nouveau)
    return ancien, nouveau


def ramener(rel, e, essai=False):
    """Tous les fichiers d'outbox/ que nomme le champ fichier: de la fiche rel la rejoignent."""
    return [r for r in (deplacer(rel, ancien, essai) for ancien in fichiers_outbox(e)) if r]


def ranger_outbox(essai=False, poubelle=True):
    """Ce qui traîne dans outbox/ : (rejoint sa fiche, mis à la poubelle, messages)."""
    ramenes, jetes, restes = [], [], []
    base = os.path.join(RACINE, "outbox")
    noms = [n for n in sorted(os.listdir(base)) if n not in SERVICE and not n.startswith(".")
            and os.path.isfile(os.path.join(base, n))] if os.path.isdir(base) else []
    if not noms:
        return ramenes, jetes, restes
    regles, toutes = types_regles(), []
    for rel, texte in fiches():
        e = lire_entete(os.path.join(RACINE, rel))
        fins = regles.get(e.get("type", ""), ([], []))[1] or ["clos"]
        toutes.append((rel, unicodedata.normalize("NFC", texte), e, e.get("statut") in fins))
    limite = datetime.datetime.now().timestamp() - JOURS_POUBELLE * 86400
    for nom in noms:
        ancien, net = f"outbox/{nom}", unicodedata.normalize("NFC", nom)
        souche = os.path.splitext(net)[0]
        champ = [r for r, _, e, close in toutes if close and ancien in fichiers_outbox(e)]
        memes = [(r, close) for r, _, _, close in toutes if os.path.basename(r)[:-3] == souche]
        citent = [(r, close) for r, texte, _, close in toutes if "outbox/" + net in texte]
        closes = [r for r, close in memes if close] or [r for r, close in citent if close]
        vivantes = [r for r, close in memes if not close] or ([] if any(c for _, c in memes) else [r for r, c in citent if not c])
        fiche = champ[0] if champ else closes[0] if len(closes) == 1 and not vivantes else None
        if fiche:
            r = deplacer(fiche, ancien, essai)
            (restes if isinstance(r, str) else ramenes).append(r)
        elif poubelle and not memes and not citent and os.path.getmtime(os.path.join(base, nom)) < limite:
            jetes.append((ancien, f"{POUBELLE}/{nom}" if essai else jeter(ancien)))
    return ramenes, jetes, restes


def tout_ramener(essai=False):
    """Les fichiers d'outbox/ dont la fiche a déjà son statut de fin."""
    ramenes, _, restes = ranger_outbox(essai, poubelle=False)
    for r in restes:
        print("  " + r)
    for r in ramenes:
        print(f"  {r[0]} → {r[1]}")
    print(f"{len(ramenes)} fichier(s) " + ("à ramener" if essai else "ramené(s)") + " depuis outbox/.")
    return 0


def valider_fiches(chemins, en_json=False):
    """Le bouton « Valider » : ces fiches, si elles sont en a-valider, prennent le statut de fin de leur type et maj du
    jour, et le fichier qu'elles faisaient attendre dans outbox/ les rejoint. Rien n'est écrit pour une autre."""
    regles, aujourdhui = types_regles(), datetime.date.today().isoformat()
    faits, ramenes, restes = [], [], []
    for brut in dict.fromkeys(chemins):
        rel = brut.replace("\\", "/").lstrip("/")
        chemin = os.path.realpath(os.path.join(RACINE, rel))
        if not chemin.startswith(os.path.realpath(RACINE) + os.sep) or not rel.endswith(".md") or rel.startswith(HORS) \
                or any(p.startswith(".") for p in rel.split("/")) or not os.path.isfile(chemin):
            restes.append(f"{rel} : pas une fiche de l'AIOS, rien n'a changé")
            continue
        e = lire_entete(chemin)
        if e.get("statut") != "a-valider":
            continue
        poser(chemin, {"statut": fin_de(e.get("type", ""), regles), "maj": aujourdhui})
        for r in ramener(rel, e):
            if isinstance(r, str):
                restes.append(r)
            else:
                ramenes.append({"de": r[0], "vers": r[1]})
        faits.append(rel)
    if en_json:
        print(json.dumps({"chemins": faits, "ramenes": ramenes, "restes": restes}, ensure_ascii=False))
    else:
        for rel in faits:
            print("Validé : " + rel)
        for r in ramenes:
            print(f"  {r['de']} → {r['vers']}")
        for r in restes:
            print("  " + r)
        if not faits:
            print("Rien à valider : ces fiches ne sont pas en a-valider.")
    return 0


def ajouter(rel, lignes):
    """Ajoute ces lignes au bout du fichier, sans se coller à une dernière ligne sans retour."""
    if not lignes:
        return
    chemin = os.path.join(RACINE, rel)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    coupe = os.path.exists(chemin) and os.path.getsize(chemin) > 0 and not open(chemin, "rb").read().endswith(b"\n")
    with open(chemin, "a", encoding="utf-8") as f:
        f.write(("\n" if coupe else "") + "\n".join(lignes) + "\n")


def main():
    p = argparse.ArgumentParser(description="Valide seul ce qui attend dans l'Outbox depuis plus de N jours.")
    p.add_argument("--jours", type=int, default=3)
    p.add_argument("--essai", action="store_true")
    p.add_argument("--ramener", action="store_true")
    p.add_argument("--fiche", action="append", default=[])
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if a.fiche:
        return valider_fiches(a.fiche, a.json)
    if a.ramener:
        return tout_ramener(a.essai)
    aujourdhui = datetime.date.today()
    regles = types_regles()
    faits = []
    for rel, e in en_attente():
        d = date_de(e)
        if d is None or (aujourdhui - d).days <= a.jours:
            continue
        if not a.essai:
            poser(os.path.join(RACINE, rel), {"statut": fin_de(e.get("type", ""), regles), "maj": aujourdhui.isoformat()})
        for r in ramener(rel, e, a.essai):
            if isinstance(r, str):
                print(r)
        faits.append(rel)
    ramenes, jetes, restes = ranger_outbox(a.essai)
    for titre, liste in (("Rejoint sa fiche", ramenes), ("À la poubelle (outbox/poubelle/), à parcourir puis à vider", jetes)):
        if liste:
            print(f"{titre} ({len(liste)}) :")
            for ancien, nouveau in liste:
                print(f"  {ancien} → {nouveau}")
    for r in restes:
        print("  " + r)
    if not faits:
        print(f"Rien n'attend depuis plus de {a.jours} jours.")
    else:
        print(("Validerait" if a.essai else "Validé") + f" par la nuit, non lu ({len(faits)}) :")
        for rel in faits:
            print("  " + rel)
    if not a.essai:
        # la trace de l'Outbox, marquée « nuit, non lu » : personne n'a relu ces fichiers
        quand = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        ajouter(os.path.join("outbox", "ranges.md"), [f"- {quand} · {rel} · nuit, non lu" for rel in faits]
                + [f"- {quand} · {nouveau} · poubelle" for _, nouveau in jetes])
        lignes = []
        if faits:
            s = "s" if len(faits) > 1 else ""
            noms = ", ".join(os.path.basename(r)[:-3] for r in faits[:5]) + (f" et {len(faits) - 5} autres" if len(faits) > 5 else "")
            lignes.append(f"- {aujourdhui.isoformat()} · routine valider | {len(faits)} fichier{s} validé{s} par la nuit sans lecture après {a.jours} jours : {noms}")
        if jetes:
            s = "s" if len(jetes) > 1 else ""
            lignes.append(f"- {aujourdhui.isoformat()} · routine valider | {len(jetes)} fichier{s} sans fiche mis dans outbox/poubelle/, à parcourir puis à vider")
        ajouter(os.path.join("journal", "log.md"), lignes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
