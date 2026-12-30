#!/usr/bin/env python3
"""Lit les commentaires laissés sur les fiches (systeme/bureau/commentaires.json) et retire ceux qui sont traités.
L'agent les annonce en début de session ; ils y attendent jusqu'à ce qu'on les règle.

  python3 systeme/scripts/commentaires.py                       les commentaires en attente, du plus ancien au plus récent
  python3 systeme/scripts/commentaires.py regler <id> [<id>…]   les retire : ils sont traités
  … --fait "<ce qui a été fait>"   avec regler : le note dans journal/log.md
  … --json                         la réponse en JSON
"""
import argparse
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from index import RACINE  # noqa: E402
from valider import ajouter  # noqa: E402

FICHIER = os.path.join(RACINE, "systeme", "bureau", "commentaires.json")


def lire():
    """(le contenu du fichier, sa liste de commentaires). Un fichier illisible lève ValueError : on n'écrit pas dessus."""
    if not os.path.isfile(FICHIER):
        return {"commentaires": []}, []
    with open(FICHIER, encoding="utf-8") as f:
        texte = f.read()
    d = json.loads(texte) if texte.strip() else {"commentaires": []}
    if isinstance(d, list):
        d = {"commentaires": d}
    if not isinstance(d, dict) or not isinstance(d.get("commentaires"), list):
        raise ValueError("pas de liste « commentaires »")
    return d, [c for c in d["commentaires"] if isinstance(c, dict) and c.get("id") and c.get("fiche")]


def ecrire(d):
    temporaire = FICHIER + ".tmp"
    with open(temporaire, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    os.replace(temporaire, FICHIER)


def montrer(c):
    perdue = "" if os.path.isfile(os.path.join(RACINE, c["fiche"])) else " (fiche introuvable : déplacée ou archivée ?)"
    print(f"\n[{c['id']}] {c['fiche']}{perdue} · {c.get('cree', '')}")
    if c.get("citation"):
        ligne = f" (vers la ligne {c['ligne']})" if c.get("ligne") else ""
        print(f"  Sur « {c['citation']} »{ligne}")
    print("  " + str(c.get("texte", "")).strip().replace("\n", "\n  "))
    if c.get("calibrer"):
        print("  À calibrer : vaut au-delà de cette fiche, à proposer à /calibrate.")


def main():
    p = argparse.ArgumentParser(description="Les commentaires laissés sur les fiches.")
    p.add_argument("action", nargs="?", choices=["liste", "regler"], default="liste")
    p.add_argument("ids", nargs="*")
    p.add_argument("--fait", default="")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if a.action == "regler" and not a.ids:
        p.error("regler demande au moins un id")
    try:
        d, liste = lire()
    except ValueError as e:
        print(json.dumps({"erreur": str(e)}, ensure_ascii=False) if a.json else
              f"systeme/bureau/commentaires.json ne se lit pas ({e}) : corrige-le, rien n'y a été écrit.")
        return 1
    if a.action == "liste":
        liste.sort(key=lambda c: str(c.get("cree", "")))
        if a.json:
            print(json.dumps({"commentaires": liste}, ensure_ascii=False))
        elif not liste:
            print("Aucun commentaire en attente.")
        else:
            print(f"{len(liste)} commentaire{'s' if len(liste) > 1 else ''} en attente :")
            for c in liste:
                montrer(c)
        return 0
    regles = [c for c in liste if c["id"] in a.ids]
    absents = [i for i in dict.fromkeys(a.ids) if i not in {c["id"] for c in regles}]
    if regles:
        d["commentaires"] = [c for c in d["commentaires"] if c not in regles]
        ecrire(d)
        if a.fait.strip():
            jour = datetime.date.today().isoformat()
            fait = " ".join(a.fait.split())
            ajouter(os.path.join("journal", "log.md"), [f"- {jour} · commentaire {f} | {fait}" for f in dict.fromkeys(c["fiche"] for c in regles)])
    if a.json:
        print(json.dumps({"regles": [c["id"] for c in regles], "absents": absents}, ensure_ascii=False))
    else:
        for c in regles:
            print(f"Réglé : [{c['id']}] {c['fiche']}")
        for i in absents:
            print(f"Pas de commentaire {i} : déjà réglé ?")
    return 1 if absents else 0


if __name__ == "__main__":
    sys.exit(main())
