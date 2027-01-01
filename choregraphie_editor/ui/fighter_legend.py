# -*- coding: utf-8 -*-
"""
Légende des combattants : une carte colorée par combattant, qui sert aussi de filtre.

  - clic sur une carte        : n'afficher que ce combattant dans le tableau
                                (re-clic : tout le monde) ;
  - Ctrl+clic                 : ajouter / retirer ce combattant de l'affichage ;
  - bouton « Colonnes »       : choisir les colonnes affichées pour CE combattant
                                (ex. seulement Main D + Zone MD + Déplacement) ;
  - Alt+1 … Alt+9             : équivalent du clic sur la 1re … 9e carte.

Les couleurs sont celles du tableau des actions (même index de palette).
"""

from typing import Dict, List, Set, Tuple

from PyQt6.QtWidgets import (
    QGroupBox, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QToolButton, QMenu,
    QGraphicsOpacityEffect,
)
from PyQt6.QtCore import Qt, pyqtSignal

from models.combattant import Combattant
from ui.combattant_colors import get_bg, get_header, get_text, badge_style, color_keys


class _FighterCard(QFrame):
    clicked = pyqtSignal(int, bool)          # (id, ajout avec Ctrl)

    def __init__(self, combattant: Combattant, ci, position: int, parent=None):
        super().__init__(parent)
        self.cid = combattant.id
        self._ci = ci
        self.setObjectName("fighterCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        shortcut = f" (Alt+{position})" if position <= 9 else ""
        self.setToolTip(
            f"Clic : n'afficher que ce combattant{shortcut} — re-clic : tout le monde\n"
            "Ctrl+clic : ajouter / retirer ce combattant de l'affichage")

        row = QHBoxLayout(self)
        row.setContentsMargins(8, 4, 4, 4)
        row.setSpacing(6)
        badge = QLabel(f"  ID {combattant.id}  ")
        badge.setStyleSheet(badge_style(ci))
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(badge)

        text_box = QVBoxLayout()
        text_box.setSpacing(0)
        nom = f"{combattant.prenom} {combattant.nom}".strip() or "(sans nom)"
        cap = " (capitaine)" if combattant.capitaine else ""
        self.lbl_name = QLabel(f"<b>{nom}</b>{cap}")
        self.lbl_name.setWordWrap(True)
        self.lbl_info = QLabel("")
        for lbl in (self.lbl_name, self.lbl_info):
            lbl.setStyleSheet(f"color: {get_text(ci)}; font-size: 11px; background: transparent; border: none;")
            lbl.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        text_box.addWidget(self.lbl_name)
        text_box.addWidget(self.lbl_info)
        row.addLayout(text_box, stretch=1)

        self.btn_columns = QToolButton()
        self.btn_columns.setText("Colonnes")
        self.btn_columns.setToolTip("Colonnes affichées pour ce combattant")
        self.btn_columns.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.btn_columns.setMenu(QMenu(self.btn_columns))
        row.addWidget(self.btn_columns)
        self.set_state(active=False, dimmed=False)

    def set_state(self, active: bool, dimmed: bool) -> None:
        bg, header = get_bg(self._ci), get_header(self._ci)
        width = 3 if active else 1
        self.setStyleSheet(
            f"QFrame#fighterCard {{ background-color: {bg}; border: {width}px solid {header};"
            f" border-radius: 8px; }}")
        if dimmed:
            effect = QGraphicsOpacityEffect(self)
            effect.setOpacity(0.45)
            self.setGraphicsEffect(effect)
        else:
            self.setGraphicsEffect(None)

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            additive = bool(e.modifiers() & Qt.KeyboardModifier.ControlModifier)
            self.clicked.emit(self.cid, additive)
            e.accept()
            return
        super().mousePressEvent(e)


class FighterLegend(QGroupBox):
    fighter_clicked = pyqtSignal(int, bool)          # (id, Ctrl enfoncé)
    field_toggled = pyqtSignal(int, str, bool)       # (id, champ, visible)
    fields_set = pyqtSignal(int, object)             # (id, ensemble de champs)

    def __init__(self, parent=None):
        super().__init__("Combattants", parent)
        self._layout = QVBoxLayout(self)
        self._layout.setSpacing(6)
        self._layout.setContentsMargins(8, 12, 8, 8)
        self._cards: List[_FighterCard] = []

    def card_ids(self) -> List[int]:
        """IDs des combattants dans l'ordre d'affichage (pour Alt+1 … Alt+9)."""
        return [c.cid for c in self._cards]

    def set_combattants(self, combattants: List[Combattant]) -> None:
        while self._layout.count():
            item = self._layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        self._cards = []

        if not combattants:
            lbl = QLabel("<i>Aucun combattant.<br>Ajoutez-en dans l'onglet « Combattants ».</i>")
            lbl.setWordWrap(True)
            self._layout.addWidget(lbl)
            return

        hint = QLabel("<small><i>Clic sur une carte : n'afficher que ce combattant. "
                      "Ctrl+clic : en ajouter un autre.</i></small>")
        hint.setWordWrap(True)
        self._layout.addWidget(hint)
        color_index = color_keys(combattants)
        for pos, c in enumerate(combattants, start=1):
            card = _FighterCard(c, color_index[c.id], pos)
            card.clicked.connect(self.fighter_clicked.emit)
            card.setMinimumHeight(card.sizeHint().height())   # pas de carte écrasée
            self._cards.append(card)
            self._layout.addWidget(card)

    def update_state(self, visible: Set[int], fields_by: Dict[int, Set[str]],
                     available: List[Tuple[str, str]]) -> None:
        """Met à jour l'aspect des cartes et leurs menus « Colonnes »."""
        avail = [f for f, _ in available]
        for card in self._cards:
            active = card.cid in visible
            card.set_state(active=active, dimmed=bool(visible) and not active)
            fields = fields_by.get(card.cid, set())
            shown = [f for f in avail if f in fields]
            card.lbl_info.setText("" if len(shown) == len(avail)
                                  else f"Colonnes : {len(shown)}/{len(avail)}")
            menu = card.btn_columns.menu()
            menu.clear()
            for field, label in available:
                act = menu.addAction(label)
                act.setCheckable(True)
                act.setChecked(field in fields)
                act.toggled.connect(lambda on, cid=card.cid, f=field: self.field_toggled.emit(cid, f, on))
            menu.addSeparator()
            menu.addAction("Toutes les colonnes").triggered.connect(
                lambda _=False, cid=card.cid: self.fields_set.emit(cid, set(avail)))
            menu.addAction("Seulement main droite + déplacement").triggered.connect(
                lambda _=False, cid=card.cid: self.fields_set.emit(
                    cid, {"main_droite", "zone_main_droite", "cible_main_droite_id",
                          "deplacement", "commentaire"} & set(avail)))
