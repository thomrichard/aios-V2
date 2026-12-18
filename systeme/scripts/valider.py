#!/usr/bin/env python3
"""Valide seul ce qui attend dans l'Outbox depuis trop longtemps : chaque fichier en statut a-valider dont la
dernière retouche (champ maj, sinon cree) a plus de N jours (3 par défaut) prend le statut de fin de son type
(clos, d'après systeme/metadonnees.md), et maj prend la date du jour. La fiche ne bouge pas ; le fichier qu'elle
faisait attendre dans outbox/ (champ fichier: outbox/<nom>, un PDF ou une image à joindre) la rejoint dans son
dossier, et le champ fichier: suit. outbox/ ne garde que ce qui n'est pas encore utilisé.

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
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from index import RACINE, lire_entete, types_regles  # noqa: E402

# ce que l'Outbox ne montre pas : le socle, les archives, l'interface (le même choix que interface/server.js)
HORS = ("archives/", "systeme/", "skills/", "interface/", "plugins/")
SAUTES = {"node_modules", "__pycache__", "venv", "os-runs"}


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


def fichier_outbox(e):
    """Le fichier que la fiche fait attendre dans outbox/ : sa valeur dans le champ fichier: (outbox/<nom>), ou None."""
    for v in str(e.get("fichier", "")).split(","):
        v = re.sub(r"\s*\(.*$", "", v.strip())  # « outbox/x.pdf (revient ici après l'envoi) »
        if v.startswith("outbox/") and v.count("/") == 1 and len(v) > 7:
            return v
    return None


def ramener(rel, e, essai=False):
    """Le fichier d'outbox/ de la fiche rel rejoint le dossier de la fiche, et son champ fichier: suit.
    Renvoie (ancien, nouveau), None s'il n'y a rien à ramener, ou un message si le nom est déjà pris à côté."""
    ancien = fichier_outbox(e)
    if not ancien or not os.path.isfile(os.path.join(RACINE, ancien)):
        return None
    nouveau = os.path.dirname(rel) + "/" + os.path.basename(ancien) if os.path.dirname(rel) else os.path.basename(ancien)
    if os.path.exists(os.path.join(RACINE, nouveau)):
        return f"{ancien} reste dans outbox/ : {nouveau} existe déjà"
    if not essai:
        os.replace(os.path.join(RACINE, ancien), os.path.join(RACINE, nouveau))
        brut = str(e.get("fichier", ""))
        valeur = re.sub(r"\s*\([^)]*\)", "", brut.replace(ancien, nouveau)).strip()
        poser(os.path.join(RACINE, rel), {"fichier": valeur if "," not in valeur else f"[{valeur}]"})
    return ancien, nouveau


def tout_ramener(essai=False):
    """Les fiches à leur statut de fin dont le fichier attend encore dans outbox/."""
    regles, faits = types_regles(), []
    for dossier, sous, fichiers in os.walk(RACINE):
        sous[:] = sorted(s for s in sous if not s.startswith(".") and s not in SAUTES)
        for nom in sorted(fichiers):
            rel = os.path.relpath(os.path.join(dossier, nom), RACINE).replace(os.sep, "/")
            if not nom.endswith(".md") or rel.startswith(HORS + ("outbox/",)):
                continue
            e = lire_entete(os.path.join(RACINE, rel))
            if not fichier_outbox(e) or e.get("statut") not in (regles.get(e.get("type", ""), ([], []))[1] or ["clos"]):
                continue
            r = ramener(rel, e, essai)
            if r:
                faits.append(r)
    for r in faits:
        print("  " + (r if isinstance(r, str) else f"{r[0]} → {r[1]}"))
    print(f"{len(faits)} fichier(s) " + ("à ramener" if essai else "traité(s)") + " depuis outbox/.")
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
        r = ramener(rel, e)
        if isinstance(r, str):
            restes.append(r)
        elif r:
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
        r = ramener(rel, e, a.essai)
        if isinstance(r, str):
            print(r)
        faits.append(rel)
    if not faits:
        print(f"Rien n'attend depuis plus de {a.jours} jours.")
        return 0
    print(("Validerait" if a.essai else "Validé") + f" par la nuit, non lu ({len(faits)}) :")
    for rel in faits:
        print("  " + rel)
    if not a.essai:
        # la trace de l'Outbox, marquée « nuit, non lu » : personne n'a relu ces fichiers
        quand = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        ranges = os.path.join(RACINE, "outbox", "ranges.md")
        os.makedirs(os.path.dirname(ranges), exist_ok=True)
        coupe_r = os.path.exists(ranges) and os.path.getsize(ranges) > 0 and not open(ranges, "rb").read().endswith(b"\n")
        with open(ranges, "a", encoding="utf-8") as f:
            f.write(("\n" if coupe_r else "") + "".join(f"- {quand} · {rel} · nuit, non lu\n" for rel in faits))
        journal = os.path.join(RACINE, "journal", "log.md")
        os.makedirs(os.path.dirname(journal), exist_ok=True)
        noms = ", ".join(os.path.basename(r)[:-3] for r in faits[:5]) + (f" et {len(faits) - 5} autres" if len(faits) > 5 else "")
        coupe = os.path.exists(journal) and os.path.getsize(journal) > 0 and not open(journal, "rb").read().endswith(b"\n")
        with open(journal, "a", encoding="utf-8") as f:
            f.write(("\n" if coupe else "") + f"- {aujourdhui.isoformat()} · routine valider | {len(faits)} fichier{'s' if len(faits) > 1 else ''} "
                    f"validé{'s' if len(faits) > 1 else ''} par la nuit sans lecture après {a.jours} jours : {noms}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
