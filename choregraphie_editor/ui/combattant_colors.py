# -*- coding: utf-8 -*-
"""
Palette de couleurs des combattants — partagée entre actions_table.py et pdf_exporter.py.

Chaque combattant se voit attribuer une couleur unique et cohérente
dans toute l'application : tableau d'édition, légende, et export PDF.

Deux variantes de chaque couleur sont définies :
  - "light"  : tons pastels clairs pour le thème clair
  - "dark"   : tons sombres saturés pour le thème sombre
                (texte toujours blanc sur ces fonds)

Le module détecte automatiquement le thème actif via l'application Qt.
"""

import re

from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt


# ---------------------------------------------------------------------------
# Palette principale — 8 teintes distinctes
#
# light_bg     : fond pastel léger (thème clair)
# light_header : couleur soutenue pour en-tête et badge (thème clair)
# light_text   : texte foncé sur fond pastel (thème clair)
# dark_bg      : fond sombre saturé (thème sombre)
# dark_header  : couleur vive pour en-tête et badge (thème sombre)
# dark_text    : toujours blanc sur fond sombre
# pdf_bg       : fond pour le PDF (toujours clair, le PDF est imprimé)
# pdf_header   : en-tête groupe dans le PDF
# ---------------------------------------------------------------------------
PALETTE = [
    {
        "name":         "Bleu",
        "light_bg":     "#DCE5F7",  # pastel bleu
        "light_header": "#1F4FA3",  # bleu roi (plus foncé que le cyan)
        "light_text":   "#142F66",  # bleu très foncé
        "dark_bg":      "#101d38",  # bleu nuit profond
        "dark_header":  "#5b8def",  # bleu vif
        "dark_text":    "#ffffff",
        "pdf_bg":       "#DCE5F7",
        "pdf_header":   "#1F4FA3",
        "pdf_text":     "#142F66",
    },
    {
        "name":         "Vert",
        "light_bg":     "#D5F5E3",
        "light_header": "#1E8449",
        "light_text":   "#145A32",
        "dark_bg":      "#0d2e1a",
        "dark_header":  "#27ae60",
        "dark_text":    "#ffffff",
        "pdf_bg":       "#D5F5E3",
        "pdf_header":   "#1E8449",
        "pdf_text":     "#145A32",
    },
    {
        "name":         "Rouge",
        "light_bg":     "#FDEDEC",
        "light_header": "#CB4335",
        "light_text":   "#7B241C",
        "dark_bg":      "#2e0d0d",
        "dark_header":  "#e74c3c",
        "dark_text":    "#ffffff",
        "pdf_bg":       "#FDEDEC",
        "pdf_header":   "#CB4335",
        "pdf_text":     "#7B241C",
    },
    {
        "name":         "Jaune",
        "light_bg":     "#FEF9E7",
        "light_header": "#B7950B",
        "light_text":   "#7D6608",
        "dark_bg":      "#2e2600",
        "dark_header":  "#d4ac0d",
        "dark_text":    "#ffffff",
        "pdf_bg":       "#FEF9E7",
        "pdf_header":   "#B7950B",
        "pdf_text":     "#7D6608",
    },
    {
        "name":         "Violet",
        "light_bg":     "#F4ECF7",
        "light_header": "#7D3C98",
        "light_text":   "#4A235A",
        "dark_bg":      "#1e0d2e",
        "dark_header":  "#9b59b6",
        "dark_text":    "#ffffff",
        "pdf_bg":       "#F4ECF7",
        "pdf_header":   "#7D3C98",
        "pdf_text":     "#4A235A",
    },
    {
        "name":         "Orange",
        "light_bg":     "#FDEBD0",
        "light_header": "#CA6F1E",
        "light_text":   "#784212",
        "dark_bg":      "#2e1800",
        "dark_header":  "#e67e22",
        "dark_text":    "#ffffff",
        "pdf_bg":       "#FDEBD0",
        "pdf_header":   "#CA6F1E",
        "pdf_text":     "#784212",
    },
    {
        "name":         "Cyan",
        "light_bg":     "#DDF6FC",  # pastel cyan (bien distinct du vert)
        "light_header": "#0095B8",  # cyan franc
        "light_text":   "#00566B",
        "dark_bg":      "#00262e",
        "dark_header":  "#22d3ee",  # cyan lumineux
        "dark_text":    "#ffffff",
        "pdf_bg":       "#DDF6FC",
        "pdf_header":   "#0095B8",
        "pdf_text":     "#00566B",
    },
    {
        "name":         "Gris",
        "light_bg":     "#F2F3F4",
        "light_header": "#616A6B",
        "light_text":   "#2C3E50",
        "dark_bg":      "#1a1f20",
        "dark_header":  "#95a5a6",
        "dark_text":    "#ffffff",
        "pdf_bg":       "#F2F3F4",
        "pdf_header":   "#616A6B",
        "pdf_text":     "#2C3E50",
    },
]


def _is_dark_theme() -> bool:
    """Le thème appliqué est-il en mode sombre ? Voir ui/themes.py."""
    from ui import themes
    return themes.is_dark()


def get_popup_colors() -> tuple:
    """
    (fond, texte) de la liste déroulante qui s'ouvre sous une cellule du tableau.

    Doit suivre le thème : Qt dessine ces éléments avec la couleur de texte
    de la cellule (blanche en thème sombre). Un fond toujours blanc donnait
    donc un texte blanc sur fond blanc en thème sombre.
    """
    from ui import themes
    return themes.popup_colors()


# ---------------------------------------------------------------------------
# Couleurs personnalisées (V3)
#
# Une « clé de couleur » est soit un entier (index dans PALETTE : couleur
# automatique), soit une chaîne « #RRGGBB » (couleur choisie par l'utilisateur
# pour un combattant). Toutes les fonctions get_* acceptent l'une ou l'autre.
# ---------------------------------------------------------------------------
_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
_derived_cache: dict = {}


def is_valid_color(value) -> bool:
    return isinstance(value, str) and bool(_HEX_RE.match(value))


def color_keys(combattants) -> dict:
    """
    ID combattant → clé de couleur.
    Couleur personnalisée si définie, sinon index de palette (combattants triés
    par ID, comme avant : les couleurs automatiques ne changent pas).
    """
    combattants = list(combattants)
    index = {cid: i for i, cid in enumerate(sorted(c.id for c in combattants))}
    keys = {}
    for c in combattants:
        couleur = getattr(c, "couleur", "")
        keys[c.id] = couleur.upper() if is_valid_color(couleur) else index[c.id]
    return keys


def preset_colors() -> list:
    """(nom, couleur principale) des teintes prédéfinies, pour le choix rapide."""
    return [(p["name"], p["light_header"]) for p in PALETTE]


def _rgb(hex_color: str) -> tuple:
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(rgb) -> str:
    return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, round(v))) for v in rgb))


def _mix(rgb, other, t: float) -> tuple:
    return tuple(a + (b - a) * t for a, b in zip(rgb, other))


def luminance(hex_color: str) -> float:
    """Luminance relative (0 = noir, 1 = blanc), formule WCAG."""
    def lin(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(v) for v in _rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


# Anciennes valeurs des teintes prédéfinies (projets enregistrés avant leur changement)
_LEGACY_PRESETS = {"#2E86C1": "Bleu", "#117A65": "Cyan"}


def _derive(base_hex: str) -> dict:
    """Construit les variantes clair / sombre / PDF à partir d'une couleur choisie."""
    legacy = _LEGACY_PRESETS.get(base_hex.upper())
    if legacy:
        return next(p for p in PALETTE if p["name"] == legacy)
    for p in PALETTE:                                  # teinte prédéfinie : valeurs soignées
        if p["light_header"].upper() == base_hex.upper():
            return p
    base = _rgb(base_hex)
    black, white = (0, 0, 0), (255, 255, 255)

    header = base                                       # assez foncé pour un badge texte blanc
    while luminance(_hex(header)) > 0.30:
        header = _mix(header, black, 0.15)
    text = _mix(base, black, 0.55)                      # texte foncé lisible sur fond pastel
    while luminance(_hex(text)) > 0.08:
        text = _mix(text, black, 0.2)
    dark_header = base                                  # assez vif pour ressortir sur fond sombre
    while luminance(_hex(dark_header)) < 0.15:
        dark_header = _mix(dark_header, white, 0.2)
    light_bg = _hex(_mix(base, white, 0.80))
    return {
        "name":         "Personnalisée",
        "light_bg":     light_bg,
        "light_header": _hex(header),
        "light_text":   _hex(text),
        "dark_bg":      _hex(_mix(base, black, 0.78)),
        "dark_header":  _hex(dark_header),
        "dark_text":    "#ffffff",
        "pdf_bg":       light_bg,
        "pdf_header":   _hex(header),
        "pdf_text":     _hex(text),
    }


def get_palette(key) -> dict:
    """
    Toutes les variantes de couleur pour une clé (index de palette ou « #RRGGBB »).
    Un index tourne en boucle s'il y a plus de 8 combattants.
    """
    if isinstance(key, str) and is_valid_color(key):
        if key not in _derived_cache:
            _derived_cache[key] = _derive(key)
        return _derived_cache[key]
    return PALETTE[(key if isinstance(key, int) else 0) % len(PALETTE)]


def get_bg(key) -> str:
    """
    Couleur de fond adaptée au thème actif.
    Clair : pastel. Sombre : une touche de la couleur du combattant sur le fond
    du thème (gris, bleu nuit GitHub...), pour rester discret et cohérent.
    """
    p = get_palette(key)
    if not _is_dark_theme():
        return p["light_bg"]
    from ui import themes
    return _hex(_mix(_rgb(themes.surface()), _rgb(p["dark_header"]), 0.20))


def get_header(key) -> str:
    """Couleur d'en-tête / badge adaptée au thème actif."""
    p = get_palette(key)
    return p["dark_header"] if _is_dark_theme() else p["light_header"]


def get_text(key) -> str:
    """Couleur de texte adaptée au thème actif (blanc en thème sombre)."""
    p = get_palette(key)
    return p["dark_text"] if _is_dark_theme() else p["light_text"]


def get_pdf_colors(key) -> dict:
    """Couleurs du PDF (toujours la variante claire : le PDF est imprimé)."""
    p = get_palette(key)
    return {"name": p["name"], "bg": p["pdf_bg"], "header": p["pdf_header"], "text": p["pdf_text"]}


def qt_bg(key) -> QColor:
    return QColor(get_bg(key))


def qt_header(key) -> QColor:
    return QColor(get_header(key))


def qt_text(key) -> QColor:
    return QColor(get_text(key))


def badge_style(index) -> str:
    """
    Retourne un stylesheet Qt pour un badge coloré (étiquette ID combattant).
    Toujours fond coloré + texte blanc pour garantir la lisibilité
    en thème clair ET sombre.
    """
    header = get_header(index)
    fg = "#000000" if luminance(header) > 0.45 else "white"
    return (
        f"background-color: {header}; "
        f"color: {fg}; "
        f"border-radius: 8px; "
        f"padding: 2px 8px; "
        f"font-weight: bold; "
        f"font-size: 11px;"
    )
