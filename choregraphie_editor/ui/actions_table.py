# -*- coding: utf-8 -*-
"""
Widget réutilisable : tableau d'édition des actions des phrases d'armes.

Intégré directement dans l'onglet « Chorégraphie » (plus de fenêtre modale).
Colonnes et couleurs identiques à la V2.

V3 :
  - set_phrases() : affiche une OU PLUSIEURS phrases (sélection multiple dans
                    la liste de gauche). Quand plusieurs phrases sont affichées,
                    une ligne-titre sépare chaque phrase et les actions sont
                    numérotées « phrase.action ».
  - rebuild()     : reconstruit colonnes + listes déroulantes (combattants
                    modifiés ou rechargement du CSV à chaud)
  - signal `modified` : émis à chaque modification des données
"""

from typing import List, Optional, Tuple

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QComboBox, QPushButton, QMessageBox, QLabel, QHeaderView, QAbstractItemView,
)
from PyQt6.QtCore import Qt, pyqtSlot, pyqtSignal
from PyQt6.QtGui import QColor, QBrush, QFont

from models.action import Action
from models.mouvement import Mouvement
from models.combattant import Combattant
from models.phrase_darmes import PhraseDArmes
from models.projet_choregraphique import ProjetChoregraphique
from models.mouvement_options_loader import MouvementOptionsLoader
from ui.combattant_colors import get_bg, get_header, get_text, get_popup_colors


class ActionsTable(QWidget):
    """Barre de boutons (ajouter/supprimer/monter/descendre) + tableau des actions."""

    modified = pyqtSignal()

    def __init__(self, options: MouvementOptionsLoader, parent=None):
        super().__init__(parent)
        self._options = options
        self._projet: Optional[ProjetChoregraphique] = None
        # Phrases affichées (dans l'ordre de la chorégraphie)
        self._phrases: List[PhraseDArmes] = []
        # Une entrée par ligne du tableau : (phrase, action) ; action=None → ligne-titre
        self._rows: List[Tuple[PhraseDArmes, Optional[Action]]] = []
        self._combattants: List[Combattant] = []
        self._color_index: dict = {}
        self._col_defs: list = []
        self._show_cible_cols = False
        self._loading = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        layout.addLayout(self._build_action_buttons())

        self.table = QTableWidget(0, 0)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.verticalHeader().setDefaultSectionSize(34)
        self.table.horizontalHeader().setDefaultSectionSize(110)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setMinimumSectionSize(70)
        self.table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.table, stretch=1)

        self.btn_add_action.clicked.connect(self._on_add_action)
        self.btn_delete_action.clicked.connect(self._on_delete_action)
        self.btn_move_up.clicked.connect(self._on_move_up)
        self.btn_move_down.clicked.connect(self._on_move_down)
        self.table.itemChanged.connect(self._on_item_changed)
        self.table.currentCellChanged.connect(lambda *_: self._update_button_states())
        self._update_button_states()

    # ------------------------------------------------------------------ API
    def set_context(self, projet: ProjetChoregraphique) -> None:
        """Associe le projet (combattants) puis reconstruit le tableau."""
        self._projet = projet
        self.rebuild()

    def set_phrases(self, phrases: List[PhraseDArmes]) -> None:
        """Affiche les actions d'une ou plusieurs phrases (liste vide = tableau vide)."""
        self._phrases = list(phrases)
        self._populate_table()

    def set_phrase(self, phrase: Optional[PhraseDArmes]) -> None:
        """Compatibilité : affiche une seule phrase (None = tableau vide)."""
        self.set_phrases([phrase] if phrase is not None else [])

    def rebuild(self) -> None:
        """Reconstruit colonnes et listes déroulantes (combattants/CSV modifiés)."""
        self._combattants = list(self._projet.liste_combattants) if self._projet else []
        sorted_ids = sorted(c.id for c in self._combattants)
        self._color_index = {cid: i for i, cid in enumerate(sorted_ids)}
        self._build_column_definitions()
        self.table.setColumnCount(len(self._col_defs))
        self.table.setHorizontalHeaderLabels([d["header"] for d in self._col_defs])
        self._populate_table()

    def _ci(self, combattant_id: int) -> int:
        return self._color_index.get(combattant_id, 0)

    def _build_action_buttons(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setSpacing(6)
        self.btn_add_action = QPushButton("＋  Ajouter action")
        self.btn_add_action.setStyleSheet(
            "background-color: #1b5e20; color: white; font-weight: bold;"
            "border-radius: 4px; padding: 5px 12px; border: 1px solid #4caf50;")
        self.btn_delete_action = QPushButton("✕  Supprimer")
        self.btn_delete_action.setStyleSheet(
            "background-color: #7f0000; color: white; font-weight: bold;"
            "border-radius: 4px; padding: 5px 12px; border: 1px solid #ef5350;")
        self.btn_move_up = QPushButton("▲  Monter")
        self.btn_move_down = QPushButton("▼  Descendre")
        for b in (self.btn_add_action, self.btn_delete_action, self.btn_move_up, self.btn_move_down):
            layout.addWidget(b)
        layout.addStretch()
        self.lbl_count = QLabel("0 action(s)")
        self.lbl_count.setStyleSheet("font-style: italic;")
        layout.addWidget(self.lbl_count)
        return layout

    # ------------------------------------------------------------ colonnes
    def _build_column_definitions(self) -> None:
        """
        Construit la liste des colonnes en fonction des combattants.
        Pour les colonnes "cible", le type est 'cible' (traitement spécial).
        """
        self._col_defs = []
        self._show_cible_cols = len(self._combattants) > 2

        mains = self._options.get_mains_avec_vide()
        zones = self._options.get_zones_avec_vide()
        depls = self._options.get_deplacements_avec_vide()

        for c in self._combattants:
            ci = self._ci(c.id)
            short = c.prenom if len(c.prenom) <= 10 else c.prenom[:8] + "."

            # Options de cible : "— Aucune" + un item par combattant
            cible_options = ["— Aucune"] + [
                f"{other.prenom} {other.nom}" for other in self._combattants
            ]

            def col(header, field, col_type, options, _ci=ci):
                return {
                    "header": header,
                    "combattant_id": c.id,
                    "field": field,
                    "type": col_type,
                    "options": options,
                    "color_index": _ci,
                }

            self._col_defs.append(col(f"Main D\n{short}",      "main_droite",          "combo", mains))
            self._col_defs.append(col(f"Zone MD\n{short}",     "zone_main_droite",     "combo", zones))
            if self._show_cible_cols:
                self._col_defs.append(col(f"🎯 Cible MD\n{short}", "cible_main_droite_id", "cible", cible_options))
            self._col_defs.append(col(f"Main G\n{short}",      "main_gauche",          "combo", mains))
            self._col_defs.append(col(f"Zone MG\n{short}",     "zone_main_gauche",     "combo", zones))
            if self._show_cible_cols:
                self._col_defs.append(col(f"🎯 Cible MG\n{short}", "cible_main_gauche_id", "cible", cible_options))
            self._col_defs.append(col(f"Déplacement\n{short}", "deplacement",          "combo", depls))
            self._col_defs.append(col(f"Commentaire\n{short}", "commentaire",          "text",  []))

    # =========================================================================
    # CONSTRUCTION DE L'INTERFACE

    # ------------------------------------------------------------ cellules
    def _add_row_for_action(self, action: Action, label: str) -> int:
        """
        Ajoute une ligne dans le tableau pour une action.

        Le fond de chaque cellule est coloré selon le combattant propriétaire
        de la colonne. Les couleurs sont adaptées au thème actif (clair/sombre).
        """
        row = self.table.rowCount()
        self.table.insertRow(row)

        header_item = QTableWidgetItem(f" {label} ")
        header_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.table.setVerticalHeaderItem(row, header_item)

        for col_idx, col_def in enumerate(self._col_defs):
            combattant_id = col_def["combattant_id"]
            field         = col_def["field"]
            col_type      = col_def["type"]
            options       = col_def["options"]
            ci            = col_def["color_index"]

            # Couleur de fond adaptée au thème
            bg_color = QColor(get_bg(ci))
            text_color = QColor(get_text(ci))

            mouvement = action.get_mouvement_pour_combattant(combattant_id)

            if col_type == "text":
                # ── Cellule texte (Commentaire) ────────────────────────────
                value = getattr(mouvement, field, "") if mouvement else ""
                item = QTableWidgetItem(str(value) if value else "")
                item.setBackground(QBrush(bg_color))
                item.setForeground(QBrush(text_color))
                self.table.setItem(row, col_idx, item)

            elif col_type == "cible":
                # ── ComboBox Cible ─────────────────────────────────────────
                raw_val = getattr(mouvement, field, 0) if mouvement else 0
                combo = self._make_cible_combo(options, raw_val, ci)
                combo.currentIndexChanged.connect(
                    lambda idx, r=row, c=col_idx: self._on_cible_combo_changed(r, c, idx)
                )
                self.table.setCellWidget(row, col_idx, combo)

            else:
                # ── ComboBox standard (Main, Zone, Déplacement) ────────────
                value = getattr(mouvement, field, "") if mouvement else ""
                combo = self._make_standard_combo(options, str(value), ci)
                combo.currentTextChanged.connect(
                    lambda text, r=row, c=col_idx: self._on_combo_changed(r, c, text)
                )
                self.table.setCellWidget(row, col_idx, combo)

        return row

    @staticmethod
    def _popup_css(header: str) -> str:
        """Style de la liste déroulante, adapté au thème clair / sombre."""
        popup_bg, popup_text = get_popup_colors()
        return (
            f"QComboBox QAbstractItemView {{"
            f"  background-color: {popup_bg};"
            f"  color: {popup_text};"
            f"  selection-background-color: {header};"
            f"  selection-color: white;"
            f"}}"
        )

    def _make_standard_combo(self, options: list, current_value: str, ci: int) -> QComboBox:
        """
        ComboBox standard avec fond coloré adapté au thème.
        Le texte est toujours contrasté : foncé sur clair, blanc sur sombre.
        """
        combo = QComboBox()
        combo.addItems(options)
        idx = combo.findText(current_value)
        if idx < 0 and current_value:
            # Valeur présente dans le projet mais absente du CSV (ex. CSV modifié) :
            # on la garde visible pour ne rien perdre silencieusement.
            combo.addItem(current_value)
            idx = combo.count() - 1
        combo.setCurrentIndex(idx if idx >= 0 else 0)

        bg     = get_bg(ci)
        text   = get_text(ci)
        header = get_header(ci)

        combo.setStyleSheet(
            f"QComboBox {{"
            f"  background-color: {bg};"
            f"  color: {text};"
            f"  border: none;"
            f"  padding: 2px 4px;"
            f"}}"
            f"QComboBox:focus {{"
            f"  border: 2px solid {header};"
            f"}}"
            + self._popup_css(header)
        )
        return combo

    def _make_cible_combo(self, options: list, current_id: int, ci: int) -> QComboBox:
        """
        ComboBox pour la sélection de cible.
        Chaque option est colorée dans la teinte du combattant correspondant.
        En thème sombre : fond sombre + texte blanc pour chaque option.
        """
        combo = QComboBox()
        combo.addItem("— Aucune")

        for i, c in enumerate(self._combattants):
            cible_ci = self._ci(c.id)
            cible_bg   = QColor(get_bg(cible_ci))
            cible_text = QColor(get_text(cible_ci))
            combo.addItem(f"  {c.prenom} {c.nom}")
            combo.setItemData(i + 1, cible_bg,   Qt.ItemDataRole.BackgroundRole)
            combo.setItemData(i + 1, cible_text,  Qt.ItemDataRole.ForegroundRole)

        # Sélectionner la valeur courante
        selected_idx = 0
        if current_id:
            for i, c in enumerate(self._combattants):
                if c.id == current_id:
                    selected_idx = i + 1
                    break
        combo.setCurrentIndex(selected_idx)

        bg     = get_bg(ci)
        text   = get_text(ci)
        header = get_header(ci)

        combo.setStyleSheet(
            f"QComboBox {{"
            f"  background-color: {bg};"
            f"  color: {text};"
            f"  border: none;"
            f"  padding: 2px 4px;"
            f"  font-weight: bold;"
            f"}}"
            f"QComboBox:focus {{"
            f"  border: 2px solid {header};"
            f"}}"
            + self._popup_css(header)
        )
        return combo

    def _add_phrase_title_row(self, phrase: PhraseDArmes) -> int:
        """Ligne-titre (fusionnée sur toutes les colonnes) séparant les phrases."""
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setVerticalHeaderItem(row, QTableWidgetItem(""))
        desc = phrase.description_section.replace("\n", " ")
        nb = len(phrase.liste_actions)
        item = QTableWidgetItem(
            f"  Phrase {phrase.numero} : {desc}   ({nb} action{'s' if nb > 1 else ''})")
        item.setFlags(Qt.ItemFlag.ItemIsEnabled)          # non éditable, non sélectionnable
        item.setBackground(QBrush(QColor("#455a64")))
        item.setForeground(QBrush(QColor("#ffffff")))
        font = QFont(item.font())
        font.setBold(True)
        item.setFont(font)
        self.table.setItem(row, 0, item)
        if self.table.columnCount() > 1:
            self.table.setSpan(row, 0, 1, self.table.columnCount())
        return row

    # =========================================================================
    # UTILITAIRES
    # ------------------------------------------------------------ remplissage
    @staticmethod
    def _sorted_actions_of(phrase: Optional[PhraseDArmes]) -> List[Action]:
        if phrase is None:
            return []
        return sorted(phrase.liste_actions, key=lambda a: a.numero_action)

    def _multi(self) -> bool:
        return len(self._phrases) > 1

    def _populate_table(self, select_action: Optional[Action] = None) -> None:
        """Remplit le tableau ; `select_action` est resélectionnée si fournie."""
        self._loading = True
        self._rows = []
        self.table.clearSpans()
        self.table.setRowCount(0)
        multi = self._multi()
        select_row = -1
        for phrase in self._phrases:
            if multi:
                self._add_phrase_title_row(phrase)
                self._rows.append((phrase, None))
            for action in self._sorted_actions_of(phrase):
                label = (f"{phrase.numero}.{action.numero_action}" if multi
                         else str(action.numero_action))
                r = self._add_row_for_action(action, label)
                self._rows.append((phrase, action))
                if action is select_action:
                    select_row = r
        self.table.resizeColumnsToContents()
        for col_idx in range(self.table.columnCount()):
            if self.table.columnWidth(col_idx) < 90:
                self.table.setColumnWidth(col_idx, 90)
            if "ommentaire" in self._col_defs[col_idx]["header"]:
                self.table.setColumnWidth(col_idx, 160)
        self._loading = False
        if select_row >= 0:
            col = max(self.table.currentColumn(), 0)
            self.table.setCurrentCell(select_row, col)
        self._update_button_states()
        nb_actions = sum(1 for _, a in self._rows if a is not None)
        txt = f"{nb_actions} action(s)"
        if multi:
            txt += f" — {len(self._phrases)} phrases affichées"
        self.lbl_count.setText(txt)

    def _get_action_at_row(self, row: int) -> Optional[Action]:
        return self._rows[row][1] if 0 <= row < len(self._rows) else None

    def _get_phrase_at_row(self, row: int) -> Optional[PhraseDArmes]:
        return self._rows[row][0] if 0 <= row < len(self._rows) else None

    def _target_phrase(self) -> Optional[PhraseDArmes]:
        """Phrase visée par « Ajouter » : celle de la ligne courante, sinon la dernière affichée."""
        p = self._get_phrase_at_row(self.table.currentRow())
        if p is not None:
            return p
        return self._phrases[-1] if self._phrases else None

    def _ensure_mouvement(self, action: Action, combattant_id: int) -> Mouvement:
        m = action.get_mouvement_pour_combattant(combattant_id)
        if m is None:
            m = Mouvement(combattant_id=combattant_id)
            action.mouvements.append(m)
        return m

    def _position_in_phrase(self, row: int) -> Tuple[int, int]:
        """(index de l'action dans sa phrase, nombre d'actions de la phrase) ; (-1, 0) si aucune."""
        phrase, action = (self._rows[row] if 0 <= row < len(self._rows) else (None, None))
        if action is None:
            return -1, 0
        actions = self._sorted_actions_of(phrase)
        if action not in actions:
            return -1, 0
        return actions.index(action), len(actions)

    def _update_button_states(self) -> None:
        if self._loading:
            return
        row = self.table.currentRow()
        has_phrase = bool(self._phrases)
        idx, count = self._position_in_phrase(row)
        self.btn_add_action.setEnabled(has_phrase)
        target = self._target_phrase()
        self.btn_add_action.setToolTip(
            f"Ajouter une action à la phrase {target.numero}" if target else "")
        self.btn_delete_action.setEnabled(idx >= 0)
        self.btn_move_up.setEnabled(idx > 0)
        self.btn_move_down.setEnabled(0 <= idx < count - 1)

    def _update_mouvement_field(self, row: int, col_idx: int, value: str) -> None:
        if self._loading:
            return
        action = self._get_action_at_row(row)
        if action is None:
            return
        col_def  = self._col_defs[col_idx]
        mouvement = self._ensure_mouvement(action, col_def["combattant_id"])
        field    = col_def["field"]
        if "cible" in field:
            try:
                setattr(mouvement, field, int(value) if value else 0)
            except ValueError:
                setattr(mouvement, field, 0)
        else:
            setattr(mouvement, field, value)

    # =========================================================================
    # SLOTS
    @pyqtSlot(int, int, str)
    def _on_combo_changed(self, row: int, col_idx: int, text: str) -> None:
        if self._loading:
            return
        self._update_mouvement_field(row, col_idx, text)
        self.modified.emit()

    @pyqtSlot(int, int, int)
    def _on_cible_combo_changed(self, row: int, col_idx: int, combo_index: int) -> None:
        """
        Convertit l'index du ComboBox en ID réel du combattant ciblé.
        Index 0 = Aucune → ID 0 / Index 1+ → ID du combattant à (index-1).
        """
        if self._loading:
            return
        action = self._get_action_at_row(row)
        if action is None:
            return
        col_def   = self._col_defs[col_idx]
        mouvement = self._ensure_mouvement(action, col_def["combattant_id"])
        if combo_index == 0:
            target_id = 0
        else:
            idx = combo_index - 1
            target_id = self._combattants[idx].id if idx < len(self._combattants) else 0
        setattr(mouvement, col_def["field"], target_id)
        self.modified.emit()

    @pyqtSlot(QTableWidgetItem)
    def _on_item_changed(self, item: QTableWidgetItem) -> None:
        if self._loading or self._get_action_at_row(item.row()) is None:
            return
        self._update_mouvement_field(item.row(), item.column(), item.text())
        self.modified.emit()

    @pyqtSlot()
    def _on_add_action(self) -> None:
        phrase = self._target_phrase()
        if phrase is None:
            return
        actions = phrase.liste_actions
        new_action = Action(numero_action=max((a.numero_action for a in actions), default=0) + 1)
        for c in self._combattants:
            new_action.mouvements.append(Mouvement(combattant_id=c.id))
        actions.append(new_action)
        self._populate_table(select_action=new_action)
        self.modified.emit()

    @pyqtSlot()
    def _on_delete_action(self) -> None:
        row = self.table.currentRow()
        phrase, action = self._get_phrase_at_row(row), self._get_action_at_row(row)
        if action is None:
            return
        reply = QMessageBox.question(
            self, "Confirmer la suppression",
            f"Supprimer l'action numéro {action.numero_action} "
            f"de la phrase {phrase.numero} ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply != QMessageBox.StandardButton.Yes:
            return
        remaining = self._sorted_actions_of(phrase)
        idx = remaining.index(action)
        phrase.liste_actions.remove(action)
        remaining.remove(action)
        for i, a in enumerate(remaining):
            a.numero_action = i + 1
        # Resélectionner l'action voisine dans la même phrase
        neighbour = remaining[min(idx, len(remaining) - 1)] if remaining else None
        self._populate_table(select_action=neighbour)
        self.modified.emit()

    def _move_current(self, delta: int) -> None:
        """Échange l'action courante avec sa voisine dans la même phrase."""
        row = self.table.currentRow()
        phrase, action = self._get_phrase_at_row(row), self._get_action_at_row(row)
        if action is None:
            return
        actions = self._sorted_actions_of(phrase)
        i = actions.index(action)
        j = i + delta
        if not (0 <= j < len(actions)):
            return
        actions[i].numero_action, actions[j].numero_action = (
            actions[j].numero_action, actions[i].numero_action)
        self._populate_table(select_action=action)
        self.modified.emit()

    @pyqtSlot()
    def _on_move_up(self) -> None:
        self._move_current(-1)

    @pyqtSlot()
    def _on_move_down(self) -> None:
        self._move_current(+1)
