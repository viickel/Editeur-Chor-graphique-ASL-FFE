# -*- coding: utf-8 -*-
"""
Légende des combattants : une carte colorée par combattant.

Les couleurs sont celles du tableau des actions (mêmes index de palette :
position dans la liste triée par ID), donc la carte « rappelle » la colonne.
"""

from typing import List

from PyQt6.QtWidgets import QGroupBox, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt

from models.combattant import Combattant
from ui.combattant_colors import get_bg, get_header, get_text, badge_style


class FighterLegend(QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Combattants", parent)
        self._layout = QVBoxLayout(self)
        self._layout.setSpacing(6)
        self._layout.setContentsMargins(8, 12, 8, 8)

    def set_combattants(self, combattants: List[Combattant]) -> None:
        # Vider
        while self._layout.count():
            item = self._layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()              # disparaît tout de suite (deleteLater est différé)
                w.setParent(None)
                w.deleteLater()

        if not combattants:
            lbl = QLabel("<i>Aucun combattant.<br>Ajoutez-en dans l'onglet « Combattants ».</i>")
            lbl.setWordWrap(True)
            self._layout.addWidget(lbl)
            return

        color_index = {cid: i for i, cid in enumerate(sorted(c.id for c in combattants))}
        for c in combattants:
            ci = color_index[c.id]
            bg, header, text = get_bg(ci), get_header(ci), get_text(ci)

            card = QFrame()
            card.setStyleSheet(
                f"QFrame {{ background-color: {bg}; border: 2px solid {header};"
                f" border-radius: 8px; }}")
            row = QHBoxLayout(card)
            row.setContentsMargins(8, 4, 8, 4)
            row.setSpacing(6)

            badge = QLabel(f"  ID {c.id}  ")
            badge.setStyleSheet(badge_style(ci))
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            row.addWidget(badge)

            nom = f"{c.prenom} {c.nom}".strip() or "(sans nom)"
            star = " ⭐" if c.capitaine else ""
            lbl = QLabel(f"<b>{nom}</b>{star}")
            lbl.setStyleSheet(f"color: {text}; font-size: 11px; background: transparent; border: none;")
            lbl.setWordWrap(True)
            row.addWidget(lbl, stretch=1)
            self._layout.addWidget(card)
