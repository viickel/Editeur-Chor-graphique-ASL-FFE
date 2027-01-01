# -*- coding: utf-8 -*-
"""Onglet « Projet » : titre, durées, club, catégorie, intrigue (Markdown)."""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QLabel, QLineEdit, QTextEdit,
    QCheckBox, QGroupBox,
)
from PyQt6.QtCore import pyqtSignal
from ui.markdown_editor import MarkdownEditor
from ui import themes

from models.projet_choregraphique import ProjetChoregraphique


class TabProjet(QWidget):
    modified = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._projet = None
        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        group = QGroupBox("Informations du projet")
        grid = QGridLayout(group)
        grid.setSpacing(6)

        grid.addWidget(QLabel("Titre :"), 0, 0)
        self.edit_titre = QLineEdit()
        self.edit_titre.setPlaceholderText("Titre de la chorégraphie...")
        grid.addWidget(self.edit_titre, 0, 1)

        grid.addWidget(QLabel("Durée :"), 0, 2)
        self.edit_duree = QLineEdit()
        self.edit_duree.setPlaceholderText("ex. : 210s")
        self.edit_duree.setToolTip("Durée totale, en secondes (ex. 210s) ou en minutes (03m:30s).\n"
                                   "Texte libre : les limites dépendent du règlement en vigueur.")
        self.edit_duree.setMaximumWidth(100)
        grid.addWidget(self.edit_duree, 0, 3)

        grid.addWidget(QLabel("Durée d'opposition :"), 0, 4)
        self.edit_duree_opposition = QLineEdit()
        self.edit_duree_opposition.setPlaceholderText("ex. : 150s")
        self.edit_duree_opposition.setToolTip("Temps d'opposition, en secondes (ex. 150s) ou en minutes (02m:30s).")
        self.edit_duree_opposition.setMaximumWidth(100)
        grid.addWidget(self.edit_duree_opposition, 0, 5)

        grid.addWidget(QLabel("Club :"), 1, 0)
        self.edit_nom_club = QLineEdit()
        self.edit_nom_club.setPlaceholderText("Nom du club...")
        grid.addWidget(self.edit_nom_club, 1, 1)

        self.chk_mouvement_ensemble = QCheckBox("Mouvement d'ensemble")
        grid.addWidget(self.chk_mouvement_ensemble, 1, 2, 1, 2)

        self.lbl_categorie = QLabel("Catégorie : —")
        self.lbl_categorie.setStyleSheet("font-weight: bold;")
        grid.addWidget(self.lbl_categorie, 1, 4, 1, 2)
        grid.setColumnStretch(1, 3)
        layout.addWidget(group)

        box = QGroupBox("Information (intrigue, musiques ...)")
        v = QVBoxLayout(box)
        self.edit_intrigue = MarkdownEditor(colors=themes.markdown_colors())
        self.edit_intrigue.setPlaceholderText(
            "Décrivez l'intrigue de la chorégraphie, les musiques et toutes les "
            "informations pertinentes...\n\n"
            "Mise en forme possible (Markdown) : # Titre, **gras**, *italique*, - liste, "
            "1. liste numérotée, > citation, [lien](https://...)\n"
            "ou avec les boutons ci-dessus, le clic droit, Ctrl+B / Ctrl+I / Ctrl+K.")
        v.addWidget(self.edit_intrigue)
        layout.addWidget(box, stretch=1)

        for w in (self.edit_titre, self.edit_duree, self.edit_duree_opposition, self.edit_nom_club):
            w.textChanged.connect(self._changed)
        self.edit_intrigue.textChanged.connect(self._changed)
        self.chk_mouvement_ensemble.toggled.connect(self._ensemble_toggled)

    def refresh_theme(self) -> None:
        """Le thème a changé : couleurs de la coloration Markdown."""
        self.edit_intrigue.set_colors(themes.markdown_colors())

    def _changed(self, *_):
        if self._projet is not None and not self._loading:
            self.collect()
            self.modified.emit()

    _loading = False

    def _ensemble_toggled(self, checked: bool):
        if self._projet is None or self._loading:
            return
        self._projet.is_mouvement_ensemble = checked
        self.update_categorie()
        self.modified.emit()

    def load(self, projet: ProjetChoregraphique) -> None:
        """Affiche le projet dans les champs (sans déclencher « modifié »)."""
        self._projet = projet
        self._loading = True
        try:
            self.edit_titre.setText(projet.titre)
            self.edit_intrigue.setPlainText(projet.intrigue)
            self.edit_duree.setText(projet.duree)
            self.edit_duree_opposition.setText(projet.duree_opposition)
            self.edit_nom_club.setText(projet.nom_du_club)
            self.chk_mouvement_ensemble.setChecked(projet.is_mouvement_ensemble)
        finally:
            self._loading = False
        self.update_categorie()

    def collect(self) -> None:
        """Écrit les champs dans le projet."""
        p = self._projet
        if p is None:
            return
        p.titre = self.edit_titre.text()
        p.intrigue = self.edit_intrigue.toPlainText()
        p.duree = self.edit_duree.text()
        p.duree_opposition = self.edit_duree_opposition.text()
        p.nom_du_club = self.edit_nom_club.text()
        p.is_mouvement_ensemble = self.chk_mouvement_ensemble.isChecked()

    def update_categorie(self) -> None:
        p = self._projet
        if p is None:
            return
        p.is_mouvement_ensemble = self.chk_mouvement_ensemble.isChecked()
        self.lbl_categorie.setText(f"Catégorie : {p.calculer_categorie()}")
        self.chk_mouvement_ensemble.setVisible(len(p.liste_combattants) > 2)
