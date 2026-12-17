# -*- coding: utf-8 -*-
"""
Onglet « Chorégraphie ».

  ┌────────────────────┬──────────────────────────────────────────┐
  │ Combattants (cartes│  Phrase n° X — description               │
  │ colorées)          │  [＋ Ajouter action] [✕] [▲] [▼]          │
  ├────────────────────┤  ┌────────────────────────────────────┐  │
  │ Phrases d'armes    │  │  tableau des actions               │  │
  │ (liste)            │  │                                    │  │
  │ [＋][✕]  [▲][▼]    │  └────────────────────────────────────┘  │
  └────────────────────┴──────────────────────────────────────────┘
"""

from typing import Optional

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QListWidget, QGroupBox,
    QPushButton, QLineEdit, QLabel, QMessageBox, QInputDialog,
)
from PyQt6.QtCore import Qt, pyqtSignal

from models.phrase_darmes import PhraseDArmes
from models.projet_choregraphique import ProjetChoregraphique
from models.mouvement_options_loader import MouvementOptionsLoader
from ui.fighter_legend import FighterLegend
from ui.actions_table import ActionsTable


class TabChoregraphie(QWidget):
    modified = pyqtSignal()
    reload_csv_requested = pyqtSignal()

    def __init__(self, options: MouvementOptionsLoader, parent=None):
        super().__init__(parent)
        self._projet: Optional[ProjetChoregraphique] = None
        self._loading = False

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(splitter)

        # ---------------- Colonne gauche ----------------
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 4, 0)
        self.legend = FighterLegend()
        lv.addWidget(self.legend)

        box = QGroupBox("Phrases d'armes")
        bv = QVBoxLayout(box)
        self.list_phrases = QListWidget()
        self.list_phrases.setAlternatingRowColors(True)
        bv.addWidget(self.list_phrases, stretch=1)

        row1 = QHBoxLayout()
        self.btn_add = QPushButton("＋ Ajouter")
        self.btn_del = QPushButton("✕ Supprimer")
        row1.addWidget(self.btn_add)
        row1.addWidget(self.btn_del)
        bv.addLayout(row1)
        row2 = QHBoxLayout()
        self.btn_up = QPushButton("▲ Monter")
        self.btn_down = QPushButton("▼ Descendre")
        row2.addWidget(self.btn_up)
        row2.addWidget(self.btn_down)
        bv.addLayout(row2)
        lv.addWidget(box, stretch=1)
        splitter.addWidget(left)

        # ---------------- Colonne droite ----------------
        right = QWidget()
        rv = QVBoxLayout(right)
        rv.setContentsMargins(4, 0, 0, 0)
        head = QHBoxLayout()
        self.lbl_phrase = QLabel("Phrase —")
        self.lbl_phrase.setStyleSheet("font-weight: bold;")
        head.addWidget(self.lbl_phrase)
        self.edit_desc = QLineEdit()
        self.edit_desc.setPlaceholderText("Description de la phrase d'armes...")
        head.addWidget(self.edit_desc, stretch=1)
        self.btn_reload_csv = QPushButton("↻ Recharger le CSV")
        self.btn_reload_csv.setToolTip(
            "Relit OptionsMouvements.csv sans fermer le logiciel (F5)")
        head.addWidget(self.btn_reload_csv)
        rv.addLayout(head)

        self.actions = ActionsTable(options)
        rv.addWidget(self.actions, stretch=1)
        splitter.addWidget(right)
        splitter.setSizes([290, 900])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

        # ---------------- Signaux ----------------
        self.list_phrases.currentRowChanged.connect(self._on_phrase_selected)
        self.btn_add.clicked.connect(self._on_add)
        self.btn_del.clicked.connect(self._on_delete)
        self.btn_up.clicked.connect(lambda: self._move(-1))
        self.btn_down.clicked.connect(lambda: self._move(+1))
        self.edit_desc.textEdited.connect(self._on_desc_edited)
        self.btn_reload_csv.clicked.connect(self.reload_csv_requested.emit)
        self.actions.modified.connect(self.modified.emit)

        self._update_buttons()

    # ------------------------------------------------------------------ API
    def load(self, projet: ProjetChoregraphique) -> None:
        """Nouveau projet : tout reconstruire."""
        self._projet = projet
        self.refresh_all(select=0)

    def refresh_all(self, select: int = None) -> None:
        """Reconstruit légende, liste de phrases et tableau (combattants/CSV changés)."""
        if self._projet is None:
            return
        self.legend.set_combattants(self._projet.liste_combattants)
        self.actions.set_context(self._projet)
        self._refresh_list(select if select is not None else self.list_phrases.currentRow())

    def rebuild_table(self) -> None:
        """Après rechargement du CSV : reconstruit juste les listes déroulantes."""
        self.actions.rebuild()

    # ------------------------------------------------------------- liste
    def _phrases(self) -> list:
        return self._projet.choregraphie_sections if self._projet else []

    def _reassign_numbers(self) -> None:
        for i, p in enumerate(sorted(self._phrases(), key=lambda p: p.numero)):
            p.numero = i + 1
        self._phrases().sort(key=lambda p: p.numero)

    @staticmethod
    def _label(p: PhraseDArmes) -> str:
        desc = p.description_section.replace("\n", " ")
        return f"{p.numero}. {desc[:60]}{'…' if len(desc) > 60 else ''}"

    def _refresh_list(self, select: int) -> None:
        self._loading = True
        self.list_phrases.clear()
        for p in self._phrases():
            self.list_phrases.addItem(self._label(p))
        self._loading = False
        n = self.list_phrases.count()
        if n:
            self.list_phrases.setCurrentRow(min(max(select, 0), n - 1))
        else:
            self._on_phrase_selected(-1)

    def current_phrase(self) -> Optional[PhraseDArmes]:
        r = self.list_phrases.currentRow()
        ph = self._phrases()
        return ph[r] if 0 <= r < len(ph) else None

    def _update_buttons(self) -> None:
        r, n = self.list_phrases.currentRow(), self.list_phrases.count()
        self.btn_del.setEnabled(r >= 0)
        self.btn_up.setEnabled(r > 0)
        self.btn_down.setEnabled(0 <= r < n - 1)
        self.edit_desc.setEnabled(r >= 0)

    def _on_phrase_selected(self, row: int) -> None:
        if self._loading:
            return
        p = self.current_phrase()
        self._update_buttons()
        self._loading = True
        self.edit_desc.setStyleSheet("")
        self.edit_desc.setText(p.description_section if p else "")
        self._loading = False
        self.lbl_phrase.setText(f"Phrase {p.numero} :" if p else "Phrase —")
        self.actions.set_phrase(p)

    # ------------------------------------------------------------- CRUD
    def _on_add(self) -> None:
        if self._projet is None:
            return
        texte, ok = QInputDialog.getText(
            self, "Nouvelle phrase d'armes", "Description de la phrase d'armes :")
        if not ok:
            return
        if not texte.strip():
            QMessageBox.warning(self, "Description requise",
                                "La description de la phrase d'armes ne peut pas être vide.")
            return
        n = max((p.numero for p in self._phrases()), default=0) + 1
        self._phrases().append(PhraseDArmes(numero=n, description_section=texte.strip()))
        self._refresh_list(self.list_phrases.count())
        self.list_phrases.setCurrentRow(self.list_phrases.count() - 1)
        self.modified.emit()

    def _on_delete(self) -> None:
        p = self.current_phrase()
        if p is None:
            return
        rep = QMessageBox.question(
            self, "Confirmer la suppression",
            f"Supprimer la phrase d'armes n° {p.numero} et ses {len(p.liste_actions)} action(s) ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if rep != QMessageBox.StandardButton.Yes:
            return
        r = self.list_phrases.currentRow()
        self._phrases().remove(p)
        self._reassign_numbers()
        self._refresh_list(r)
        self.modified.emit()

    def _move(self, delta: int) -> None:
        r = self.list_phrases.currentRow()
        ph = self._phrases()
        t = r + delta
        if r < 0 or not (0 <= t < len(ph)):
            return
        ph[r].numero, ph[t].numero = ph[t].numero, ph[r].numero
        ph.sort(key=lambda p: p.numero)
        self._refresh_list(t)
        self.modified.emit()

    def _on_desc_edited(self, text: str) -> None:
        if self._loading:
            return
        p = self.current_phrase()
        if p is None:
            return
        if not text.strip():
            self.edit_desc.setStyleSheet("border: 1px solid #e53935;")
            return  # description obligatoire : on garde la dernière valeur valide
        self.edit_desc.setStyleSheet("")
        p.description_section = text
        r = self.list_phrases.currentRow()
        self._loading = True
        self.list_phrases.item(r).setText(self._label(p))
        self._loading = False
        self.modified.emit()
