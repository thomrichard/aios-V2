#!/usr/bin/env python3
"""Garde l'interface de ton AIOS allumée. Depuis le 2026-12-18, l'interface est un plugin (plugins/interface/) :
ce script passe la main à son service, plugins/interface/service.py, avec les mêmes mots.

Usage : python3 systeme/scripts/interface.py installer | retirer | etat [--essai] [--prefixe <nom>]
  (sous Windows : python ou py à la place de python3)

Sans le plugin : « branche le plugin interface » (python3 systeme/scripts/plugins.py telecharger interface,
puis plugins/interface/PLUGIN.md).
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import console  # noqa: E402,F401

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERVICE = os.path.join(RACINE, "plugins", "interface", "service.py")

if __name__ == "__main__":
    if not os.path.isfile(SERVICE):
        sys.exit("L'interface n'est pas branchée (plugins/interface/ manque). Pour la brancher : "
                 "python3 systeme/scripts/plugins.py telecharger interface, puis suis plugins/interface/PLUGIN.md.")
    sys.exit(subprocess.call([sys.executable, SERVICE] + sys.argv[1:]))
