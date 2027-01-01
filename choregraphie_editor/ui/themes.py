# -*- coding: utf-8 -*-
"""
Thèmes de l'interface : un STYLE (Classique, Material 3, GitHub Primer,
GNOME Adwaita, KDE Breeze) et un MODE (Comme le système, Clair, Sombre).

- « Classique » reprend light.qss / dark.qss (thème historique de l'éditeur).
- Les autres styles sont générés à partir d'une palette (couleurs inspirées
  des systèmes de design correspondants) et d'un modèle commun : tous les
  éléments de l'interface sont couverts de la même façon dans chaque style.

Le choix est mémorisé par le logiciel (QSettings), pas dans les fichiers .chore.
En mode « Comme le système », l'éditeur suit le réglage clair / sombre de
Windows, macOS ou Linux, y compris s'il change pendant que le logiciel est ouvert.
"""
import os

from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtWidgets import QApplication

STYLES = {
    "classique": "Classique",
    "material": "Material 3",
    "primer": "GitHub (Primer)",
    "adwaita": "GNOME (Adwaita)",
    "breeze": "KDE (Breeze)",
}
MODES = {"auto": "Comme le système", "light": "Clair", "dark": "Sombre"}

# ---------------------------------------------------------------------------
# Palettes. Clés :
#   window panel base alt button button_hover button_pressed border text muted
#   disabled_bg disabled_text header header_text accent accent_hover title
#   selection selection_text menubar status tab tab_selected scroll
#   success_* / danger_* / secondary_* (bg, border, text, hover)
#   radius (px), dark (bool)
# ---------------------------------------------------------------------------
PALETTES = {
    # Material 3 — schéma généré depuis une couleur source bleue (proche du bleu « laser »)
    ("material", "light"): dict(
        window="#fdfcff", panel="#f3f4f9", base="#ffffff", alt="#f7f8fc", button="#f3f4f9",
        button_hover="#e3e8f1", button_pressed="#d1e4ff", border="#c3c7cf", text="#1a1c1e",
        muted="#43474e", disabled_bg="#eceef3", disabled_text="#9a9ea6", header="#e7ebf2",
        header_text="#43474e", accent="#0061a4", accent_hover="#004a7f", title="#0061a4",
        selection="#d1e4ff", selection_text="#001d36", menubar="#f3f4f9", status="#f3f4f9",
        tab="#e7ebf2", tab_selected="#fdfcff", scroll="#c3c7cf",
        success_bg="#c7efa9", success_border="#386a20", success_text="#0c2000", success_hover="#b5e394",
        danger_bg="#ffdad6", danger_border="#ba1a1a", danger_text="#410002", danger_hover="#ffc8c2",
        secondary_bg="#dfe3eb", secondary_border="#73777f", secondary_text="#1a1c1e", secondary_hover="#d2d7e0",
        radius=10, dark=False),
    ("material", "dark"): dict(
        window="#1a1c1e", panel="#1e2125", base="#121416", alt="#1a1c1e", button="#282a2f",
        button_hover="#33363b", button_pressed="#00497d", border="#43474e", text="#e2e2e6",
        muted="#c3c7cf", disabled_bg="#232529", disabled_text="#6b6f76", header="#232629",
        header_text="#c3c7cf", accent="#9ecaff", accent_hover="#d1e4ff", title="#9ecaff",
        selection="#00497d", selection_text="#d1e4ff", menubar="#1e2125", status="#1e2125",
        tab="#232629", tab_selected="#1a1c1e", scroll="#43474e",
        success_bg="#1f4f0b", success_border="#acd38f", success_text="#c7efa9", success_hover="#2a5f16",
        danger_bg="#93000a", danger_border="#ffb4ab", danger_text="#ffdad6", danger_hover="#a8101a",
        secondary_bg="#3b4048", secondary_border="#8d9199", secondary_text="#e2e2e6", secondary_hover="#474c55",
        radius=10, dark=True),

    # GitHub Primer
    ("primer", "light"): dict(
        window="#ffffff", panel="#f6f8fa", base="#ffffff", alt="#f6f8fa", button="#f6f8fa",
        button_hover="#eaeef2", button_pressed="#ddf4ff", border="#d0d7de", text="#1f2328",
        muted="#656d76", disabled_bg="#f6f8fa", disabled_text="#8c959f", header="#f6f8fa",
        header_text="#1f2328", accent="#0969da", accent_hover="#0550ae", title="#1f2328",
        selection="#ddf4ff", selection_text="#0a3069", menubar="#f6f8fa", status="#f6f8fa",
        tab="#f6f8fa", tab_selected="#ffffff", scroll="#d0d7de",
        success_bg="#1f883d", success_border="#1a7f37", success_text="#ffffff", success_hover="#1a7f37",
        danger_bg="#f6f8fa", danger_border="#cf222e", danger_text="#cf222e", danger_hover="#ffebe9",
        secondary_bg="#f6f8fa", secondary_border="#d0d7de", secondary_text="#1f2328", secondary_hover="#eaeef2",
        radius=6, dark=False),
    ("primer", "dark"): dict(
        window="#0d1117", panel="#161b22", base="#0d1117", alt="#161b22", button="#21262d",
        button_hover="#30363d", button_pressed="#1f6feb", border="#30363d", text="#e6edf3",
        muted="#7d8590", disabled_bg="#161b22", disabled_text="#484f58", header="#161b22",
        header_text="#e6edf3", accent="#2f81f7", accent_hover="#58a6ff", title="#e6edf3",
        selection="#1f3a5f", selection_text="#e6edf3", menubar="#010409", status="#010409",
        tab="#161b22", tab_selected="#0d1117", scroll="#30363d",
        success_bg="#238636", success_border="#2ea043", success_text="#ffffff", success_hover="#2ea043",
        danger_bg="#21262d", danger_border="#f85149", danger_text="#f85149", danger_hover="#3d1a1c",
        secondary_bg="#21262d", secondary_border="#30363d", secondary_text="#c9d1d9", secondary_hover="#30363d",
        radius=6, dark=True),

    # GNOME Adwaita (libadwaita)
    ("adwaita", "light"): dict(
        window="#fafafa", panel="#ffffff", base="#ffffff", alt="#f6f6f6", button="#ebebeb",
        button_hover="#e0e0e0", button_pressed="#d4d4d4", border="#d6d6d6", text="#1e1e1e",
        muted="#6e6e6e", disabled_bg="#f0f0f0", disabled_text="#a8a8a8", header="#ebebeb",
        header_text="#3d3d3d", accent="#3584e4", accent_hover="#1c71d8", title="#1e1e1e",
        selection="#c0d9f7", selection_text="#1e1e1e", menubar="#ebebeb", status="#ebebeb",
        tab="#ebebeb", tab_selected="#fafafa", scroll="#c0c0c0",
        success_bg="#26a269", success_border="#26a269", success_text="#ffffff", success_hover="#2ec27e",
        danger_bg="#e01b24", danger_border="#e01b24", danger_text="#ffffff", danger_hover="#c01c28",
        secondary_bg="#ebebeb", secondary_border="#d6d6d6", secondary_text="#1e1e1e", secondary_hover="#e0e0e0",
        radius=6, dark=False),
    ("adwaita", "dark"): dict(
        window="#242424", panel="#303030", base="#1e1e1e", alt="#262626", button="#3a3a3a",
        button_hover="#454545", button_pressed="#505050", border="#454545", text="#ffffff",
        muted="#9a9a9a", disabled_bg="#2c2c2c", disabled_text="#6a6a6a", header="#303030",
        header_text="#dedede", accent="#78aeed", accent_hover="#99c1f1", title="#ffffff",
        selection="#2a4a73", selection_text="#ffffff", menubar="#303030", status="#303030",
        tab="#303030", tab_selected="#242424", scroll="#5a5a5a",
        success_bg="#26a269", success_border="#26a269", success_text="#ffffff", success_hover="#2ec27e",
        danger_bg="#c01c28", danger_border="#c01c28", danger_text="#ffffff", danger_hover="#e01b24",
        secondary_bg="#3a3a3a", secondary_border="#454545", secondary_text="#ffffff", secondary_hover="#454545",
        radius=6, dark=True),

    # KDE Breeze / Breeze Dark
    ("breeze", "light"): dict(
        window="#eff0f1", panel="#eff0f1", base="#fcfcfc", alt="#f4f5f6", button="#fcfcfc",
        button_hover="#e3f2fa", button_pressed="#cfe9f7", border="#bcc0c4", text="#232629",
        muted="#707d8a", disabled_bg="#e5e6e7", disabled_text="#a0a5aa", header="#e3e5e7",
        header_text="#232629", accent="#3daee9", accent_hover="#2a90c6", title="#232629",
        selection="#3daee9", selection_text="#fcfcfc", menubar="#eff0f1", status="#eff0f1",
        tab="#e3e5e7", tab_selected="#eff0f1", scroll="#bcc0c4",
        success_bg="#d6f0df", success_border="#27ae60", success_text="#1c6e3d", success_hover="#c3e8d0",
        danger_bg="#f8dadd", danger_border="#da4453", danger_text="#a8212f", danger_hover="#f3c7cc",
        secondary_bg="#e3e5e7", secondary_border="#bcc0c4", secondary_text="#232629", secondary_hover="#d8dbde",
        radius=3, dark=False),
    ("breeze", "dark"): dict(
        window="#31363b", panel="#2a2e32", base="#232629", alt="#2a2e32", button="#31363b",
        button_hover="#334e5e", button_pressed="#1e5f82", border="#4d5357", text="#eff0f1",
        muted="#a1a9b1", disabled_bg="#2e3338", disabled_text="#6e757b", header="#2a2e32",
        header_text="#eff0f1", accent="#3daee9", accent_hover="#6cc4f0", title="#eff0f1",
        selection="#3daee9", selection_text="#fcfcfc", menubar="#2a2e32", status="#2a2e32",
        tab="#2a2e32", tab_selected="#31363b", scroll="#4d5357",
        success_bg="#1d4a30", success_border="#27ae60", success_text="#eff0f1", success_hover="#235a3a",
        danger_bg="#5a1f26", danger_border="#da4453", danger_text="#eff0f1", danger_hover="#6d262e",
        secondary_bg="#3b4045", secondary_border="#4d5357", secondary_text="#eff0f1", secondary_hover="#454b51",
        radius=3, dark=True),
}

TEMPLATE = """
QMainWindow, QDialog, QWidget {{ background-color: {window}; color: {text}; }}
QGroupBox {{
    font-weight: bold; border: 1px solid {border}; border-radius: {radius}px;
    margin-top: 14px; padding-top: 10px; background-color: {panel}; color: {text};
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 5px; color: {title}; }}

QPushButton {{
    background-color: {button}; color: {text}; border: 1px solid {border};
    border-radius: {radius}px; padding: 6px 14px; font-size: 12px;
}}
QPushButton:hover {{ background-color: {button_hover}; border-color: {accent}; }}
QPushButton:pressed {{ background-color: {button_pressed}; }}
QPushButton:focus {{ border-color: {accent}; }}
QPushButton:disabled {{ background-color: {disabled_bg}; color: {disabled_text}; border-color: {border}; }}
QPushButton[success="true"] {{ background-color: {success_bg}; border-color: {success_border}; color: {success_text}; }}
QPushButton[success="true"]:hover {{ background-color: {success_hover}; }}
QPushButton[danger="true"] {{ background-color: {danger_bg}; border-color: {danger_border}; color: {danger_text}; }}
QPushButton[danger="true"]:hover {{ background-color: {danger_hover}; }}
QPushButton[secondary="true"] {{ background-color: {secondary_bg}; border-color: {secondary_border}; color: {secondary_text}; }}
QPushButton[secondary="true"]:hover {{ background-color: {secondary_hover}; }}
QToolButton {{
    background-color: {button}; color: {text}; border: 1px solid {border};
    border-radius: {radius}px; padding: 3px 8px;
}}
QToolButton:hover {{ background-color: {button_hover}; border-color: {accent}; }}

QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QTimeEdit {{
    background-color: {base}; border: 1px solid {border}; color: {text}; padding: 4px;
    border-radius: {radius_small}px; selection-background-color: {selection}; selection-color: {selection_text};
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QTimeEdit:focus {{ border: 1px solid {accent}; }}
QLineEdit:read-only {{ background-color: {disabled_bg}; color: {muted}; }}

QComboBox {{
    background-color: {button}; border: 1px solid {border}; color: {text};
    padding: 4px 8px; border-radius: {radius_small}px;
}}
QComboBox:hover {{ border-color: {accent}; }}
QComboBox::drop-down {{ border: none; width: 20px; }}
QComboBox QAbstractItemView {{
    background-color: {base}; color: {text}; border: 1px solid {border};
    selection-background-color: {selection}; selection-color: {selection_text};
}}

QTableWidget {{
    background-color: {base}; alternate-background-color: {alt}; border: 1px solid {border};
    gridline-color: {border}; color: {text};
}}
QTableWidget::item {{ color: {text}; }}
QTableWidget::item:selected {{ background-color: {table_selection}; color: {text}; }}
QHeaderView::section {{
    background-color: {header}; color: {header_text}; padding: 4px;
    border: none; border-right: 1px solid {border}; border-bottom: 1px solid {border}; font-weight: bold;
}}
QHeaderView::section:vertical {{ color: {muted}; }}
QTableCornerButton::section {{ background-color: {header}; border: none; }}

QListWidget {{
    background-color: {base}; border: 1px solid {border}; color: {text};
    alternate-background-color: {alt}; border-radius: {radius_small}px;
}}
QListWidget::item {{ padding: 2px 4px; }}
QListWidget::item:selected {{ background-color: {selection}; color: {selection_text}; }}
QListWidget::item:hover {{ background-color: {button_hover}; }}

QSplitter::handle {{ background-color: {border}; }}
QScrollBar:vertical, QScrollBar:horizontal {{ background-color: {window}; border: none; width: 10px; height: 10px; }}
QScrollBar::handle:vertical, QScrollBar::handle:horizontal {{ background-color: {scroll}; border-radius: 5px; min-height: 20px; min-width: 20px; }}
QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover {{ background-color: {accent}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ background: none; border: none; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}

QMenuBar {{ background-color: {menubar}; color: {text}; border-bottom: 1px solid {border}; }}
QMenuBar::item {{ background: transparent; padding: 4px 10px; }}
QMenuBar::item:selected {{ background-color: {button_hover}; border-radius: {radius_small}px; }}
QMenu {{ background-color: {base}; color: {text}; border: 1px solid {border}; padding: 4px; }}
QMenu::item {{ padding: 5px 22px 5px 22px; border-radius: {radius_small}px; }}
QMenu::item:selected {{ background-color: {selection}; color: {selection_text}; }}
QMenu::item:disabled {{ color: {disabled_text}; }}
QMenu::separator {{ height: 1px; background: {border}; margin: 4px 8px; }}

QStatusBar {{ background-color: {status}; color: {muted}; border-top: 1px solid {border}; }}

QTabWidget::pane {{ border: 1px solid {border}; border-radius: {radius_small}px; top: -1px; }}
QTabBar::tab {{
    background-color: {tab}; color: {muted}; padding: 6px 14px; border: 1px solid {border};
    border-bottom: none; border-top-left-radius: {radius_small}px; border-top-right-radius: {radius_small}px;
    margin-right: 2px;
}}
QTabBar::tab:selected {{ background-color: {tab_selected}; color: {text}; font-weight: bold; border-bottom: 2px solid {accent}; }}
QTabBar::tab:hover:!selected {{ background-color: {button_hover}; color: {text}; }}

QCheckBox, QRadioButton {{ color: {text}; background: transparent; spacing: 6px; }}
QFrame {{ background-color: transparent; }}
QLabel {{ color: {text}; background-color: transparent; }}
QToolTip {{ background-color: {base}; color: {text}; border: 1px solid {border}; padding: 4px; }}
QMessageBox {{ background-color: {window}; color: {text}; }}
QDialogButtonBox QPushButton {{ min-width: 80px; }}
"""

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_current = {"style": "classique", "mode": "light"}   # ce qui est réellement appliqué


def _settings() -> QSettings:
    return QSettings("ASL-FFE", "EditeurChore")


def saved_choice() -> tuple:
    """(style, mode) mémorisés. Mode « auto » = comme le système."""
    s = _settings()
    style = s.value("theme_style", "classique", type=str)
    mode = s.value("theme_mode", "auto", type=str)
    return (style if style in STYLES else "classique", mode if mode in MODES else "auto")


def _system_is_dark(app) -> bool:
    try:
        return app.styleHints().colorScheme() == Qt.ColorScheme.Dark
    except AttributeError:          # Qt trop ancien : pas de détection
        return False


def resolve_mode(mode: str, app=None) -> str:
    if mode == "auto":
        app = app or QApplication.instance()
        return "dark" if app is not None and _system_is_dark(app) else "light"
    return mode if mode in ("light", "dark") else "light"


def _hex_rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r}, {g}, {b}, {alpha})"


def build_qss(style: str, mode: str) -> str:
    """Feuille de style d'un couple (style, mode clair / sombre)."""
    if style == "classique":
        path = os.path.join(_BASE_DIR, "dark.qss" if mode == "dark" else "light.qss")
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    p = dict(PALETTES[(style, mode)])
    p["radius_small"] = max(2, min(p["radius"], 6))
    # Sélection dans le tableau : semi-transparente pour laisser voir la couleur du combattant
    p["table_selection"] = _hex_rgba(p["accent"], 0.35 if p["dark"] else 0.30)
    return TEMPLATE.format(**p)


def apply(app, style: str = None, mode: str = None, save: bool = False) -> tuple:
    """Applique un thème. Sans argument : le choix mémorisé. Retourne (style, mode appliqué)."""
    saved_style, saved_mode = saved_choice()
    style = style or saved_style
    mode = mode or saved_mode
    if save:
        s = _settings()
        s.setValue("theme_style", style)
        s.setValue("theme_mode", mode)
    real_mode = resolve_mode(mode, app)
    try:
        app.setStyleSheet(build_qss(style, real_mode))
    except (OSError, KeyError) as e:
        print(f"Thème indisponible ({e}) : style par défaut.")
        app.setStyleSheet("")
        app.setStyle("Fusion")
    _current.update(style=style, mode=real_mode)
    return style, real_mode


def current() -> tuple:
    return _current["style"], _current["mode"]


def is_dark() -> bool:
    return _current["mode"] == "dark"


def surface() -> str:
    """Fond du tableau du thème actif (sert à teinter les cases des combattants en mode sombre)."""
    style, mode = current()
    if style == "classique":
        return "#1c1d1f" if mode == "dark" else "#ffffff"
    return PALETTES[(style, mode)]["base"]


def markdown_colors() -> dict:
    """Couleurs de la coloration Markdown (champ Information) pour le thème actif."""
    style, mode = current()
    if style == "classique":
        from ui.markdown_editor import default_colors
        return default_colors(mode == "dark")
    p = PALETTES[(style, mode)]
    return {"muted": p["muted"], "heading": p["text"], "accent": p["accent"],
            "code": "#e0a45c" if p["dark"] else "#b3541e"}


def popup_colors() -> tuple:
    """(fond, texte) des listes déroulantes ouvertes depuis le tableau."""
    style, mode = current()
    if style == "classique":
        return ("#2d2e31", "#e3e3e3") if mode == "dark" else ("#ffffff", "#222222")
    p = PALETTES[(style, mode)]
    return p["base"], p["text"]
