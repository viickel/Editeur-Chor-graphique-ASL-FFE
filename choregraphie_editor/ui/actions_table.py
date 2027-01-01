# -*- coding: utf-8 -*-
"""
Tableau d'édition des actions des phrases d'armes (onglet « Chorégraphie »).

V3 — refonte « tableur » :
  - les cellules sont de simples cases (plus de liste déroulante permanente) :
    on se déplace aux flèches / Tab, et la liste ne s'ouvre que pour éditer
    (Entrée, F2, double-clic, clic sur la petite flèche, ou en tapant du texte,
    avec recherche dans la liste) ;
  - filtres d'affichage :
      * combattants : n'afficher qu'un ou plusieurs combattants ;
      * colonnes : choisir les colonnes utiles, pour tous ou par combattant ;
    (affichage seulement : rien n'est modifié ni enregistré dans le projet) ;
  - raccourcis : Inser (ajouter), Ctrl+Suppr (supprimer l'action),
    Alt+Haut/Bas (déplacer), Suppr (vider les cases), Ctrl+C / Ctrl+V,
    Ctrl+Z (annuler la dernière modification de cases) ;
  - set_phrases() : une OU PLUSIEURS phrases (lignes-titres entre les phrases).
"""

from typing import Dict, List, Optional, Set, Tuple

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QComboBox, QPushButton, QMessageBox, QLabel, QHeaderView, QAbstractItemView,
    QStyledItemDelegate, QLineEdit, QCompleter, QCheckBox, QApplication,
    QAbstractItemDelegate,
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QPointF
from PyQt6.QtGui import QColor, QBrush, QFont, QPolygonF, QKeySequence

from models.action import Action
from models.mouvement import Mouvement
from models.combattant import Combattant
from models.phrase_darmes import PhraseDArmes
from models.projet_choregraphique import ProjetChoregraphique
from models.mouvement_options_loader import MouvementOptionsLoader
from ui.combattant_colors import get_bg, get_header, get_text, get_popup_colors, color_keys


# (champ du Mouvement, libellé court, type de cellule, liste d'options)
FIELDS = [
    ("main_droite",          "Main D",      "combo", "mains"),
    ("zone_main_droite",     "Zone MD",     "combo", "zones"),
    ("cible_main_droite_id", "Cible MD",    "cible", None),
    ("main_gauche",          "Main G",      "combo", "mains"),
    ("zone_main_gauche",     "Zone MG",     "combo", "zones"),
    ("cible_main_gauche_id", "Cible MG",    "cible", None),
    ("deplacement",          "Déplacement", "combo", "depls"),
    ("commentaire",          "Commentaire", "text",  None),
]
FIELD_LABELS = {f: label for f, label, _, _ in FIELDS}


def _fold(text: str) -> str:
    """Minuscules et sans accents : « Écharpe » trouve « echarpe »."""
    import unicodedata
    t = unicodedata.normalize("NFD", str(text or "").casefold())
    return "".join(ch for ch in t if not unicodedata.combining(ch))
CIBLE_FIELDS = {"cible_main_droite_id", "cible_main_gauche_id"}
AUCUNE = "(aucune)"
UNKNOWN_ROLE = Qt.ItemDataRole.UserRole + 1   # case contenant un terme absent du lexique
_UNKNOWN_COLOR = "#d32f2f"
_ARROW_ZONE = 18          # largeur (px) de la zone « flèche » cliquable à droite des cases liste
_UNDO_MAX = 200


# =============================================================================
# Délégué : dessin des cases + éditeurs (liste avec recherche / texte)
# =============================================================================
class _CellDelegate(QStyledItemDelegate):
    def __init__(self, owner: "ActionsTable"):
        super().__init__(owner.table)
        self._owner = owner

    # ---------------------------------------------------------------- dessin
    def paint(self, painter, option, index):
        super().paint(painter, option, index)
        if index.data(UNKNOWN_ROLE):
            # Terme absent du lexique : cadre rouge + coin rouge (évite une modification par erreur)
            r = option.rect.adjusted(1, 1, -2, -2)
            painter.save()
            painter.setRenderHint(painter.RenderHint.Antialiasing)
            pen = painter.pen()
            pen.setColor(QColor(_UNKNOWN_COLOR))
            pen.setWidth(2)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(r)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(_UNKNOWN_COLOR))
            painter.drawPolygon(QPolygonF([QPointF(r.left(), r.top()), QPointF(r.left() + 9, r.top()),
                                           QPointF(r.left(), r.top() + 9)]))
            painter.restore()
        cd = self._owner.col_def(index.column())
        if cd is None or cd["type"] == "text" or self._owner.action_at(index.row()) is None:
            return
        # Petite flèche à droite : indique qu'une liste s'ouvre (clic ou Entrée)
        r = option.rect
        cx, cy = r.right() - _ARROW_ZONE / 2, r.center().y()
        color = QColor(get_text(cd["color_index"]))
        color.setAlpha(120)
        painter.save()
        painter.setRenderHint(painter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawPolygon(QPolygonF([QPointF(cx - 4, cy - 2), QPointF(cx + 4, cy - 2),
                                       QPointF(cx, cy + 3)]))
        painter.restore()

    # -------------------------------------------------------------- éditeurs
    def createEditor(self, parent, option, index):
        cd = self._owner.col_def(index.column())
        if cd is None or cd["type"] == "text":
            return QLineEdit(parent)

        combo = QComboBox(parent)
        popup_bg, popup_text = get_popup_colors()
        combo.setStyleSheet(
            f"QComboBox QAbstractItemView {{ background-color: {popup_bg}; color: {popup_text};"
            f" selection-background-color: {get_header(cd['color_index'])};"
            f" selection-color: white; }}")
        combo.setMaxVisibleItems(20)
        if cd["type"] == "cible":
            combo.addItem(AUCUNE, 0)
            for c in self._owner.combattants():
                ci = self._owner.color_index(c.id)
                combo.addItem(f"{c.prenom} {c.nom}", c.id)
                i = combo.count() - 1
                combo.setItemData(i, QColor(get_bg(ci)), Qt.ItemDataRole.BackgroundRole)
                combo.setItemData(i, QColor(get_text(ci)), Qt.ItemDataRole.ForegroundRole)
        else:
            combo.setEditable(True)
            combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
            options = list(cd["options"])
            current = index.data() or ""
            if current and current not in options:
                options.append(current)       # valeur hors CSV : on la garde visible
            combo.addItems(options)
            # Recherche : taper « quar » propose « Quarte », « Quarte haute »…
            completer = QCompleter([o for o in options if o], combo)
            completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
            completer.setFilterMode(Qt.MatchFlag.MatchContains)
            completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
            completer.setMaxVisibleItems(15)
            combo.setCompleter(completer)
            completer.activated.connect(
                lambda text, e=combo: (e.setEditText(text), self._commit_and_close(e)))
        combo.activated.connect(lambda _i, e=combo: self._commit_and_close(e))
        return combo

    def _commit_and_close(self, editor):
        self.commitData.emit(editor)
        self.closeEditor.emit(editor, QAbstractItemDelegate.EndEditHint.NoHint)

    def setEditorData(self, editor, index):
        cd = self._owner.col_def(index.column())
        if isinstance(editor, QLineEdit):
            editor.setText(index.data() or "")
            editor.selectAll()
            return
        if cd["type"] == "cible":
            i = editor.findData(index.data(Qt.ItemDataRole.UserRole) or 0)
            editor.setCurrentIndex(max(i, 0))
        else:
            text = index.data() or ""
            i = editor.findText(text)
            editor.setCurrentIndex(i if i >= 0 else 0)
            editor.setEditText(text)
            editor.lineEdit().selectAll()
        if self._owner.table.open_popup_on_edit:
            QTimer.singleShot(0, editor.showPopup)

    def setModelData(self, editor, model, index):
        cd = self._owner.col_def(index.column())
        if isinstance(editor, QLineEdit):
            value = editor.text()
        elif cd["type"] == "cible":
            value = editor.currentData()
        else:
            value = self._best_match(editor.currentText(), cd["options"])
        self._owner.commit_values([(index.row(), index.column(), value)], source="edit")

    @staticmethod
    def _best_match(text: str, options: list) -> str:
        """Texte saisi → option de la liste : exacte, sinon « commence par », sinon « contient »."""
        t = text.strip().lower()
        if not t:
            return ""
        for test in (lambda o: o.lower() == t, lambda o: o.lower().startswith(t),
                     lambda o: t in o.lower()):
            for o in options:
                if o and test(o):
                    return o
        return text

    def updateEditorGeometry(self, editor, option, index):
        editor.setGeometry(option.rect)


# =============================================================================
# Le tableau lui-même : navigation clavier façon tableur
# =============================================================================
class _GridTable(QTableWidget):
    def __init__(self, owner: "ActionsTable"):
        super().__init__(0, 0)
        self._owner = owner
        self.open_popup_on_edit = True
        self.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked
            | QAbstractItemView.EditTrigger.EditKeyPressed
            | QAbstractItemView.EditTrigger.AnyKeyPressed)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectItems)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setTabKeyNavigation(True)

    def edit(self, index, trigger=QAbstractItemView.EditTrigger.AllEditTriggers, event=None):
        # Liste complète ouverte d'emblée, sauf si on commence à taper (recherche)
        self.open_popup_on_edit = trigger != QAbstractItemView.EditTrigger.AnyKeyPressed
        return super().edit(index, trigger, event)

    def keyPressEvent(self, e):
        if self.state() == QAbstractItemView.State.EditingState:
            return super().keyPressEvent(e)
        k, mods = e.key(), e.modifiers()
        ctrl = mods & Qt.KeyboardModifier.ControlModifier
        alt = mods & Qt.KeyboardModifier.AltModifier
        o = self._owner
        if k in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not mods & ~Qt.KeyboardModifier.KeypadModifier:
            idx = self.currentIndex()
            if idx.isValid() and idx.flags() & Qt.ItemFlag.ItemIsEditable:
                self.edit(idx)
            return
        if k == Qt.Key.Key_Insert and not mods:
            return o.add_action()
        if k == Qt.Key.Key_Delete and ctrl:
            return o.delete_action()
        if k in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace) and not mods:
            return o.clear_selected_cells()
        if alt and k == Qt.Key.Key_Up:
            return o.move_action(-1)
        if alt and k == Qt.Key.Key_Down:
            return o.move_action(+1)
        if e.matches(QKeySequence.StandardKey.Copy):
            return o.copy_selection()
        if e.matches(QKeySequence.StandardKey.Paste):
            return o.paste()
        if e.matches(QKeySequence.StandardKey.Undo):
            return o.undo()
        super().keyPressEvent(e)

    def mousePressEvent(self, e):
        super().mousePressEvent(e)
        # Clic sur la petite flèche d'une case « liste » : ouvre la liste directement
        if e.button() != Qt.MouseButton.LeftButton:
            return
        idx = self.indexAt(e.position().toPoint())
        cd = self._owner.col_def(idx.column()) if idx.isValid() else None
        if (cd is not None and cd["type"] != "text" and idx.flags() & Qt.ItemFlag.ItemIsEditable
                and self.visualRect(idx).right() - e.position().x() <= _ARROW_ZONE):
            self.setCurrentIndex(idx)
            self.edit(idx)


# =============================================================================
# Widget complet : boutons + filtres de colonnes + tableau
# =============================================================================
class ActionsTable(QWidget):
    """Barre d'actions, filtres de colonnes et tableau des actions."""

    modified = pyqtSignal()
    filters_changed = pyqtSignal()
    status_message = pyqtSignal(str)

    def __init__(self, options: MouvementOptionsLoader, parent=None):
        super().__init__(parent)
        self._options = options
        self._projet: Optional[ProjetChoregraphique] = None
        self._phrases: List[PhraseDArmes] = []
        # Une entrée par ligne : (phrase, action) ; action=None → ligne-titre
        self._rows: List[Tuple[PhraseDArmes, Optional[Action]]] = []
        self._combattants: List[Combattant] = []
        self._color_index: Dict[int, object] = {}     # id → clé de couleur
        self._col_defs: list = []
        self._show_cible_cols = False
        self._loading = False
        # Filtres d'affichage
        self._visible_fighters: Set[int] = set()          # vide = tous
        self._fields_by_fighter: Dict[int, Set[str]] = {}
        self._undo: List[List[tuple]] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        layout.addLayout(self._build_action_buttons())
        layout.addLayout(self._build_column_filters())

        self.table = _GridTable(self)
        self.table.setItemDelegate(_CellDelegate(self))
        self.table.verticalHeader().setDefaultSectionSize(30)
        self.table.horizontalHeader().setDefaultSectionSize(110)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setMinimumSectionSize(60)
        self.table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.table, stretch=1)

        self.btn_add_action.clicked.connect(self.add_action)
        self.btn_delete_action.clicked.connect(self.delete_action)
        self.btn_move_up.clicked.connect(lambda: self.move_action(-1))
        self.btn_move_down.clicked.connect(lambda: self.move_action(+1))
        self.table.currentCellChanged.connect(lambda *_: self._update_button_states())
        self._update_button_states()

    # ================================================================ API
    def set_context(self, projet: ProjetChoregraphique) -> None:
        """Associe le projet (combattants) puis reconstruit le tableau."""
        if projet is not self._projet:
            self._visible_fighters.clear()
            self._fields_by_fighter.clear()
            self._undo.clear()
        self._projet = projet
        self.rebuild()

    def set_phrases(self, phrases: List[PhraseDArmes]) -> None:
        self._phrases = list(phrases)
        self._populate_table()

    def set_phrase(self, phrase: Optional[PhraseDArmes]) -> None:
        self.set_phrases([phrase] if phrase is not None else [])

    def rebuild(self) -> None:
        """Reconstruit les colonnes (combattants modifiés ou CSV rechargé)."""
        self._combattants = list(self._projet.liste_combattants) if self._projet else []
        ids = {c.id for c in self._combattants}
        self._color_index = color_keys(self._combattants)
        self._visible_fighters &= ids
        all_fields = {f for f, *_ in FIELDS}
        self._fields_by_fighter = {cid: self._fields_by_fighter.get(cid, set(all_fields))
                                   for cid in ids}
        self._build_column_definitions()
        self.table.setColumnCount(len(self._col_defs))
        self.table.setHorizontalHeaderLabels([d["header"] for d in self._col_defs])
        self._populate_table()
        self.filters_changed.emit()

    # Accès utilisés par le délégué / la légende
    def col_def(self, col: int) -> Optional[dict]:
        return self._col_defs[col] if 0 <= col < len(self._col_defs) else None

    def action_at(self, row: int) -> Optional[Action]:
        return self._rows[row][1] if 0 <= row < len(self._rows) else None

    def combattants(self) -> List[Combattant]:
        return self._combattants

    def color_index(self, cid: int):
        return self._color_index.get(cid, 0)

    # ============================================================ filtres
    def available_fields(self) -> List[Tuple[str, str]]:
        """Champs (colonnes) existant pour ce projet : les cibles seulement à 3+ combattants."""
        return [(f, label) for f, label, *_ in FIELDS
                if self._show_cible_cols or f not in CIBLE_FIELDS]

    def visible_fighters(self) -> Set[int]:
        return set(self._visible_fighters)

    def fields_for(self, cid: int) -> Set[str]:
        return set(self._fields_by_fighter.get(cid, set()))

    def is_filtered(self) -> bool:
        avail = {f for f, _ in self.available_fields()}
        return bool(self._visible_fighters) or any(
            not avail <= fs for fs in self._fields_by_fighter.values())

    def toggle_fighter(self, cid: int, additive: bool = False) -> None:
        """
        Clic simple : n'afficher que ce combattant (re-clic : tout le monde).
        Ctrl+clic   : ajouter / retirer ce combattant de la sélection.
        """
        if additive:
            self._visible_fighters ^= {cid}
        elif self._visible_fighters == {cid}:
            self._visible_fighters.clear()
        else:
            self._visible_fighters = {cid}
        self._apply_filters()

    def set_field_visible(self, cid: Optional[int], field: str, visible: bool) -> None:
        """Affiche / masque une colonne pour un combattant (cid=None : pour tous)."""
        targets = [cid] if cid is not None else list(self._fields_by_fighter)
        for t in targets:
            fs = self._fields_by_fighter.setdefault(t, set())
            (fs.add if visible else fs.discard)(field)
        self._apply_filters()

    def set_fields(self, cid: int, fields: Set[str]) -> None:
        self._fields_by_fighter[cid] = set(fields)
        self._apply_filters()

    def reset_filters(self) -> None:
        self._visible_fighters.clear()
        all_fields = {f for f, *_ in FIELDS}
        for cid in self._fields_by_fighter:
            self._fields_by_fighter[cid] = set(all_fields)
        self._apply_filters()

    def _column_visible(self, cd: dict) -> bool:
        cid = cd["combattant_id"]
        if self._visible_fighters and cid not in self._visible_fighters:
            return False
        return cd["field"] in self._fields_by_fighter.get(cid, set())

    def _apply_filters(self) -> None:
        for col, cd in enumerate(self._col_defs):
            self.table.setColumnHidden(col, not self._column_visible(cd))
        self._apply_title_spans()
        self._refresh_filter_checkboxes()
        self._update_count_label()
        self.filters_changed.emit()

    def _first_visible_col(self) -> int:
        for col in range(self.table.columnCount()):
            if not self.table.isColumnHidden(col):
                return col
        return 0

    def _apply_title_spans(self) -> None:
        """Les lignes-titres commencent à la première colonne visible (sinon texte masqué)."""
        self.table.clearSpans()
        n = self.table.columnCount()
        start = self._first_visible_col()
        for row, (_, action) in enumerate(self._rows):
            if action is None and n - start > 1:
                self.table.setSpan(row, start, 1, n - start)

    # ======================================================= construction
    def _build_action_buttons(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setSpacing(6)
        self.btn_add_action = QPushButton("Ajouter action")
        self.btn_add_action.setProperty("success", "true")
        self.btn_add_action.setToolTip("Insère une action après l'action sélectionnée (Inser)")
        self.btn_delete_action = QPushButton("Supprimer action")
        self.btn_delete_action.setProperty("danger", "true")
        self.btn_delete_action.setToolTip("Supprime l'action sélectionnée (Ctrl+Suppr)")
        self.btn_move_up = QPushButton("Monter")
        self.btn_move_up.setToolTip("Monte l'action sélectionnée (Alt+Haut)")
        self.btn_move_down = QPushButton("Descendre")
        self.btn_move_down.setToolTip("Descend l'action sélectionnée (Alt+Bas)")
        for b in (self.btn_add_action, self.btn_delete_action, self.btn_move_up, self.btn_move_down):
            layout.addWidget(b)
        layout.addStretch()
        self.lbl_count = QLabel("0 action(s)")
        self.lbl_count.setStyleSheet("font-style: italic;")
        layout.addWidget(self.lbl_count)
        return layout

    def _build_column_filters(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setSpacing(10)
        lbl = QLabel("Colonnes :")
        lbl.setStyleSheet("font-weight: bold;")
        lbl.setToolTip("Colonnes affichées pour tous les combattants.\n"
                       "Réglage par combattant : bouton « Colonnes » de sa carte, à gauche.")
        layout.addWidget(lbl)
        self._field_checks: Dict[str, QCheckBox] = {}
        for field, label, *_ in FIELDS:
            cb = QCheckBox(label)
            cb.clicked.connect(lambda _c, f=field: self._on_global_field_clicked(f))
            self._field_checks[field] = cb
            layout.addWidget(cb)
        layout.addStretch()
        self.btn_reset_filters = QPushButton("Tout afficher")
        self.btn_reset_filters.setToolTip("Affiche tous les combattants et toutes les colonnes (Alt+0)")
        self.btn_reset_filters.clicked.connect(self.reset_filters)
        layout.addWidget(self.btn_reset_filters)
        return layout

    def _on_global_field_clicked(self, field: str) -> None:
        all_visible = all(field in fs for fs in self._fields_by_fighter.values())
        self.set_field_visible(None, field, not all_visible)

    def _refresh_filter_checkboxes(self) -> None:
        avail = {f for f, _ in self.available_fields()}
        sets = list(self._fields_by_fighter.values())
        for field, cb in self._field_checks.items():
            cb.setVisible(field in avail)
            n = sum(1 for fs in sets if field in fs)
            cb.blockSignals(True)
            if sets and n == len(sets):
                cb.setCheckState(Qt.CheckState.Checked)
            elif n == 0:
                cb.setCheckState(Qt.CheckState.Unchecked)
            else:
                cb.setCheckState(Qt.CheckState.PartiallyChecked)
            cb.blockSignals(False)
        self.btn_reset_filters.setEnabled(self.is_filtered())

    def _build_column_definitions(self) -> None:
        self._col_defs = []
        self._show_cible_cols = len(self._combattants) > 2
        lists = {"mains": self._options.get_mains_avec_vide(),
                 "zones": self._options.get_zones_avec_vide(),
                 "depls": self._options.get_deplacements_avec_vide()}
        for c in self._combattants:
            short = c.prenom if len(c.prenom) <= 10 else c.prenom[:8] + "."
            for field, label, typ, opts in FIELDS:
                if field in CIBLE_FIELDS and not self._show_cible_cols:
                    continue
                self._col_defs.append({
                    "header": f"{label}\n{short}",
                    "combattant_id": c.id,
                    "field": field,
                    "type": typ,
                    "options": lists.get(opts, []),
                    "known": set(lists.get(opts, [])),
                    "color_index": self.color_index(c.id),
                })
        self._col_index = {(cd["combattant_id"], cd["field"]): i
                           for i, cd in enumerate(self._col_defs)}

    # ============================================================ cellules
    def _fighter_name(self, cid: int) -> str:
        for c in self._combattants:
            if c.id == cid:
                return f"{c.prenom} {c.nom}"
        return ""

    def _display(self, cd: dict, mouvement: Optional[Mouvement]) -> str:
        value = getattr(mouvement, cd["field"], "") if mouvement else ""
        if cd["type"] == "cible":
            return self._fighter_name(value) if value else ""
        return str(value) if value else ""

    def _fill_item(self, item: QTableWidgetItem, cd: dict, mouvement: Optional[Mouvement]) -> None:
        item.setText(self._display(cd, mouvement))
        if cd["type"] == "cible":
            item.setData(Qt.ItemDataRole.UserRole,
                         getattr(mouvement, cd["field"], 0) if mouvement else 0)
        unknown = (cd["type"] == "combo" and bool(item.text().strip())
                   and item.text().strip() not in cd["known"])
        item.setData(UNKNOWN_ROLE, unknown)
        if cd["type"] == "combo":
            font = QFont(self.table.font())
            font.setItalic(unknown)
            item.setFont(font)
        if unknown:
            item.setToolTip(f"« {item.text()} » n'est pas dans le lexique actuel.\n"
                            "Voir le bandeau au-dessus du tableau pour l'ajouter au lexique "
                            "ou le remplacer.")
        else:
            item.setToolTip(item.text() if len(item.text()) > 14 else "")

    # ========================================================== recherche
    def find_all(self, text: str) -> list:
        """
        Cherche le texte (sans tenir compte des majuscules ni des accents) dans toute la
        chorégraphie : descriptions des phrases et cases des actions, combattants masqués compris.
        Retourne une liste de (phrase, action | None, combattant_id | None, champ).
        """
        needle = _fold(text.strip())
        if not needle or self._projet is None:
            return []
        fields = [cd for cd in self._col_defs]
        out = []
        for phrase in self._projet.choregraphie_sections:
            if needle in _fold(phrase.description_section):
                out.append((phrase, None, None, "description"))
            for action in phrase.liste_actions:
                for cd in fields:
                    m = action.get_mouvement_pour_combattant(cd["combattant_id"])
                    if m is not None and needle in _fold(self._display(cd, m)):
                        out.append((phrase, action, cd["combattant_id"], cd["field"]))
        return out

    def locate(self, action: Action, cid: int, field: str) -> bool:
        """Place le curseur sur la case (action, combattant, champ) si l'action est affichée."""
        row = next((r for r, (_, a) in enumerate(self._rows) if a is action), None)
        col = self._col_index.get((cid, field))
        if row is None or col is None:
            return False
        if self.table.isColumnHidden(col):
            self.reset_filters()        # la case était masquée par un filtre
        self.table.setCurrentCell(row, col)
        self.table.scrollToItem(self.table.item(row, col))
        return True

    def unknown_cell_count(self) -> int:
        return sum(1 for r in range(self.table.rowCount()) for c in range(self.table.columnCount())
                   if self.table.item(r, c) is not None and self.table.item(r, c).data(UNKNOWN_ROLE))

    def _add_row_for_action(self, action: Action, label: str) -> int:
        row = self.table.rowCount()
        self.table.insertRow(row)
        head = QTableWidgetItem(f" {label} ")
        head.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.table.setVerticalHeaderItem(row, head)
        bold = QFont(self.table.font())
        bold.setBold(True)
        for col, cd in enumerate(self._col_defs):
            item = QTableWidgetItem()
            item.setBackground(QBrush(QColor(get_bg(cd["color_index"]))))
            item.setForeground(QBrush(QColor(get_text(cd["color_index"]))))
            if cd["type"] == "cible":
                item.setFont(bold)
            self._fill_item(item, cd, action.get_mouvement_pour_combattant(cd["combattant_id"]))
            self.table.setItem(row, col, item)
        return row

    def _add_phrase_title_row(self, phrase: PhraseDArmes) -> int:
        """Ligne-titre séparant les phrases (non sélectionnable : la navigation la saute)."""
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setVerticalHeaderItem(row, QTableWidgetItem(""))
        desc = phrase.description_section.replace("\n", " ")
        nb = len(phrase.liste_actions)
        text = f"  Phrase {phrase.numero} : {desc}   ({nb} action{'s' if nb > 1 else ''})"
        font = QFont(self.table.font())
        font.setBold(True)
        # Le texte est mis dans chaque case : la fusion démarre à la 1re colonne visible
        for col in range(max(self.table.columnCount(), 1)):
            item = QTableWidgetItem(text)
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            item.setBackground(QBrush(QColor("#455a64")))
            item.setForeground(QBrush(QColor("#ffffff")))
            item.setFont(font)
            self.table.setItem(row, col, item)
        return row

    # ========================================================= remplissage
    @staticmethod
    def _sorted_actions_of(phrase: Optional[PhraseDArmes]) -> List[Action]:
        return sorted(phrase.liste_actions, key=lambda a: a.numero_action) if phrase else []

    def _multi(self) -> bool:
        return len(self._phrases) > 1

    def _populate_table(self, select_action: Optional[Action] = None) -> None:
        keep_col = self.table.currentColumn()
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
                label = f"{phrase.numero}.{action.numero_action}" if multi else str(action.numero_action)
                r = self._add_row_for_action(action, label)
                self._rows.append((phrase, action))
                if action is select_action:
                    select_row = r
        self.table.resizeColumnsToContents()
        for col, cd in enumerate(self._col_defs):
            w = self.table.columnWidth(col) + _ARROW_ZONE
            self.table.setColumnWidth(col, 160 if cd["type"] == "text" else min(max(w, 90), 260))
        self._loading = False
        self._apply_filters()
        if select_row >= 0:
            col = keep_col if keep_col >= 0 and not self.table.isColumnHidden(keep_col) \
                else self._first_visible_col()
            self.table.setCurrentCell(select_row, col)
        self._update_button_states()

    def _update_count_label(self) -> None:
        nb = sum(1 for _, a in self._rows if a is not None)
        txt = f"{nb} action(s)"
        if self._multi():
            txt += f" — {len(self._phrases)} phrases affichées"
        if self._visible_fighters:
            txt += f" — {len(self._visible_fighters)}/{len(self._combattants)} combattant(s)"
        self.lbl_count.setText(txt)

    def _refresh_all_cells(self) -> None:
        """Remet à jour le texte de toutes les cases (après annulation)."""
        self._loading = True
        for row, (_, action) in enumerate(self._rows):
            if action is None:
                continue
            for col, cd in enumerate(self._col_defs):
                item = self.table.item(row, col)
                if item is not None:
                    self._fill_item(item, cd, action.get_mouvement_pour_combattant(cd["combattant_id"]))
        self._loading = False

    # ======================================================= utilitaires
    def _get_phrase_at_row(self, row: int) -> Optional[PhraseDArmes]:
        return self._rows[row][0] if 0 <= row < len(self._rows) else None

    def _target_phrase(self) -> Optional[PhraseDArmes]:
        p = self._get_phrase_at_row(self.table.currentRow())
        if p is not None:
            return p
        return self._phrases[-1] if self._phrases else None

    def _ensure_mouvement(self, action: Action, cid: int) -> Mouvement:
        m = action.get_mouvement_pour_combattant(cid)
        if m is None:
            m = Mouvement(combattant_id=cid)
            action.mouvements.append(m)
        return m

    def _position_in_phrase(self, row: int) -> Tuple[int, int]:
        phrase, action = self._rows[row] if 0 <= row < len(self._rows) else (None, None)
        if action is None:
            return -1, 0
        actions = self._sorted_actions_of(phrase)
        return (actions.index(action), len(actions)) if action in actions else (-1, 0)

    def _update_button_states(self) -> None:
        if self._loading:
            return
        row = self.table.currentRow()
        idx, count = self._position_in_phrase(row)
        self.btn_add_action.setEnabled(bool(self._phrases))
        self.btn_delete_action.setEnabled(idx >= 0)
        self.btn_move_up.setEnabled(idx > 0)
        self.btn_move_down.setEnabled(0 <= idx < count - 1)

    def _data_cells(self, indexes) -> List[Tuple[int, int]]:
        """Cases de données visibles (ni ligne-titre ni colonne masquée), triées."""
        cells = {(i.row(), i.column()) for i in indexes
                 if self.action_at(i.row()) is not None and not self.table.isColumnHidden(i.column())}
        return sorted(cells)

    # ============================================== écriture des valeurs
    def _normalize(self, cd: dict, raw) -> Tuple[bool, object]:
        """Valide une valeur saisie/collée pour une colonne. Retourne (valide, valeur)."""
        if cd["type"] == "text":
            return True, "" if raw is None else str(raw)
        if cd["type"] == "cible":
            if isinstance(raw, int):
                return (raw == 0 or any(c.id == raw for c in self._combattants)), raw
            txt = (raw or "").strip().lower()
            if txt in ("", AUCUNE, "aucune", "— aucune"):
                return True, 0
            for c in self._combattants:
                if f"{c.prenom} {c.nom}".strip().lower() == txt:
                    return True, c.id
            return False, None
        txt = (raw or "").strip()
        if not txt:
            return True, ""
        for opt in cd["options"]:
            if opt.lower() == txt.lower():
                return True, opt
        return False, None

    def commit_values(self, changes: List[Tuple[int, int, object]], source: str = "edit") -> None:
        """Écrit des valeurs dans le projet (une seule annulation pour tout le lot)."""
        if self._loading:
            return
        batch, refused = [], 0
        self._loading = True
        for row, col, raw in changes:
            action, cd = self.action_at(row), self.col_def(col)
            if action is None or cd is None:
                continue
            ok, value = self._normalize(cd, raw)
            current = action.get_mouvement_pour_combattant(cd["combattant_id"])
            old = getattr(current, cd["field"], None) if current else None
            if not ok:
                # Valeur hors liste : acceptée seulement si c'est déjà la valeur actuelle
                if raw == old:
                    continue
                refused += 1
                continue
            m = self._ensure_mouvement(action, cd["combattant_id"])
            old = getattr(m, cd["field"])
            if old == value:
                continue
            setattr(m, cd["field"], value)
            batch.append((m, cd["field"], old))
            item = self.table.item(row, col)
            if item is not None:
                self._fill_item(item, cd, m)
        self._loading = False
        if batch:
            self._undo.append(batch)
            del self._undo[:-_UNDO_MAX]
            self.modified.emit()
        if refused:
            self.status_message.emit(
                f"{refused} valeur(s) ignorée(s) : absente(s) de la liste OptionsMouvements.csv.")

    def clear_selected_cells(self) -> None:
        cells = self._data_cells(self.table.selectedIndexes())
        if cells:
            self.commit_values([(r, c, 0 if self._col_defs[c]["type"] == "cible" else "")
                                for r, c in cells], source="clear")

    def undo(self) -> None:
        if not self._undo:
            self.status_message.emit("Rien à annuler.")
            return
        for m, field, old in reversed(self._undo.pop()):
            setattr(m, field, old)
        self._refresh_all_cells()
        self.modified.emit()
        self.status_message.emit("Dernière modification annulée.")

    def copy_selection(self) -> None:
        cells = self._data_cells(self.table.selectedIndexes())
        if not cells:
            return
        rows = sorted({r for r, _ in cells})
        cols = sorted({c for _, c in cells})
        chosen = set(cells)
        lines = ["\t".join(self.table.item(r, c).text() if (r, c) in chosen else "" for c in cols)
                 for r in rows]
        QApplication.clipboard().setText("\n".join(lines))
        self.status_message.emit(f"{len(cells)} case(s) copiée(s).")

    def paste(self) -> None:
        text = QApplication.clipboard().text()
        start_row, start_col = self.table.currentRow(), self.table.currentColumn()
        if not text or start_row < 0 or start_col < 0:
            return
        data_rows = [r for r in range(start_row, len(self._rows)) if self.action_at(r) is not None]
        vis_cols = [c for c in range(start_col, len(self._col_defs)) if not self.table.isColumnHidden(c)]
        lines = text.rstrip("\n").split("\n")
        changes = []
        for i, line in enumerate(lines):
            if i >= len(data_rows):
                break
            for j, value in enumerate(line.rstrip("\r").split("\t")):
                if j < len(vis_cols):
                    changes.append((data_rows[i], vis_cols[j], value))
        self.commit_values(changes, source="paste")

    # ========================================== actions (lignes)
    def add_action(self) -> None:
        """Insère une action après l'action sélectionnée (sinon à la fin de la phrase)."""
        phrase = self._target_phrase()
        if phrase is None:
            return
        current = self.action_at(self.table.currentRow())
        if current is not None and current in phrase.liste_actions:
            numero = current.numero_action + 1
            for a in phrase.liste_actions:
                if a.numero_action >= numero:
                    a.numero_action += 1
        else:
            numero = max((a.numero_action for a in phrase.liste_actions), default=0) + 1
        new_action = Action(numero_action=numero)
        for c in self._combattants:
            new_action.mouvements.append(Mouvement(combattant_id=c.id))
        phrase.liste_actions.append(new_action)
        self._populate_table(select_action=new_action)
        self.table.setFocus()
        self.modified.emit()

    def delete_action(self) -> None:
        row = self.table.currentRow()
        phrase, action = self._get_phrase_at_row(row), self.action_at(row)
        if action is None:
            return
        reply = QMessageBox.question(
            self, "Confirmer la suppression",
            f"Supprimer l'action numéro {action.numero_action} de la phrase {phrase.numero} ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply != QMessageBox.StandardButton.Yes:
            return
        remaining = self._sorted_actions_of(phrase)
        idx = remaining.index(action)
        phrase.liste_actions.remove(action)
        remaining.remove(action)
        for i, a in enumerate(remaining):
            a.numero_action = i + 1
        neighbour = remaining[min(idx, len(remaining) - 1)] if remaining else None
        self._populate_table(select_action=neighbour)
        self.table.setFocus()
        self.modified.emit()

    def move_action(self, delta: int) -> None:
        row = self.table.currentRow()
        phrase, action = self._get_phrase_at_row(row), self.action_at(row)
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

    # Compatibilité avec l'ancien nom des slots
    _on_add_action = add_action
    _on_delete_action = delete_action

    def _on_move_up(self) -> None:
        self.move_action(-1)

    def _on_move_down(self) -> None:
        self.move_action(+1)
