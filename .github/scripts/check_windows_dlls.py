# -*- coding: utf-8 -*-
"""
Vérifie le dossier produit par PyInstaller (dist/EditeurChore) :
aucune DLL / .pyd embarquée ne doit dépendre de DLL absentes des
Windows 10 « ordinaires » (ex. icuuc.dll système, importée par Qt >= 6.12).

Usage : python check_windows_dlls.py <dossier dist/EditeurChore>
"""
import os
import sys

import pefile

# DLL système qui n'existent que sur des Windows récents : ne pas en dépendre.
INTERDITES = {"icuuc.dll", "icuin.dll", "icu.dll"}


def imports(path):
    pe = pefile.PE(path, fast_load=True)
    pe.parse_data_directories(directories=[
        pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"]])
    return [e.dll.decode().lower() for e in getattr(pe, "DIRECTORY_ENTRY_IMPORT", [])]


def main(root):
    erreurs = []
    nb = 0
    for d, _, files in os.walk(root):
        for f in files:
            if f.lower().endswith((".dll", ".pyd")):
                nb += 1
                p = os.path.join(d, f)
                try:
                    bad = INTERDITES.intersection(imports(p))
                except pefile.PEFormatError:
                    continue
                if bad:
                    erreurs.append(f"{os.path.relpath(p, root)} -> {', '.join(sorted(bad))}")
    print(f"{nb} DLL/.pyd analysées")
    if erreurs:
        print("ERREUR : dépendances absentes sur de nombreux PC Windows :")
        print("\n".join("  " + e for e in erreurs))
        print("Vérifier les versions figées dans requirements-build-windows.txt.")
        return 1
    print("OK : aucune dépendance interdite.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
