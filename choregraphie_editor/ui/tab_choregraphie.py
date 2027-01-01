# -*- coding: utf-8 -*-
"""
Onglet « Chorégraphie ».

  ┌──────────────────────┬──────────────────────────────────────────┐
  │ Combattants (cartes  │  Phrase n° X — description   [↻ CSV]     │
  │ colorées = couleurs  │  [＋ Ajouter action] [✕] [▲] [▼]          │
  │ du tableau)          │  ┌────────────────────────────────────┐  │
  ├──────────────────────┤  │  tableau des actions des phrases   │  │
  │ Phrases d'armes      │  │  sélectionnées                     │  │
  │ (sélection multiple) │  │                                    │  │
  │ [＋ Ajouter][✕ Suppr]│  │                                    │  │
  │ [▲ Monter][▼ Desc.]  │  │                                    │  │
  │ [Tout afficher]      │  └────────────────────────────────────┘  │
  └──────────────────────┴──────────────────────────────────────────┘

Sélection dans la liste (Ctrl/Maj + clic pour en choisir plusieurs) :
  - une phrase  → son tableau, sa description modifiable en haut ;
  - plusieurs   → leurs actions à la suite, séparées par une ligne-titre.
"""

import copy
from typing import List, Optional

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QListWidget, QGroupBox,
    QPushButton, QLineEdit, QLabel, QMessageBox, QInputDialog, QAbstractItemView, QFrame,
)
from PyQt6.QtCore import Qt, pyqtSignal, QItemSelectionModel, QTimer, QEvent
from PyQt6.QtGui import QShortcut, QKeySequence

from models.phrase_darmes import PhraseDArmes
from models.projet_choregraphique import ProjetChoregraphique
from models.mouvement_options_loader import MouvementOptionsLoader
from ui.fighter_legend import FighterLegend
from ui.actions_table import ActionsTable
from models.lexiques import find_unknown_terms


class TabChoregraphie(QWidget):
    modified = pyqtSignal()
    reload_csv_requested = pyqtSignal()
    status_message = pyqtSignal(str)
    lexique_review_requested = pyqtSignal()     # « Voir / ajouter au lexique... »
    lexique_change_requested = pyqtSignal()     # « Changer de lexique »

    def __init__(self, options: MouvementOptionsLoader, parent=None):
        super().__init__(parent)
        self._projet: Optional[ProjetChoregraphique] = None
        self._loading = False

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(splitter)

        # ---------------- Colonne gauche : combattants / phrases ----------------
        left = QSplitter(Qt.Orientation.Vertical)
        left.setChildrenCollapsible(False)
        self.legend = FighterLegend()
        left.addWidget(self.legend)

        box = QGroupBox("Phrases d'armes")
        bv = QVBoxLayout(box)
        hint = QLabel("<small><i>Ctrl / Maj + clic pour afficher plusieurs phrases. "
                      "Alt+Page préc. / suiv. : phrase précédente / suivante.</i></small>")
        hint.setWordWrap(True)
        bv.addWidget(hint)
        self.list_phrases = QListWidget()
        self.list_phrases.setAlternatingRowColors(True)
        self.list_phrases.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        bv.addWidget(self.list_phrases, stretch=1)

        row1 = QHBoxLayout()
        self.btn_add = QPushButton("Ajouter")
        self.btn_add.setToolTip("Nouvelle phrase après la sélection (Ctrl+Maj+N)")
        self.btn_del = QPushButton("Supprimer")
        self.btn_del.setToolTip("Supprime la ou les phrases sélectionnées (Suppr dans la liste)")
        self.btn_dup = QPushButton("Dupliquer")
        self.btn_dup.setToolTip("Copie la ou les phrases sélectionnées, avec toutes leurs actions,\n"
                                "juste après la sélection (Ctrl+D)")
        row1.addWidget(self.btn_add)
        row1.addWidget(self.btn_dup)
        row1.addWidget(self.btn_del)
        bv.addLayout(row1)
        row2 = QHBoxLayout()
        self.btn_up = QPushButton("Monter")
        self.btn_up.setToolTip("Monte la phrase (Alt+Haut dans la liste)")
        self.btn_down = QPushButton("Descendre")
        self.btn_down.setToolTip("Descend la phrase (Alt+Bas dans la liste)")
        row2.addWidget(self.btn_up)
        row2.addWidget(self.btn_down)
        bv.addLayout(row2)
        self.btn_show_all = QPushButton("Afficher toutes les phrases")
        self.btn_show_all.setToolTip("Sélectionne toutes les phrases (Ctrl+A dans la liste)")
        bv.addWidget(self.btn_show_all)
        left.addWidget(box)
        left.setStretchFactor(0, 0)
        left.setStretchFactor(1, 1)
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
        self.btn_reload_csv = QPushButton("Recharger le lexique")
        self.btn_reload_csv.setToolTip(
            "Relit le fichier du lexique sans fermer le logiciel (F5)")
        head.addWidget(self.btn_reload_csv)
        rv.addLayout(head)

        # Bandeau : termes du projet absents du lexique sélectionné
        self._options = options
        self.lexique_name = ""
        self.banner = QFrame()
        self.banner.setObjectName("lexiqueBanner")
        self.banner.setStyleSheet(
            "QFrame#lexiqueBanner { background-color: #fff3cd; border: 1px solid #e0a800;"
            " border-radius: 4px; } QFrame#lexiqueBanner QLabel { color: #5c4400; }")
        bl = QHBoxLayout(self.banner)
        bl.setContentsMargins(8, 4, 8, 4)
        self.lbl_banner = QLabel("")
        self.lbl_banner.setWordWrap(True)
        bl.addWidget(self.lbl_banner, stretch=1)
        self.btn_banner_review = QPushButton("Voir / ajouter au lexique...")
        self.btn_banner_change = QPushButton("Changer de lexique")
        bl.addWidget(self.btn_banner_review)
        bl.addWidget(self.btn_banner_change)
        self.btn_banner_review.clicked.connect(self.lexique_review_requested.emit)
        self.btn_banner_change.clicked.connect(self.lexique_change_requested.emit)
        self.banner.hide()
        rv.addWidget(self.banner)

        # Barre de recherche (Ctrl+F), masquée par défaut
        self.search_bar = QFrame()
        self.search_bar.setObjectName("searchBar")
        sl = QHBoxLayout(self.search_bar)
        sl.setContentsMargins(0, 0, 0, 0)
        sl.addWidget(QLabel("Rechercher :"))
        self.edit_search = QLineEdit()
        self.edit_search.setPlaceholderText("Mouvement, zone, commentaire, description de phrase...")
        self.edit_search.setClearButtonEnabled(True)
        self.edit_search.setToolTip("Cherche dans toute la chorégraphie (toutes les phrases),\n"
                                    "sans tenir compte des majuscules ni des accents.\n"
                                    "Entrée / F3 : suivant — Maj+Entrée / Maj+F3 : précédent — Échap : fermer")
        sl.addWidget(self.edit_search, stretch=1)
        self.lbl_search = QLabel("")
        self.lbl_search.setMinimumWidth(110)
        sl.addWidget(self.lbl_search)
        self.btn_search_prev = QPushButton("Précédent")
        self.btn_search_next = QPushButton("Suivant")
        self.btn_search_close = QPushButton("Fermer")
        for b in (self.btn_search_prev, self.btn_search_next, self.btn_search_close):
            sl.addWidget(b)
        self.search_bar.hide()
        rv.addWidget(self.search_bar)
        self._search_results: list = []
        self._search_pos = -1
        self._search_dirty = True

        self.actions = ActionsTable(options)
        rv.addWidget(self.actions, stretch=1)
        splitter.addWidget(right)
        splitter.setSizes([300, 900])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

        # ---------------- Signaux ----------------
        self.list_phrases.itemSelectionChanged.connect(self._on_selection_changed)
        self.btn_add.clicked.connect(self._on_add)
        self.btn_del.clicked.connect(self._on_delete)
        self.btn_dup.clicked.connect(self._on_duplicate)
        self.btn_up.clicked.connect(lambda: self._move(-1))
        self.btn_down.clicked.connect(lambda: self._move(+1))
        self.btn_show_all.clicked.connect(self.list_phrases.selectAll)
        self.edit_desc.textEdited.connect(self._on_desc_edited)
        self.btn_reload_csv.clicked.connect(self.reload_csv_requested.emit)
        self.actions.modified.connect(self._on_actions_modified)
        self.actions.modified.connect(self._mark_search_dirty)
        self.modified.connect(self._mark_search_dirty)
        self.edit_search.textChanged.connect(self._on_search_text)
        self.edit_search.installEventFilter(self)
        self.btn_search_next.clicked.connect(lambda: self.search_step(+1))
        self.btn_search_prev.clicked.connect(lambda: self.search_step(-1))
        self.btn_search_close.clicked.connect(self.close_search)
        self.actions.status_message.connect(self.status_message.emit)

        # Filtres : légende <-> tableau
        self.legend.fighter_clicked.connect(self.actions.toggle_fighter)
        self.legend.field_toggled.connect(self.actions.set_field_visible)
        self.legend.fields_set.connect(self.actions.set_fields)
        # Différé : la légende reconstruit ses menus, à ne pas faire pendant un clic de menu
        self.actions.filters_changed.connect(lambda: QTimer.singleShot(0, self._refresh_legend))

        # Clavier de la liste des phrases (Suppr, Alt+Haut/Bas, Entrée → tableau)
        self.list_phrases.installEventFilter(self)
        self._install_shortcuts()

        self._update_buttons()

    # ------------------------------------------------------------- clavier
    def _install_shortcuts(self) -> None:
        ctx = Qt.ShortcutContext.WidgetWithChildrenShortcut

        def sc(keys, slot):
            s = QShortcut(QKeySequence(keys), self)
            s.setContext(ctx)
            s.activated.connect(slot)

        for n in range(1, 10):
            sc(f"Alt+{n}", lambda n=n: self._toggle_fighter_at(n - 1, False))
            sc(f"Alt+Shift+{n}", lambda n=n: self._toggle_fighter_at(n - 1, True))
        sc("Alt+0", self.actions.reset_filters)
        sc("Alt+PgUp", lambda: self._step_phrase(-1))
        sc("Alt+PgDown", lambda: self._step_phrase(+1))
        sc("Ctrl+Shift+N", self._on_add)
        sc("Ctrl+D", self._on_duplicate)
        sc("F3", lambda: self.search_step(+1))
        sc("Shift+F3", lambda: self.search_step(-1))
        sc("F6", self._toggle_focus)
        sc("Ctrl+E", self._focus_description)

    def _toggle_fighter_at(self, pos: int, additive: bool) -> None:
        ids = self.legend.card_ids()
        if 0 <= pos < len(ids):
            self.actions.toggle_fighter(ids[pos], additive)

    def _refresh_legend(self) -> None:
        self.legend.update_state(
            self.actions.visible_fighters(),
            {c.id: self.actions.fields_for(c.id) for c in self.actions.combattants()},
            self.actions.available_fields())

    def _step_phrase(self, delta: int) -> None:
        """Affiche seule la phrase précédente / suivante."""
        n = self.list_phrases.count()
        if not n:
            return
        rows = self._selected_rows()
        cur = (rows[0] if delta < 0 else rows[-1]) if rows else -1
        target = min(max(cur + delta, 0), n - 1)
        self._refresh_list([target])
        self.status_message.emit(f"Phrase {target + 1} / {n}")

    def _toggle_focus(self) -> None:
        """F6 : passe de la liste des phrases au tableau et inversement."""
        if self.actions.table.hasFocus() or self.actions.table.isAncestorOf(self.focusWidget()):
            self.list_phrases.setFocus()
        else:
            self._focus_table()

    def _focus_table(self) -> None:
        t = self.actions.table
        t.setFocus()
        if t.currentRow() < 0:
            for row in range(t.rowCount()):
                if self.actions.action_at(row) is not None:
                    t.setCurrentCell(row, self.actions._first_visible_col())
                    break

    def _focus_description(self) -> None:
        if self.edit_desc.isEnabled():
            self.edit_desc.setFocus()
            self.edit_desc.selectAll()

    def eventFilter(self, obj, event):
        if obj is getattr(self, "edit_search", None) and event.type() == QEvent.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
                self.search_step(-1 if shift else +1, keep_focus=True)
                return True
            if event.key() == Qt.Key.Key_Escape:
                self.close_search()
                return True
        if obj is self.list_phrases and event.type() == QEvent.Type.KeyPress:
            k, mods = event.key(), event.modifiers()
            alt = mods & Qt.KeyboardModifier.AltModifier
            if k == Qt.Key.Key_Delete and not mods:
                self._on_delete()
                return True
            if alt and k == Qt.Key.Key_Up:
                self._move(-1)
                return True
            if alt and k == Qt.Key.Key_Down:
                self._move(+1)
                return True
            if k in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self._focus_table()
                return True
        return super().eventFilter(obj, event)

    # ------------------------------------------------------------------ API
    def load(self, projet: ProjetChoregraphique) -> None:
        """Nouveau projet : tout reconstruire."""
        self._projet = projet
        self.refresh_all(select=[0])

    def refresh_all(self, select: Optional[List[int]] = None) -> None:
        """Reconstruit légende, liste de phrases et tableau (combattants/CSV changés)."""
        if self._projet is None:
            return
        self.legend.set_combattants(self._projet.liste_combattants)
        self.actions.set_context(self._projet)
        self._refresh_list(select if select is not None else self._selected_rows())
        self.update_banner()

    def rebuild_table(self) -> None:
        """Après rechargement du CSV : reconstruit juste les listes déroulantes."""
        self.actions.rebuild()
        self.update_banner()

    # ----------------------------------------------------- termes inconnus
    def unknown_terms(self) -> list:
        return find_unknown_terms(self._projet, self._options) if self._projet else []

    def update_banner(self) -> list:
        """Affiche / masque le bandeau des termes absents du lexique. Retourne la liste."""
        unknown = self.unknown_terms()
        if unknown:
            n = len(unknown)
            apercu = ", ".join(f"« {t} »" for _, t, _ in unknown[:4]) + (" ..." if n > 4 else "")
            self.lbl_banner.setText(
                f"<b>{n} terme{'s' if n > 1 else ''} du projet absent{'s' if n > 1 else ''} "
                f"du lexique « {self.lexique_name} »</b> (cases encadrées en rouge) : {apercu}")
        self.banner.setVisible(bool(unknown))
        return unknown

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
        nb = len(p.liste_actions)
        return f"{p.numero}. {desc[:60]}{'…' if len(desc) > 60 else ''}  ({nb})"

    def _selected_rows(self) -> List[int]:
        return sorted(self.list_phrases.row(it) for it in self.list_phrases.selectedItems())

    def _selected_phrases(self) -> List[PhraseDArmes]:
        ph = self._phrases()
        return [ph[r] for r in self._selected_rows() if 0 <= r < len(ph)]

    def _refresh_list(self, select: List[int]) -> None:
        """Recharge la liste puis sélectionne les lignes demandées (bornées)."""
        self._loading = True
        self.list_phrases.clear()
        for p in self._phrases():
            self.list_phrases.addItem(self._label(p))
        n = self.list_phrases.count()
        rows = sorted({min(max(r, 0), n - 1) for r in select}) if n else []
        if n and not rows:
            rows = [0]
        for r in rows:
            self.list_phrases.item(r).setSelected(True)
        if rows:
            # Déplace le curseur sans toucher à la sélection déjà posée
            self.list_phrases.setCurrentRow(rows[-1], QItemSelectionModel.SelectionFlag.NoUpdate)
        self._loading = False
        self._on_selection_changed()

    def current_phrase(self) -> Optional[PhraseDArmes]:
        """Phrase éditée en haut à droite : seulement si UNE phrase est sélectionnée."""
        sel = self._selected_phrases()
        return sel[0] if len(sel) == 1 else None

    def _update_buttons(self) -> None:
        rows, n = self._selected_rows(), self.list_phrases.count()
        single = len(rows) == 1
        self.btn_del.setEnabled(bool(rows))
        self.btn_dup.setEnabled(bool(rows))
        self.btn_up.setEnabled(single and rows[0] > 0)
        self.btn_down.setEnabled(single and rows[0] < n - 1)
        self.btn_show_all.setEnabled(n > 1 and len(rows) < n)
        self.edit_desc.setEnabled(single)

    def _on_selection_changed(self) -> None:
        if self._loading:
            return
        self._update_buttons()
        sel = self._selected_phrases()
        p = sel[0] if len(sel) == 1 else None
        self._loading = True
        self.edit_desc.setStyleSheet("")
        self.edit_desc.setText(p.description_section if p else "")
        self.edit_desc.setPlaceholderText(
            "Description de la phrase d'armes..." if len(sel) <= 1
            else "Sélectionnez une seule phrase pour modifier sa description")
        self._loading = False
        if p is not None:
            self.lbl_phrase.setText(f"Phrase {p.numero} :")
        elif sel:
            self.lbl_phrase.setText(
                f"Phrases {', '.join(str(x.numero) for x in sel)}" if len(sel) <= 6
                else f"{len(sel)} phrases")
        else:
            self.lbl_phrase.setText("Phrase —")
        self.actions.set_phrases(sel)

    def _on_actions_modified(self) -> None:
        """Une action a été ajoutée/supprimée : met à jour le compteur dans la liste."""
        self._loading = True
        for r, p in enumerate(self._phrases()):
            it = self.list_phrases.item(r)
            if it is not None:
                it.setText(self._label(p))
        self._loading = False
        self.update_banner()
        self.modified.emit()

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
        sel = self._selected_rows()
        # Insérée juste après la dernière phrase sélectionnée (ou à la fin)
        pos = (sel[-1] + 1) if sel else len(self._phrases())
        self._phrases().insert(pos, PhraseDArmes(numero=0, description_section=texte.strip()))
        for i, p in enumerate(self._phrases()):
            p.numero = i + 1
        self._refresh_list([pos])
        self.modified.emit()

    # ------------------------------------------------------------ recherche
    def open_search(self) -> None:
        """Ctrl+F : affiche la barre de recherche (texte sélectionné pour retaper directement)."""
        self.search_bar.show()
        self.edit_search.setFocus()
        self.edit_search.selectAll()
        self._mark_search_dirty()
        self._update_search_label()

    def close_search(self) -> None:
        self.search_bar.hide()
        self.actions.table.setFocus()

    def _mark_search_dirty(self, *_) -> None:
        self._search_dirty = True

    def _on_search_text(self, _text: str) -> None:
        self._search_dirty = True
        self._search_pos = -1
        if self.edit_search.text().strip():
            self.search_step(+1, keep_focus=True)
        else:
            self._search_results = []
            self._update_search_label()

    def _refresh_search(self) -> None:
        if self._search_dirty:
            self._search_results = self.actions.find_all(self.edit_search.text())
            self._search_pos = min(self._search_pos, len(self._search_results) - 1)
            self._search_dirty = False

    def _update_search_label(self) -> None:
        n = len(self._search_results)
        if not self.edit_search.text().strip():
            self.lbl_search.setText("")
            self.edit_search.setStyleSheet("")
        elif n == 0:
            self.lbl_search.setText("Aucun résultat")
            self.edit_search.setStyleSheet("QLineEdit { border: 1px solid #d32f2f; }")
        else:
            self.lbl_search.setText(f"{self._search_pos + 1} / {n}" if self._search_pos >= 0 else f"{n} résultat(s)")
            self.edit_search.setStyleSheet("")
        for b in (self.btn_search_prev, self.btn_search_next):
            b.setEnabled(n > 0)

    def search_step(self, delta: int, keep_focus: bool = False) -> None:
        """Va au résultat suivant (+1) ou précédent (-1), en bouclant."""
        if not self.search_bar.isVisible():
            self.open_search()
            return
        self._refresh_search()
        n = len(self._search_results)
        if n == 0:
            self._update_search_label()
            return
        self._search_pos = (self._search_pos + delta) % n if self._search_pos >= 0 else (0 if delta > 0 else n - 1)
        self._update_search_label()
        phrase, action, cid, field = self._search_results[self._search_pos]
        idx = self._phrases().index(phrase)
        if idx not in self._selected_rows():
            self._refresh_list([idx])
        if action is None:
            start = self._fold_index(phrase.description_section, self.edit_search.text())
            if self.current_phrase() is phrase and start >= 0:
                self.edit_desc.setSelection(start, len(self.edit_search.text().strip()))
            self.list_phrases.scrollToItem(self.list_phrases.item(idx))
        else:
            self.actions.locate(action, cid, field)
        if keep_focus or self.edit_search.hasFocus():
            self.edit_search.setFocus()

    @staticmethod
    def _fold_index(text: str, needle: str) -> int:
        from ui.actions_table import _fold
        return _fold(text).find(_fold(needle.strip()))

    def _on_duplicate(self) -> None:
        """Copie les phrases sélectionnées (actions et mouvements compris) après la sélection."""
        sel = self._selected_phrases()
        if not sel or self._projet is None:
            return
        pos = self._selected_rows()[-1] + 1
        copies = []
        for p in sel:
            c = copy.deepcopy(p)
            c.description_section = f"{p.description_section} (copie)"
            copies.append(c)
        self._phrases()[pos:pos] = copies
        self._reassign_numbers()
        self._refresh_list(list(range(pos, pos + len(copies))))
        self.modified.emit()

    def _on_delete(self) -> None:
        sel = self._selected_phrases()
        if not sel:
            return
        if len(sel) == 1:
            p = sel[0]
            msg = (f"Supprimer la phrase d'armes n° {p.numero} "
                   f"et ses {len(p.liste_actions)} action(s) ?")
        else:
            nb_actions = sum(len(p.liste_actions) for p in sel)
            msg = (f"Supprimer les {len(sel)} phrases d'armes sélectionnées "
                   f"({', '.join(str(p.numero) for p in sel)}) "
                   f"et leurs {nb_actions} action(s) ?")
        rep = QMessageBox.question(
            self, "Confirmer la suppression", msg,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if rep != QMessageBox.StandardButton.Yes:
            return
        first = self._selected_rows()[0]
        for p in sel:
            self._phrases().remove(p)
        self._reassign_numbers()
        self._refresh_list([first])
        self.modified.emit()

    def _move(self, delta: int) -> None:
        rows = self._selected_rows()
        if len(rows) != 1:
            return
        r = rows[0]
        ph = self._phrases()
        t = r + delta
        if not (0 <= t < len(ph)):
            return
        ph[r].numero, ph[t].numero = ph[t].numero, ph[r].numero
        ph.sort(key=lambda p: p.numero)
        self._refresh_list([t])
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
        r = self._phrases().index(p)
        self._loading = True
        self.list_phrases.item(r).setText(self._label(p))
        self._loading = False
        self.modified.emit()
