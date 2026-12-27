# -*- coding: utf-8 -*-
"""
Onglets « Combattants » et « Assistants » : liste à gauche, fiche à droite.

Les modifications de la fiche sont appliquées immédiatement (plus de fenêtre
« Valider et fermer »). Les champs obligatoires (*) refusent d'être vides :
la dernière valeur valide est conservée et le champ est surligné.
"""

from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QFormLayout, QListWidget, QLineEdit,
    QCheckBox, QPushButton, QLabel, QGroupBox, QMessageBox,
)
from PyQt6.QtCore import Qt, pyqtSignal

from models.combattant import Combattant
from models.assistant import Assistant
from models.projet_choregraphique import ProjetChoregraphique

_ERR = "border: 1px solid #e53935;"


class _TabListeFiche(QWidget):
    """Base : liste + boutons Ajouter/Supprimer/Monter/Descendre + fiche."""

    modified = pyqtSignal()

    def __init__(self, titre_liste: str, titre_fiche: str, parent=None):
        super().__init__(parent)
        self._projet = None
        self._loading = False

        root = QHBoxLayout(self)

        left = QGroupBox(titre_liste)
        lv = QVBoxLayout(left)
        self.liste = QListWidget()
        lv.addWidget(self.liste, stretch=1)
        row = QHBoxLayout()
        self.btn_add = QPushButton("Ajouter")
        self.btn_del = QPushButton("Supprimer")
        self.btn_up = QPushButton("Monter")
        self.btn_down = QPushButton("Descendre")
        self.btn_up.setToolTip("Monter")
        self.btn_down.setToolTip("Descendre")
        for b in (self.btn_add, self.btn_del, self.btn_up, self.btn_down):
            row.addWidget(b)
        lv.addLayout(row)
        left.setMaximumWidth(360)
        root.addWidget(left, stretch=1)

        self.fiche = QGroupBox(titre_fiche)
        self.form = QFormLayout(self.fiche)
        root.addWidget(self.fiche, stretch=2)
        self._build_form()

        self.liste.currentRowChanged.connect(self._on_row_changed)
        self.btn_add.clicked.connect(self._on_add)
        self.btn_del.clicked.connect(self._on_delete)
        self.btn_up.clicked.connect(lambda: self._move(-1))
        self.btn_down.clicked.connect(lambda: self._move(+1))

    # -- à surcharger ------------------------------------------------------
    def _items(self) -> list: raise NotImplementedError
    def _build_form(self) -> None: raise NotImplementedError
    def _show_item(self, item) -> None: raise NotImplementedError
    def _new_item(self): raise NotImplementedError
    def _before_delete(self, item) -> bool: return True
    def _label(self, item) -> str: return str(item)

    # -- commun ------------------------------------------------------------
    def load(self, projet: ProjetChoregraphique, select: int = 0) -> None:
        self._projet = projet
        self.refresh(select)

    def refresh(self, select: int = None) -> None:
        if select is None:
            select = self.liste.currentRow()
        self._loading = True
        self.liste.clear()
        for it in self._items():
            self.liste.addItem(self._label(it))
        self._loading = False
        n = self.liste.count()
        if n:
            self.liste.setCurrentRow(min(max(select, 0), n - 1))
        else:
            self._on_row_changed(-1)

    def current_item(self):
        r = self.liste.currentRow()
        items = self._items()
        return items[r] if 0 <= r < len(items) else None

    def _update_buttons(self):
        r, n = self.liste.currentRow(), self.liste.count()
        self.btn_del.setEnabled(r >= 0)
        self.btn_up.setEnabled(r > 0)
        self.btn_down.setEnabled(0 <= r < n - 1)
        self.fiche.setEnabled(r >= 0)

    def _on_row_changed(self, row: int) -> None:
        if self._loading:
            return
        self._update_buttons()
        item = self.current_item()
        self._loading = True
        try:
            self._show_item(item)
        finally:
            self._loading = False

    def _item_edited(self) -> None:
        """À appeler après modification d'un attribut : rafraîchit le libellé."""
        r = self.liste.currentRow()
        it = self.current_item()
        if it is None:
            return
        self._loading = True
        self.liste.item(r).setText(self._label(it))
        self._loading = False
        self.modified.emit()

    def _on_add(self) -> None:
        self._items().append(self._new_item())
        self.refresh(self.liste.count())  # sélectionne le dernier
        self.liste.setCurrentRow(self.liste.count() - 1)
        self.modified.emit()

    def _on_delete(self) -> None:
        it = self.current_item()
        if it is None:
            return
        if not self._before_delete(it):
            return
        r = self.liste.currentRow()
        self._items().remove(it)
        self.refresh(r)
        self.modified.emit()

    def _move(self, delta: int) -> None:
        r = self.liste.currentRow()
        items = self._items()
        t = r + delta
        if r < 0 or not (0 <= t < len(items)):
            return
        items[r], items[t] = items[t], items[r]
        self.refresh(t)
        self.modified.emit()

    # -- champ texte obligatoire ------------------------------------------
    def _text_field(self, attr: str, placeholder: str, required: bool = False) -> QLineEdit:
        e = QLineEdit()
        e.setPlaceholderText(placeholder)

        def on_edit(text, a=attr, ed=e, req=required):
            if self._loading:
                return
            it = self.current_item()
            if it is None:
                return
            if req and not text.strip():
                ed.setStyleSheet(_ERR)      # refusé : valeur valide précédente conservée
                return
            ed.setStyleSheet("")
            setattr(it, a, text.strip() if req else text)
            self._item_edited()

        e.textEdited.connect(on_edit)
        return e


class TabCombattants(_TabListeFiche):
    def __init__(self, parent=None):
        super().__init__("Combattants / Chorégraphe", "Fiche du combattant", parent)

    def _items(self): return self._projet.liste_combattants if self._projet else []

    def _build_form(self):
        self.lbl_id = QLabel("—")
        self.e_nom = self._text_field("nom", "Nom de famille...", True)
        self.e_prenom = self._text_field("prenom", "Prénom...", True)
        self.e_lic = self._text_field("numero_licence", "Numéro de licence FFE...")
        self.chk_cap = QCheckBox("Capitaine / chorégraphe")
        self.chk_cap.toggled.connect(self._cap_toggled)
        self.form.addRow("ID (auto) :", self.lbl_id)
        self.form.addRow("Nom * :", self.e_nom)
        self.form.addRow("Prénom * :", self.e_prenom)
        self.form.addRow("Licence :", self.e_lic)
        self.form.addRow("Capitaine :", self.chk_cap)

    def _cap_toggled(self, v: bool):
        if self._loading:
            return
        it = self.current_item()
        if it is not None:
            it.capitaine = v
            self._item_edited()

    def _show_item(self, c):
        for e in (self.e_nom, self.e_prenom):
            e.setStyleSheet("")
        if c is None:
            self.lbl_id.setText("—")
            for e in (self.e_nom, self.e_prenom, self.e_lic):
                e.clear()
            self.chk_cap.setChecked(False)
            return
        self.lbl_id.setText(str(c.id))
        self.e_nom.setText(c.nom)
        self.e_prenom.setText(c.prenom)
        self.e_lic.setText(c.numero_licence)
        self.chk_cap.setChecked(c.capitaine)

    def _new_item(self):
        # Même règle qu'avant : max(ID) + 1
        new_id = max((c.id for c in self._items()), default=0) + 1
        return Combattant(id=new_id, nom="Nom", prenom="Prénom")

    def _before_delete(self, c) -> bool:
        rep = QMessageBox.question(
            self, "Confirmer la suppression",
            f"Supprimer le combattant « {c} » ?\n\n"
            "Ses mouvements dans les phrases d'armes seront aussi supprimés, "
            "et les cibles qui le visaient seront remises à « Aucune ».",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if rep != QMessageBox.StandardButton.Yes:
            return False
        # Nettoyage : évite des mouvements orphelins (et un ID réutilisé plus tard
        # qui hériterait des anciens mouvements).
        for phrase in self._projet.choregraphie_sections:
            for action in phrase.liste_actions:
                action.mouvements = [m for m in action.mouvements if m.combattant_id != c.id]
                for m in action.mouvements:
                    if m.cible_main_droite_id == c.id:
                        m.cible_main_droite_id = 0
                    if m.cible_main_gauche_id == c.id:
                        m.cible_main_gauche_id = 0
        return True


class TabAssistants(_TabListeFiche):
    def __init__(self, parent=None):
        super().__init__("Assistants / Figurants", "Fiche de l'assistant", parent)

    def _items(self): return self._projet.liste_assistants if self._projet else []

    def _build_form(self):
        self.e_nom = self._text_field("nom", "Nom de famille...", True)
        self.e_prenom = self._text_field("prenom", "Prénom...", True)
        self.e_lic = self._text_field("numero_licence", "Numéro de licence FFE...")
        self.e_role = self._text_field("role", "Ex: Narrateur, Figurant, Éclairagiste...")
        self.form.addRow("Nom * :", self.e_nom)
        self.form.addRow("Prénom * :", self.e_prenom)
        self.form.addRow("Licence :", self.e_lic)
        self.form.addRow("Rôle :", self.e_role)

    def _show_item(self, a):
        for e in (self.e_nom, self.e_prenom):
            e.setStyleSheet("")
        if a is None:
            for e in (self.e_nom, self.e_prenom, self.e_lic, self.e_role):
                e.clear()
            return
        self.e_nom.setText(a.nom)
        self.e_prenom.setText(a.prenom)
        self.e_lic.setText(a.numero_licence)
        self.e_role.setText(a.role)

    def _new_item(self):
        return Assistant(nom="Nom", prenom="Prénom")
