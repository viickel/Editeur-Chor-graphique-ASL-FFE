#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Éditeur Chorégraphique ASL-FFE - Version 3 (interface à onglets)
Migration VB.NET → Python/PyQt6.

Auteur : Vincent Thivolle
Compatibilité : Windows (exécutable), macOS / Linux (venv via les scripts d'installation)
"""

import sys
import os


# Assure que le dossier du script est dans le path Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt
from ui.main_window import MainWindow

def apply_theme(app):
    """Détecte le thème système et charge le fichier QSS."""
    # On force la détection via le styleHint
    is_dark = app.styleHints().colorScheme() == Qt.ColorScheme.Dark
    
    # On ajoute un print pour déboguer (tu verras ça dans ton terminal)
    theme_file = "dark.qss" if is_dark else "light.qss"
    print(f"Tentative de chargement du thème : {theme_file}")
    
    # Chemin absolu pour être sûr que Python trouve le fichier
    base_path = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_path, theme_file)
    
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
            print("Thème chargé avec succès !")
    else:
        print(f"ERREUR : Fichier {file_path} introuvable.")
        # Fallback forcé
        app.setStyle("Fusion")


def _install_excepthook():
    """
    Affiche les erreurs inattendues dans une boîte de dialogue au lieu de
    fermer brutalement le logiciel (PyQt6 abandonne le processus quand une
    exception Python sort d'un slot non géré).
    """
    import traceback
    from PyQt6.QtWidgets import QMessageBox

    def hook(exc_type, exc, tb):
        detail = "".join(traceback.format_exception(exc_type, exc, tb))
        print(detail, file=sys.stderr)
        try:
            QMessageBox.critical(None, "Erreur inattendue",
                                 f"Une erreur est survenue :\n{exc}\n\n"
                                 "Pensez à enregistrer votre travail.")
        except Exception:
            pass

    sys.excepthook = hook


def main():
    _install_excepthook()
    app = QApplication(sys.argv)
    app.setApplicationName("Éditeur Chorégraphique ASL-FFE")

    # Linux : évite le plantage GTK de « Ouvrir / Enregistrer sous »
    # quand les schémas GSettings de GTK sont absents (ex. NixOS).
    from ui.file_dialogs import configurer_boites_de_dialogue
    configurer_boites_de_dialogue(app)
    
    # Appliquer le thème adaptatif
    apply_theme(app)

    window = MainWindow()

    # Auto-test utilisé par la compilation Windows (GitHub Actions) :
    # vérifie que l'exécutable démarre (DLL Qt présentes), puis quitte.
    if "--selftest" in sys.argv:
        print("SELFTEST OK")
        sys.exit(0)

    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()