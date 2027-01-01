# -*- coding: utf-8 -*-
"""
Fenêtre « Termes absents du lexique ».

Liste les termes du projet qui ne sont pas dans le lexique sélectionné et propose,
pour chacun : l'ajouter au lexique en cours, le remplacer par un terme du lexique
(faute de frappe, autre orthographe), ou le laisser tel quel.

Si la personne s'est trompée de lexique, le bouton « Choisir un autre lexique »
ferme la fenêtre sans rien modifier.
"""

from typing import Dict, List, Tuple

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QComboBox, QPushButton, QHeaderView, QAbstractItemView, QCompleter,
)
from PyQt6.QtCore import Qt

from models.lexiques import KIND_LABELS

ADD, REPLACE, KEEP = "Ajouter au lexique", "Remplacer par...", "Laisser tel quel"


class TermesInconnusDialog(QDialog):
    """Résultat après exec() : `choice` = 'apply' | 'change_lexique' | None."""

    def __init__(self, unknown: List[Tuple[str, str, int]], lexique: str,
                 options_by_kind: Dict[str, List[str]], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Termes absents du lexique")
        self.resize(820, 460)
        self.choice = None
        self._unknown = unknown

        lay = QVBoxLayout(self)
        n = len(unknown)
        intro = QLabel(
            f"<b>Ce projet contient {n} terme{'s' if n > 1 else ''} absent{'s' if n > 1 else ''} "
            f"du lexique « {lexique} ».</b><br>"
            "Ils restent affichés et enregistrés tels quels, et sont encadrés en rouge dans le tableau.<br>"
            "Pour chacun, choisissez de l'<b>ajouter au lexique</b>, de le <b>remplacer</b> par un "
            "terme du lexique (faute de frappe, autre orthographe) ou de le <b>laisser tel quel</b>.<br>"
            "<i>Mauvais lexique sélectionné ? Utilisez « Choisir un autre lexique ».</i>")
        intro.setWordWrap(True)
        lay.addWidget(intro)

        self.table = QTableWidget(n, 5)
        self.table.setHorizontalHeaderLabels(["Colonne", "Terme", "Utilisations", "Action", "Remplacer par"])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self._actions: List[QComboBox] = []
        self._replace: List[QComboBox] = []
        for row, (kind, term, count) in enumerate(unknown):
            for col, text in enumerate((KIND_LABELS[kind], term, str(count))):
                it = QTableWidgetItem(text)
                it.setFlags(Qt.ItemFlag.ItemIsEnabled)
                if col == 2:
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, col, it)
            act = QComboBox()
            act.addItems([ADD, REPLACE, KEEP])
            rep = QComboBox()
            rep.setEditable(True)
            rep.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
            opts = options_by_kind.get(kind, [])
            rep.addItems([""] + opts)
            comp = QCompleter(opts, rep)
            comp.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
            comp.setFilterMode(Qt.MatchFlag.MatchContains)
            rep.setCompleter(comp)
            rep.setEnabled(False)
            act.currentTextChanged.connect(lambda t, r=rep: (r.setEnabled(t == REPLACE),
                                                             t == REPLACE and r.setFocus()))
            rep.currentTextChanged.connect(self._update_ok)
            act.currentTextChanged.connect(self._update_ok)
            self.table.setCellWidget(row, 3, act)
            self.table.setCellWidget(row, 4, rep)
            self._actions.append(act)
            self._replace.append(rep)
        self.table.resizeColumnsToContents()
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        lay.addWidget(self.table, stretch=1)

        quick = QHBoxLayout()
        quick.addWidget(QLabel("Pour tous :"))
        for label in (ADD, KEEP):
            b = QPushButton(label)
            b.clicked.connect(lambda _=False, l=label: [a.setCurrentText(l) for a in self._actions])
            quick.addWidget(b)
        quick.addStretch()
        lay.addLayout(quick)

        self.lbl_warn = QLabel("")
        self.lbl_warn.setStyleSheet("color: #d32f2f;")
        lay.addWidget(self.lbl_warn)

        btns = QHBoxLayout()
        self.btn_other = QPushButton("Choisir un autre lexique")
        self.btn_other.setToolTip("Ferme cette fenêtre sans rien modifier et ouvre la liste des lexiques")
        btns.addWidget(self.btn_other)
        btns.addStretch()
        self.btn_cancel = QPushButton("Plus tard")
        self.btn_ok = QPushButton(f"Appliquer au lexique « {lexique} »")
        self.btn_ok.setProperty("success", "true")
        self.btn_ok.setDefault(True)
        btns.addWidget(self.btn_cancel)
        btns.addWidget(self.btn_ok)
        lay.addLayout(btns)

        self.btn_other.clicked.connect(lambda: self._finish("change_lexique"))
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_ok.clicked.connect(lambda: self._finish("apply"))
        self._options = options_by_kind
        self._update_ok()

    def _update_ok(self, *_):
        bad = [self._unknown[i][1] for i, (a, r) in enumerate(zip(self._actions, self._replace))
               if a.currentText() == REPLACE and r.currentText().strip()
               not in self._options.get(self._unknown[i][0], [])]
        self.btn_ok.setEnabled(not bad)
        self.lbl_warn.setText(
            "Choisissez un terme du lexique pour : " + ", ".join(f"« {b} »" for b in bad) if bad else "")

    def _finish(self, choice: str):
        self.choice = choice
        self.accept()

    def result_lists(self) -> Tuple[Dict[str, List[str]], List[Tuple[str, str, str]]]:
        """(termes à ajouter par colonne, [(colonne, ancien, nouveau)] à remplacer)."""
        to_add: Dict[str, List[str]] = {}
        to_replace = []
        for (kind, term, _), act, rep in zip(self._unknown, self._actions, self._replace):
            if act.currentText() == ADD:
                to_add.setdefault(kind, []).append(term)
            elif act.currentText() == REPLACE and rep.currentText().strip():
                to_replace.append((kind, term, rep.currentText().strip()))
        return to_add, to_replace
