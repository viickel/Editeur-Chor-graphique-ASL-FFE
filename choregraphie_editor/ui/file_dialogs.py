# -*- coding: utf-8 -*-
"""
Options des boîtes de dialogue « Ouvrir » / « Enregistrer sous ».

Sous Linux, Qt utilise la boîte de dialogue native GTK. Si les schémas
GSettings de GTK sont introuvables (cas fréquent sous NixOS ou dans un
environnement isolé), GLib ARRÊTE le programme dès l'ouverture :
    GLib-GIO-ERROR: Settings schema 'org.gtk.Settings.FileChooser' is not installed
Cette erreur ne peut pas être interceptée en Python. On vérifie donc au
démarrage que le schéma existe ; sinon on demande à Qt d'utiliser ses
propres boîtes de dialogue pour toute l'application.

Attention : l'option QFileDialog.DontUseNativeDialog ne suffit PAS, car Qt
prépare la boîte GTK dès la construction du QFileDialog (avant que l'option
soit appliquée). Il faut l'attribut global AA_DontUseNativeDialogs.

Variable d'environnement CHORE_DIALOGUES_QT=1 : force la boîte de dialogue Qt.
"""

import os
import sys
from functools import lru_cache

from PyQt6.QtCore import Qt

_SCHEMA = b"org.gtk.Settings.FileChooser"


def _schema_dirs():
    """Dossiers où GLib cherche les schémas compilés (même ordre que GLib)."""
    dirs = []
    if os.environ.get("GSETTINGS_SCHEMA_DIR"):
        dirs += os.environ["GSETTINGS_SCHEMA_DIR"].split(os.pathsep)
    data_home = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    data_dirs = os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share"
    for d in [data_home] + data_dirs.split(os.pathsep):
        if d:
            dirs.append(os.path.join(d, "glib-2.0", "schemas"))
    return dirs


@lru_cache(maxsize=1)
def gtk_file_chooser_disponible() -> bool:
    """True si le schéma GSettings du sélecteur de fichiers GTK est installé."""
    for d in _schema_dirs():
        try:
            with open(os.path.join(d, "gschemas.compiled"), "rb") as f:
                if _SCHEMA in f.read():
                    return True
        except OSError:
            continue
    return False


def configurer_boites_de_dialogue(app) -> bool:
    """
    À appeler juste après la création de QApplication.
    Retourne True si les boîtes de dialogue natives sont désactivées.
    """
    force_qt = os.environ.get("CHORE_DIALOGUES_QT", "") not in ("", "0")
    if force_qt or (sys.platform.startswith("linux") and not gtk_file_chooser_disponible()):
        app.setAttribute(Qt.ApplicationAttribute.AA_DontUseNativeDialogs, True)
        print("Schéma GTK du sélecteur de fichiers absent : "
              "boîtes de dialogue Qt utilisées à la place.")
        return True
    return False
