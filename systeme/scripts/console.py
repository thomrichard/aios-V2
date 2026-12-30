"""Les accents, partout pareils. Sous Windows, Python écrit ce qu'un agent lit de lui dans un vieux codage (cp1252) :
les accents arrivent abîmés, et un caractère absent de ce codage (→) arrête le script. Importer ce module met les
sorties du script, et celles des scripts Python qu'il lance, en UTF-8. Sur Mac et Linux, c'est déjà le cas.
"""
import os
import sys

for _flux in (sys.stdout, sys.stderr):
    try:
        _flux.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):  # pas de sortie (pythonw), ou une sortie remplacée
        pass
os.environ["PYTHONUTF8"] = "1"
os.environ["PYTHONIOENCODING"] = "utf-8"


def texte(octets):
    """La sortie d'une commande Windows (schtasks) : en UTF-8 si elle l'est, sinon dans le codage de la console."""
    for codage in ("utf-8", "oem", "mbcs", "cp850"):
        try:
            return octets.decode(codage)
        except (UnicodeDecodeError, LookupError):
            continue
    return octets.decode("utf-8", errors="replace")
