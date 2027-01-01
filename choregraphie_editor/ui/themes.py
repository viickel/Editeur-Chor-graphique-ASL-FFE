# -*- coding: utf-8 -*-
"""
Thèmes de l'interface : Comme le système, Clair, Sombre (gris), Tokyo Night.

Le choix est mémorisé par le logiciel (QSettings), pas dans les fichiers .chore.
« Comme le système » suit le mode clair / sombre de Windows, macOS ou Linux,
y compris s'il change pendant que le logiciel est ouvert.
"""
import os

from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtWidgets import QApplication

# clé → (libellé du menu, fichier QSS, thème sombre ?)
THEMES = {
    "auto":  ("Comme le système", None, None),
    "light": ("Clair", "light.qss", False),
    "dark":  ("Sombre (gris)", "dark.qss", True),
    "tokyo": ("Tokyo Night", "tokyo_night.qss", True),
}
# Couleurs des listes déroulantes ouvertes depuis le tableau (fond, texte)
POPUP_COLORS = {"light": ("#ffffff", "#222222"), "dark": ("#2d2e31", "#e3e3e3"), "tokyo": ("#24283b", "#c0caf5")}

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_current = "light"          # thème réellement appliqué (jamais « auto »)


def _settings() -> QSettings:
    return QSettings("ASL-FFE", "EditeurChore")


def saved_choice() -> str:
    choice = _settings().value("theme", "auto", type=str)
    return choice if choice in THEMES else "auto"


def _system_is_dark(app) -> bool:
    try:
        return app.styleHints().colorScheme() == Qt.ColorScheme.Dark
    except AttributeError:          # Qt trop ancien : pas de détection
        return False


def resolve(choice: str, app=None) -> str:
    """« auto » → « light » ou « dark » selon le système ; sinon le thème choisi."""
    if choice == "auto":
        app = app or QApplication.instance()
        return "dark" if app is not None and _system_is_dark(app) else "light"
    return choice if choice in THEMES else "light"


def apply(app, choice: str = None, save: bool = False) -> str:
    """Charge la feuille de style du thème. Retourne le thème appliqué."""
    global _current
    choice = choice or saved_choice()
    if save:
        _settings().setValue("theme", choice)
    theme = resolve(choice, app)
    path = os.path.join(_BASE_DIR, THEMES[theme][1])
    try:
        with open(path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except OSError:
        print(f"Thème introuvable : {path}")
        app.setStyleSheet("")
        app.setStyle("Fusion")
    _current = theme
    return theme


def current() -> str:
    return _current


def is_dark() -> bool:
    return bool(THEMES[_current][2])


def popup_colors() -> tuple:
    return POPUP_COLORS.get(_current, POPUP_COLORS["light"])
