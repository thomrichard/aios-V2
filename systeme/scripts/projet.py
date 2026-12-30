#!/usr/bin/env python3
"""Clôt ou rouvre un projet : le statut de sa fiche (projets/<slug>.md) passe à son statut de fin (clos, d'après
systeme/metadonnees.md) ou revient au premier (actif), et maj prend la date du jour. Rien d'autre ne change dans la
fiche : ses tâches encore ouvertes y restent, et le script les dit, car plus rien ne les rappellera.

L'action vit ici, dans le socle : l'agent, l'interface et n'importe quel plugin lancent la même commande.

  python3 systeme/scripts/projet.py clore <slug>                      clôt le projet (clos)
  python3 systeme/scripts/projet.py clore <slug> --statut abandonne   le ferme avec un autre statut de fin
  python3 systeme/scripts/projet.py rouvrir <slug>                    le remet dans les projets en cours
  … --essai   dit ce qui changerait, sans rien écrire
  … --json    la réponse en JSON, pour l'interface et les plugins, qui relancent eux-mêmes index.py
"""
import argparse
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import index  # noqa: E402
from valider import ajouter, poser  # noqa: E402


def trouver(nom):
    """La fiche du projet, depuis son nom ou son chemin : (chemin relatif, en-tête), ou un message."""
    slug = re.sub(r"\.md$", "", re.sub(r"^projets/", "", nom.replace("\\", "/").strip()))
    rel = f"projets/{slug}.md"
    if not re.fullmatch(r"[^/\\]+", slug) or slug.startswith((".", "_")) or not os.path.isfile(os.path.join(index.RACINE, rel)):
        return f"Pas de projet « {nom} » dans projets/."
    e = index.lire_entete(os.path.join(index.RACINE, rel))
    return (rel, e) if e.get("type") == "projet" else f"{rel} n'est pas la fiche d'un projet."


def taches_ouvertes(rel):
    with open(os.path.join(index.RACINE, rel), encoding="utf-8") as f:
        return re.findall(r"^[ \t]*[-*+] \[ \][ \t]+(.+?)[ \t]*$", f.read(), flags=re.M)


def changer(action, nom, statut=None, essai=False):
    """Le résultat en dict ; « erreur » si rien n'a pu se faire."""
    statuts, fins = index.types_regles().get("projet") or (["actif"], ["clos"])
    trouve = trouver(nom)
    if isinstance(trouve, str):
        return {"erreur": trouve}
    rel, e = trouve
    clos = e.get("statut") in fins
    if action == "clore":
        voulu = statut or fins[0]
        if voulu not in fins:
            return {"erreur": f"« {voulu} » n'est pas un statut de fin d'un projet ({', '.join(fins)})."}
        change = e.get("statut") != voulu
    else:
        voulu, change = (statuts[0], True) if clos else (e.get("statut"), False)
    ouvertes = taches_ouvertes(rel)
    if change and not essai:
        jour = datetime.date.today().isoformat()
        poser(os.path.join(index.RACINE, rel), {"statut": voulu, "maj": jour})
        n = len(ouvertes)
        suite = f"{voulu}, {n} tâche{'s' if n > 1 else ''} encore ouverte{'s' if n > 1 else ''}" if action == "clore" else f"rouvert ({voulu})"
        ajouter(os.path.join("journal", "log.md"), [f"- {jour} · projet {os.path.basename(rel)[:-3]} | {suite}"])
    return {"chemin": rel, "avant": e.get("statut", ""), "statut": voulu, "change": change, "ouvertes": ouvertes}


def main():
    p = argparse.ArgumentParser(description="Clôt ou rouvre un projet.")
    p.add_argument("action", choices=["clore", "rouvrir"])
    p.add_argument("projet", help="son nom (refonte-site) ou son chemin (projets/refonte-site.md)")
    p.add_argument("--statut", help="un autre statut de fin (abandonne)")
    p.add_argument("--essai", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    r = changer(a.action, a.projet, a.statut, a.essai)
    if a.json:
        print(json.dumps(r, ensure_ascii=False))
    elif "erreur" in r:
        print(r["erreur"])
    else:
        if not r["change"]:
            print(f"Rien à changer : {r['chemin']} est déjà en « {r['statut']} ».")
        else:
            print(f"{r['chemin']} : {r['avant'] or 'sans statut'} → {r['statut']}" + (" (essai, rien d'écrit)" if a.essai else ""))
        if a.action == "clore" and r["ouvertes"]:
            print(f"Encore ouvertes dans sa fiche ({len(r['ouvertes'])}), plus rien ne les rappellera :")
            for t in r["ouvertes"]:
                print("  - " + t)
        if r["change"] and not a.essai:
            sys.stdout.flush()
            index.main()
    return 1 if "erreur" in r else 0


if __name__ == "__main__":
    sys.exit(main())
