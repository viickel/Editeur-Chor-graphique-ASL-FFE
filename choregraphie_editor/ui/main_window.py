# -*- coding: utf-8 -*-
"""
Fenêtre principale de l'éditeur chorégraphique.

Équivalent de Form1.vb dans le projet VB.NET original.

Interface à onglets : Projet / Combattants / Assistants / Chorégraphie.
Plus aucune fenêtre modale pour l'édition : tout se fait dans les onglets.
"""

import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QGroupBox, QMessageBox,
    QFileDialog, QStatusBar, QFrame, QTabWidget
)
from PyQt6.QtCore import Qt, pyqtSlot, QUrl
from PyQt6.QtGui import QCloseEvent, QAction, QDesktopServices

from models.projet_choregraphique import ProjetChoregraphique
from serialization.xml_serializer import XmlSerializer
from export.pdf_exporter import PdfExporter
from models.mouvement_options_loader import MouvementOptionsLoader
from ui.tab_projet import TabProjet
from ui.tab_participants import TabCombattants, TabAssistants
from ui.tab_choregraphie import TabChoregraphie


class MainWindow(QMainWindow):
    """
    Fenêtre principale de l'application.

    Contient le formulaire principal du projet (titre, intrigue, durée, club),
    les listes des combattants et assistants, ainsi que les boutons d'action.
    """

    def __init__(self):
        super().__init__()

        # --- État de l'application ---
        # Projet actuellement ouvert
        self._current_projet: ProjetChoregraphique = ProjetChoregraphique()
        # Chemin du fichier en cours (vide si nouveau projet)
        self._current_file_path: str = ""
        # Indicateur de modifications non sauvegardées
        self._is_dirty: bool = False

        # Construire l'interface
        self._build_ui()
        self._build_menu()
        self._connect_signals()

        # Charger un projet vide au démarrage
        self._new_project(confirm=False)

        self.setMinimumSize(1000, 640)
        self.resize(1300, 760)

    # =========================================================================
    # CONSTRUCTION DE L'INTERFACE
    # =========================================================================

    def _build_ui(self) -> None:
        """Barre de fichier + onglets + barre de statut."""
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(10, 10, 10, 10)

        main_layout.addWidget(self._build_file_toolbar())

        # Liste des options (CSV) partagée par toute l'application, rechargeable à chaud
        self._options = MouvementOptionsLoader()

        self.tabs = QTabWidget()
        self.tab_projet = TabProjet()
        self.tab_combattants = TabCombattants()
        self.tab_assistants = TabAssistants()
        self.tab_chore = TabChoregraphie(self._options)
        self.tabs.addTab(self.tab_projet, "Projet")
        self.tabs.addTab(self.tab_combattants, "Combattants")
        self.tabs.addTab(self.tab_assistants, "Assistants")
        self.tabs.addTab(self.tab_chore, "Chorégraphie")
        for i in range(self.tabs.count()):
            self.tabs.setTabToolTip(i, f"Ctrl+{i + 1}")
        main_layout.addWidget(self.tabs, stretch=1)

        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)
        self._status_bar.showMessage("Prêt")

    def _build_file_toolbar(self) -> QGroupBox:
        """Construit la barre de boutons Nouveau/Ouvrir/Enregistrer/PDF."""
        group = QGroupBox("Fichier et export")
        layout = QHBoxLayout(group)
        layout.setSpacing(6)

        self.btn_new = QPushButton("Nouveau")
        self.btn_open = QPushButton("Ouvrir")
        self.btn_save = QPushButton("Enregistrer")
        self.btn_save_as = QPushButton("Enregistrer sous")

        # Séparateur visuel
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setFrameShadow(QFrame.Shadow.Sunken)

        # Export PDF
        self.combo_page_size = QComboBox()
        self.combo_page_size.addItems(["A4 Paysage", "A4 Portrait", "A3 Paysage", "A3 Portrait"])
        self.btn_generate_pdf = QPushButton("Générer PDF")
        self.btn_generate_pdf.setProperty("success", "true")
        self.btn_generate_pdf.style().unpolish(self.btn_generate_pdf)
        self.btn_generate_pdf.style().polish(self.btn_generate_pdf)

        layout.addWidget(self.btn_new)
        layout.addWidget(self.btn_open)
        layout.addWidget(self.btn_save)
        layout.addWidget(self.btn_save_as)
        layout.addWidget(sep)
        layout.addWidget(QLabel("Format :"))
        layout.addWidget(self.combo_page_size)
        layout.addWidget(self.btn_generate_pdf)
        layout.addStretch()

        return group

    def _build_menu(self) -> None:
        """Construit la barre de menus."""
        menubar = self.menuBar()

        # Menu Fichier
        menu_fichier = menubar.addMenu("Fichier")

        action_nouveau = QAction("Nouveau", self)
        action_nouveau.setShortcut("Ctrl+N")
        action_nouveau.triggered.connect(self._on_new)
        menu_fichier.addAction(action_nouveau)

        action_ouvrir = QAction("Ouvrir...", self)
        action_ouvrir.setShortcut("Ctrl+O")
        action_ouvrir.triggered.connect(self._on_open)
        menu_fichier.addAction(action_ouvrir)

        menu_fichier.addSeparator()

        action_enregistrer = QAction("Enregistrer", self)
        action_enregistrer.setShortcut("Ctrl+S")
        action_enregistrer.triggered.connect(self._on_save)
        menu_fichier.addAction(action_enregistrer)

        action_enregistrer_sous = QAction("Enregistrer sous...", self)
        action_enregistrer_sous.setShortcut("Ctrl+Shift+S")
        action_enregistrer_sous.triggered.connect(self._on_save_as)
        menu_fichier.addAction(action_enregistrer_sous)

        menu_fichier.addSeparator()

        action_quitter = QAction("Quitter", self)
        action_quitter.setShortcut("Ctrl+Q")
        action_quitter.triggered.connect(self.close)
        menu_fichier.addAction(action_quitter)

        # Menu Outils
        menu_outils = menubar.addMenu("Outils")
        action_reload = QAction("Recharger OptionsMouvements.csv", self)
        action_reload.setShortcut("F5")
        action_reload.triggered.connect(self._on_reload_csv)
        menu_outils.addAction(action_reload)
        action_open_csv = QAction("Ouvrir OptionsMouvements.csv…", self)
        action_open_csv.triggered.connect(self._on_open_csv)
        menu_outils.addAction(action_open_csv)

        # Menu Affichage : navigation entre onglets
        menu_affichage = menubar.addMenu("Affichage")
        for i, nom in enumerate(("Projet", "Combattants", "Assistants", "Chorégraphie")):
            act = QAction(f"Onglet {nom}", self)
            act.setShortcut(f"Ctrl+{i + 1}")
            act.triggered.connect(lambda _=False, i=i: self.tabs.setCurrentIndex(i))
            menu_affichage.addAction(act)

        # Menu Aide
        menu_aide = menubar.addMenu("Aide")
        action_raccourcis = QAction("Raccourcis clavier", self)
        action_raccourcis.setShortcut("F1")
        action_raccourcis.triggered.connect(self._on_shortcuts_help)
        menu_aide.addAction(action_raccourcis)
        action_a_propos = QAction("À propos", self)
        action_a_propos.triggered.connect(self._on_about)
        menu_aide.addAction(action_a_propos)

    def _connect_signals(self) -> None:
        """Connecte les signaux des widgets à leurs slots."""
        self.btn_new.clicked.connect(self._on_new)
        self.btn_open.clicked.connect(self._on_open)
        self.btn_save.clicked.connect(self._on_save)
        self.btn_save_as.clicked.connect(self._on_save_as)
        self.btn_generate_pdf.clicked.connect(self._on_generate_pdf)

        # Tout changement dans un onglet → projet « modifié »
        for tab in (self.tab_projet, self.tab_combattants, self.tab_assistants, self.tab_chore):
            tab.modified.connect(self.mark_as_dirty)
        self.tab_combattants.modified.connect(self.tab_projet.update_categorie)
        self.tab_projet.modified.connect(self._update_title)
        self.tab_chore.reload_csv_requested.connect(self._on_reload_csv)
        self.tab_chore.status_message.connect(lambda m: self._status_bar.showMessage(m, 5000))
        self.tabs.currentChanged.connect(self._on_tab_changed)

    # =========================================================================
    # GESTION DE L'ÉTAT DU PROJET
    # =========================================================================

    def _new_project(self, confirm: bool = True) -> bool:
        """
        Crée un nouveau projet vide.

        Paramètres
        ----------
        confirm : bool
            Si True, demande confirmation en cas de modifications non sauvegardées.

        Retourne
        --------
        bool : True si le nouveau projet a bien été créé.
        """
        if confirm and not self._check_unsaved_changes():
            return False

        self._current_projet = ProjetChoregraphique()
        self._current_file_path = ""
        self._is_dirty = False
        self._refresh_ui()
        self._update_title()
        self._status_bar.showMessage("Nouveau projet créé.")
        return True

    def mark_as_dirty(self) -> None:
        """
        Marque le projet comme ayant des modifications non sauvegardées.
        Appelé depuis les dialogues enfants pour propager l'état "dirty".
        """
        self._is_dirty = True
        self._update_title()

    def _check_unsaved_changes(self) -> bool:
        """
        Vérifie s'il y a des modifications non sauvegardées et propose de les sauvegarder.

        Retourne
        --------
        bool : True si on peut continuer (sauvegardé ou abandonné), False si annulé.
        """
        if not self._is_dirty:
            return True

        reply = QMessageBox.question(
            self,
            "Modifications non sauvegardées",
            "Des modifications non enregistrées seront perdues.\n"
            "Voulez-vous enregistrer avant de continuer ?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
            | QMessageBox.StandardButton.Cancel,
        )

        if reply == QMessageBox.StandardButton.Yes:
            return self._save_project()
        elif reply == QMessageBox.StandardButton.No:
            return True
        else:  # Cancel
            return False

    def _update_title(self) -> None:
        """Met à jour le titre de la fenêtre principale."""
        titre = "Éditeur Chorégraphique ASL-FFE"
        if self._current_projet.titre:
            titre += f" — {self._current_projet.titre}"
        elif self._current_file_path:
            titre += f" — {os.path.splitext(os.path.basename(self._current_file_path))[0]}"
        if self._is_dirty:
            titre += " *"
        self.setWindowTitle(titre)

    def _update_categorie(self) -> None:
        self.tab_projet.update_categorie()

    # =========================================================================
    # MISE À JOUR DE L'INTERFACE ↔ DONNÉES
    # =========================================================================

    def _refresh_ui(self) -> None:
        """Affiche le projet courant dans tous les onglets."""
        self.tab_projet.load(self._current_projet)
        self.tab_combattants.load(self._current_projet)
        self.tab_assistants.load(self._current_projet)
        self.tab_chore.load(self._current_projet)

    def _collect_ui_data(self) -> None:
        """Les onglets écrivent directement dans le projet ; on finalise les champs du projet."""
        self.tab_projet.collect()
        self._current_projet.calculer_categorie()

    # =========================================================================
    # SLOTS — Événements de l'interface
    # =========================================================================

    @pyqtSlot(int)
    def _on_tab_changed(self, index: int) -> None:
        """Les onglets dépendent les uns des autres (combattants → colonnes du tableau)."""
        self.tab_projet.update_categorie()
        if self.tabs.widget(index) is self.tab_chore:
            self.tab_chore.refresh_all()

    @pyqtSlot()
    def _on_reload_csv(self) -> None:
        """Relit OptionsMouvements.csv à chaud et met à jour les listes déroulantes."""
        ok, msg = self._options.reload()
        if ok:
            self.tab_chore.rebuild_table()
            self._status_bar.showMessage(f"CSV rechargé : {msg}.")
        else:
            QMessageBox.warning(
                self, "Rechargement impossible",
                f"Le fichier n'a pas pu être relu :\n{msg}\n\n"
                "Les options précédentes sont conservées.\n"
                f"Fichier : {self._options.file_path}")

    @pyqtSlot()
    def _on_open_csv(self) -> None:
        """Ouvre le CSV dans l'application associée (tableur) pour le modifier."""
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(self._options.file_path)):
            QMessageBox.information(
                self, "Ouvrir le CSV",
                f"Impossible d'ouvrir automatiquement le fichier.\nIl se trouve ici :\n{self._options.file_path}")

    @pyqtSlot()
    def _on_new(self) -> None:
        """Bouton / menu Nouveau."""
        self._new_project(confirm=True)

    @pyqtSlot()
    def _on_open(self) -> None:
        """Bouton / menu Ouvrir."""
        if not self._check_unsaved_changes():
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Ouvrir un projet de chorégraphie",
            "",
            XmlSerializer.FILE_FILTER,
        )

        if not file_path:
            return  # Annulé

        try:
            self._current_projet = XmlSerializer.load(file_path)
            self._current_file_path = file_path
            self._is_dirty = False
            self._refresh_ui()
            self._update_title()
            self._status_bar.showMessage(f"Projet chargé : {os.path.basename(file_path)}")
        except Exception as ex:
            QMessageBox.critical(
                self,
                "Erreur d'ouverture",
                f"Impossible de charger le fichier :\n{ex}",
            )

    @pyqtSlot()
    def _on_save(self) -> None:
        """Bouton / menu Enregistrer."""
        self._save_project()

    @pyqtSlot()
    def _on_save_as(self) -> None:
        """Bouton / menu Enregistrer sous."""
        self._save_project(save_as=True)

    def _save_project(self, save_as: bool = False) -> bool:
        """
        Sauvegarde le projet courant.

        Paramètres
        ----------
        save_as : bool
            Si True, affiche toujours la boîte de dialogue de chemin.

        Retourne
        --------
        bool : True si la sauvegarde a réussi.
        """
        # Récupérer les données de l'UI avant de sauvegarder
        self._collect_ui_data()

        # Déterminer le chemin de sauvegarde
        if not self._current_file_path or save_as:
            default_name = self._current_projet.titre or "NouveauProjet"
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Enregistrer le projet de chorégraphie",
                default_name + XmlSerializer.FILE_EXTENSION,
                XmlSerializer.FILE_FILTER,
            )
            if not file_path:
                return False  # Annulé
            # Assurer l'extension correcte
            if not file_path.endswith(XmlSerializer.FILE_EXTENSION):
                file_path += XmlSerializer.FILE_EXTENSION
            self._current_file_path = file_path

        # Sauvegarder
        try:
            XmlSerializer.save(self._current_projet, self._current_file_path)
            self._is_dirty = False
            self._update_title()
            self._status_bar.showMessage(
                f"Projet enregistré : {os.path.basename(self._current_file_path)}"
            )
            return True
        except Exception as ex:
            QMessageBox.critical(
                self,
                "Erreur d'enregistrement",
                f"Impossible de sauvegarder le fichier :\n{ex}",
            )
            return False

    @pyqtSlot()
    def _on_generate_pdf(self) -> None:
        """Bouton Générer PDF."""
        self._collect_ui_data()

        if not self._current_projet:
            QMessageBox.warning(self, "Erreur", "Aucun projet chargé.")
            return

        # Déterminer le format de page
        page_size_str = self.combo_page_size.currentText()

        # Demander le chemin de sauvegarde du PDF
        default_name = f"Chorégraphie_{self._current_projet.titre or 'Sans titre'}.pdf"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Enregistrer le PDF",
            default_name,
            "Fichiers PDF (*.pdf)",
        )

        if not file_path:
            return  # Annulé

        if not file_path.endswith(".pdf"):
            file_path += ".pdf"

        try:
            PdfExporter.generate(self._current_projet, file_path, page_size_str)
            QMessageBox.information(
                self,
                "PDF généré",
                f"Le PDF a été généré avec succès :\n{file_path}",
            )
            self._status_bar.showMessage(f"PDF généré : {os.path.basename(file_path)}")
        except Exception as ex:
            QMessageBox.critical(
                self,
                "Erreur PDF",
                f"Erreur lors de la génération du PDF :\n{ex}",
            )

    @pyqtSlot()
    def _on_shortcuts_help(self) -> None:
        """F1 : liste des raccourcis clavier."""
        lignes = [
            ("Général", [
                ("Ctrl+1 … Ctrl+4", "Onglet Projet / Combattants / Assistants / Chorégraphie"),
                ("Ctrl+N / Ctrl+O", "Nouveau projet / Ouvrir"),
                ("Ctrl+S / Ctrl+Maj+S", "Enregistrer / Enregistrer sous"),
                ("F5", "Recharger OptionsMouvements.csv"),
            ]),
            ("Tableau des actions", [
                ("Flèches, Tab, Maj+Tab", "Se déplacer de case en case"),
                ("Entrée, F2, double-clic", "Ouvrir la liste de la case"),
                ("Taper du texte", "Chercher dans la liste (ex. « quar » → Quarte)"),
                ("Échap", "Annuler la saisie en cours"),
                ("Suppr", "Vider les cases sélectionnées"),
                ("Ctrl+C / Ctrl+V", "Copier / coller des cases"),
                ("Ctrl+Z", "Annuler la dernière modification de cases"),
                ("Inser", "Ajouter une action après la ligne courante"),
                ("Ctrl+Suppr", "Supprimer l'action courante"),
                ("Alt+Haut / Alt+Bas", "Monter / descendre l'action"),
            ]),
            ("Filtres", [
                ("Alt+1 … Alt+9", "N'afficher que le 1er … 9e combattant (re-appui : tous)"),
                ("Alt+Maj+1 … 9", "Ajouter / retirer ce combattant de l'affichage"),
                ("Alt+0", "Tout afficher (combattants et colonnes)"),
            ]),
            ("Phrases d'armes", [
                ("Alt+Page préc. / suiv.", "Phrase précédente / suivante"),
                ("Ctrl+Maj+N", "Nouvelle phrase"),
                ("Ctrl+E", "Modifier la description de la phrase"),
                ("F6", "Aller de la liste des phrases au tableau et inversement"),
                ("Dans la liste : Suppr", "Supprimer la ou les phrases"),
                ("Dans la liste : Alt+Haut/Bas", "Déplacer la phrase"),
                ("Dans la liste : Entrée", "Aller au tableau"),
            ]),
        ]
        html = ""
        for titre, items in lignes:
            html += f"<h4>{titre}</h4><table cellspacing='4'>"
            html += "".join(f"<tr><td><b>{k}</b></td><td>&nbsp;&nbsp;{v}</td></tr>" for k, v in items)
            html += "</table>"
        QMessageBox.information(self, "Raccourcis clavier", html)

    @pyqtSlot()
    def _on_about(self) -> None:
        """Affiche la boîte de dialogue À propos."""
        QMessageBox.about(
            self,
            "À propos — Éditeur Chorégraphique ASL-FFE",
            "<h3>Éditeur Chorégraphique ASL-FFE</h3>"
            "<p><b>Auteur : Vincent Thivolle de l'académie de la force de Metz</b></p>"
            "<p><b>Version 3.0</b> — interface à onglets — Python / PyQt6</p>"
            "<p>Exécutable fourni pour Windows ; macOS et Linux via le script "
            "d'installation (environnement virtuel Python).</p>"
            "<p>Les fichiers <code>.chore</code> (XML) des versions précédentes "
            "restent entièrement compatibles.</p>"
            "<hr>"
            "<p><small>ASL-FFE — Escrime Artistique</small></p>",
        )

    # =========================================================================
    # ÉVÉNEMENT DE FERMETURE
    # =========================================================================

    def closeEvent(self, event: QCloseEvent) -> None:
        """Intercepte la fermeture pour proposer de sauvegarder si nécessaire."""
        if self._check_unsaved_changes():
            event.accept()
        else:
            event.ignore()
