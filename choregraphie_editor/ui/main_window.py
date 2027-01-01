# -*- coding: utf-8 -*-
"""
Fenêtre principale de l'éditeur chorégraphique.

Équivalent de Form1.vb dans le projet VB.NET original.

Interface à onglets : Projet / Combattants / Assistants / Chorégraphie.
Plus aucune fenêtre modale pour l'édition : tout se fait dans les onglets.
"""

import hashlib
import os
import shutil
import tempfile

from PyQt6.QtWidgets import (
    QApplication,
    QDialog, QCheckBox, QDialogButtonBox, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QGroupBox, QMessageBox,
    QFileDialog, QStatusBar, QFrame, QTabWidget, QLineEdit
)
from PyQt6.QtCore import Qt, pyqtSlot, pyqtSignal, QUrl, QSettings, QTimer
from PyQt6.QtGui import QCloseEvent, QAction, QActionGroup, QDesktopServices

from models.projet_choregraphique import ProjetChoregraphique
from serialization.xml_serializer import XmlSerializer
from export.pdf_exporter import PdfExporter
from models.mouvement_options_loader import MouvementOptionsLoader
from ui.tab_projet import TabProjet
from ui.tab_participants import TabCombattants, TabAssistants
from ui.tab_choregraphie import TabChoregraphie
from ui.lexique_dialog import TermesInconnusDialog
from ui import themes
from models.lexiques import (
    list_lexiques, lexique_name, lexiques_dir, append_terms_to_csv, replace_term,
    write_archive, read_archive, unique_path, archive_audio, extract_from_archive,
)

ARCHIVE_FILTER = "Archive projet + lexique (*.zip)"
OPEN_FILTER = ("Projet ou archive (*.chore *.zip);;Fichiers Chorégraphie (*.chore);;"
               f"{ARCHIVE_FILTER};;Tous les fichiers (*.*)")


class _ExportArchiveDialog(QDialog):
    """Contenu de l'archive à exporter : projet + lexique (+ PDF au choix)."""

    def __init__(self, chore_name: str, lexique_file: str, with_pdf: bool, page_size: str,
                 formats: list, parent=None, audio_path: str = "", with_audio: bool = False):
        super().__init__(parent)
        self.setWindowTitle("Exporter une archive")
        self.setMinimumWidth(520)
        self._chore, self._lexique = chore_name, lexique_file
        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("<b>Contenu de l'archive (.zip) :</b>"))
        self.lbl_content = QLabel("")
        lay.addWidget(self.lbl_content)
        row = QHBoxLayout()
        self.chk_pdf = QCheckBox("Inclure le PDF de la chorégraphie")
        self.chk_pdf.setToolTip("Le PDF reste la preuve de ce qui a été envoyé (ex. à un juge),\n"
                                "le .chore et le lexique permettent de l'ouvrir dans le logiciel.")
        self.chk_pdf.setChecked(with_pdf)
        row.addWidget(self.chk_pdf)
        row.addWidget(QLabel("Format :"))
        self.combo_format = QComboBox()
        self.combo_format.addItems(formats)
        self.combo_format.setCurrentText(page_size)
        row.addWidget(self.combo_format)
        row.addStretch()
        lay.addLayout(row)
        # Bande son : fichier créé par les combattants eux-mêmes (MP3 ou WAV, dings compris)
        row = QHBoxLayout()
        self.chk_audio = QCheckBox("Inclure la bande son :")
        self.chk_audio.setToolTip("Fichier MP3 ou WAV préparé par l'équipe (avec les dings de début et de fin).\n"
                                  "Il est ajouté tel quel à l'archive, sans modification.")
        row.addWidget(self.chk_audio)
        self.edit_audio = QLineEdit(audio_path)
        self.edit_audio.setPlaceholderText("Fichier MP3 ou WAV...")
        row.addWidget(self.edit_audio, stretch=1)
        btn_audio = QPushButton("Parcourir...")
        btn_audio.clicked.connect(self._browse_audio)
        row.addWidget(btn_audio)
        lay.addLayout(row)
        self.lbl_audio_warn = QLabel("")
        self.lbl_audio_warn.setStyleSheet("color: #c0392b;")
        lay.addWidget(self.lbl_audio_warn)
        self.chk_audio.setChecked(with_audio and bool(audio_path))
        self.chk_audio.toggled.connect(self._update)
        self.edit_audio.textChanged.connect(self._update)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("Choisir l'emplacement...")
        btns.button(QDialogButtonBox.StandardButton.Cancel).setText("Annuler")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)
        self._ok = btns.button(QDialogButtonBox.StandardButton.Ok)
        self.chk_pdf.toggled.connect(self._update)
        self._update()

    def _browse_audio(self):
        start = self.edit_audio.text() or ""
        path, _ = QFileDialog.getOpenFileName(self, "Choisir la bande son", start,
                                              "Bande son (*.mp3 *.wav);;Tous les fichiers (*)")
        if path:
            self.edit_audio.setText(path)
            self.chk_audio.setChecked(True)

    def audio_path(self) -> str:
        """Chemin de la bande son à inclure, ou "" si l'option n'est pas cochée."""
        return self.edit_audio.text().strip() if self.chk_audio.isChecked() else ""

    def _update(self, *_):
        self.combo_format.setEnabled(self.chk_pdf.isChecked())
        items = [f"{self._chore} (projet)", f"{self._lexique} (lexique)"]
        if self.chk_pdf.isChecked():
            items.append(f"{os.path.splitext(self._chore)[0]}.pdf (PDF)")
        audio = self.audio_path()
        warn = ""
        if audio:
            if not os.path.isfile(audio):
                warn = "Fichier de bande son introuvable."
            else:
                size = os.path.getsize(audio) / 1e6
                items.append(f"{os.path.basename(audio)} (bande son, {size:.1f} Mo)")
                if not audio.lower().endswith((".mp3", ".wav")):
                    warn = "Attention : le règlement demande en général un fichier MP3 ou WAV."
        self.lbl_audio_warn.setText(warn)
        self.lbl_audio_warn.setVisible(bool(warn))
        if hasattr(self, "_ok"):
            self._ok.setEnabled(not (audio and not os.path.isfile(audio)))
        self.lbl_content.setText("".join(f"&nbsp;&nbsp;- {i}<br>" for i in items))


class _LexiqueCombo(QComboBox):
    """Liste des lexiques, actualisée à chaque ouverture (nouveaux fichiers déposés)."""
    about_to_show = pyqtSignal()

    def showPopup(self):
        self.about_to_show.emit()
        super().showPopup()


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
        # (projet, lexique) déjà signalés : le message des termes inconnus n'apparaît qu'une fois
        self._warned_unknown: set = set()
        self._settings = QSettings("ASL-FFE", "EditeurChore")

        # Construire l'interface
        self._build_ui()
        self._build_menu()
        self._connect_signals()

        # Lexique : dernier utilisé (mémorisé par le logiciel, pas dans le .chore)
        self._init_lexique()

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

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.VLine)
        sep2.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(sep2)
        lbl = QLabel("Lexique :")
        lbl.setToolTip("Liste des mouvements utilisée par le tableau")
        layout.addWidget(lbl)
        self.combo_lexique = _LexiqueCombo()
        self.combo_lexique.setMinimumWidth(230)
        self.combo_lexique.setToolTip(
            "Lexique (fichier CSV) utilisé pour les listes du tableau.\n"
            "Ajoutez vos lexiques dans le dossier « Lexiques » à côté du logiciel.")
        layout.addWidget(self.combo_lexique)
        self.btn_lexiques_dir = QPushButton("Dossier")
        self.btn_lexiques_dir.setToolTip("Ouvrir le dossier des lexiques")
        layout.addWidget(self.btn_lexiques_dir)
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

        # Fichiers récents (liste mise à jour à chaque ouverture du menu)
        self.menu_recents = menu_fichier.addMenu("Ouvrir un fichier récent")
        self.menu_recents.aboutToShow.connect(self._fill_recent_menu)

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

        action_export_zip = QAction("Exporter une archive (projet + lexique)...", self)
        action_export_zip.triggered.connect(self._on_export_archive)
        menu_fichier.addAction(action_export_zip)
        action_open_zip = QAction("Ouvrir une archive (projet + lexique)...", self)
        action_open_zip.triggered.connect(lambda: self._on_open_archive())
        menu_fichier.addAction(action_open_zip)

        menu_fichier.addSeparator()

        action_quitter = QAction("Quitter", self)
        action_quitter.setShortcut("Ctrl+Q")
        action_quitter.triggered.connect(self.close)
        menu_fichier.addAction(action_quitter)

        # Menu Outils
        menu_outils = menubar.addMenu("Outils")
        action_search = QAction("Rechercher dans la chorégraphie...", self)
        action_search.setShortcut("Ctrl+F")
        action_search.triggered.connect(self._on_search)
        menu_outils.addAction(action_search)
        menu_outils.addSeparator()
        action_reload = QAction("Recharger le lexique", self)
        action_reload.setShortcut("F5")
        action_reload.triggered.connect(self._on_reload_csv)
        menu_outils.addAction(action_reload)
        action_open_csv = QAction("Ouvrir le fichier du lexique...", self)
        action_open_csv.triggered.connect(self._on_open_csv)
        menu_outils.addAction(action_open_csv)
        action_open_dir = QAction("Ouvrir le dossier des lexiques", self)
        action_open_dir.triggered.connect(self._on_open_lexiques_dir)
        menu_outils.addAction(action_open_dir)
        menu_outils.addSeparator()
        action_check = QAction("Termes du projet absents du lexique...", self)
        action_check.triggered.connect(self._on_review_terms)
        menu_outils.addAction(action_check)

        # Menu Affichage : navigation entre onglets
        menu_affichage = menubar.addMenu("Affichage")
        for i, nom in enumerate(("Projet", "Combattants", "Assistants", "Chorégraphie")):
            act = QAction(f"Onglet {nom}", self)
            act.setShortcut(f"Ctrl+{i + 1}")
            act.triggered.connect(lambda _=False, i=i: self.tabs.setCurrentIndex(i))
            menu_affichage.addAction(act)

        # Thème de l'interface : style + mode clair / sombre (mémorisés par le logiciel)
        menu_affichage.addSeparator()
        menu_theme = menu_affichage.addMenu("Thème")
        style, mode = themes.saved_choice()
        self._theme_actions = {}
        for group_key, items, selected in (("style", themes.STYLES, style), ("mode", themes.MODES, mode)):
            menu_theme.addSection("Style" if group_key == "style" else "Mode")
            group = QActionGroup(self)
            group.setExclusive(True)
            for key, label in items.items():
                act = QAction(label, self, checkable=True)
                act.setChecked(key == selected)
                act.triggered.connect(lambda _=False, g=group_key, k=key: self._on_theme_selected(g, k))
                group.addAction(act)
                menu_theme.addAction(act)
                self._theme_actions[(group_key, key)] = act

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
        try:
            QApplication.instance().styleHints().colorSchemeChanged.connect(self._on_system_scheme_changed)
        except AttributeError:
            pass
        self.combo_lexique.about_to_show.connect(self._refresh_lexique_list)
        self.combo_lexique.currentIndexChanged.connect(self._on_lexique_selected)
        self.btn_lexiques_dir.clicked.connect(self._on_open_lexiques_dir)
        self.tab_chore.lexique_review_requested.connect(self._on_review_terms)
        self.tab_chore.lexique_change_requested.connect(self.combo_lexique.showPopup)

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
        self._warned_unknown.clear()          # nouveau projet : le message pourra réapparaître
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
            self._maybe_warn_unknown()

    @pyqtSlot()
    def _on_reload_csv(self) -> None:
        """Relit OptionsMouvements.csv à chaud et met à jour les listes déroulantes."""
        ok, msg = self._options.reload()
        if ok:
            self.tab_chore.rebuild_table()
            self._status_bar.showMessage(f"Lexique « {self._lexique_name()} » rechargé : {msg}.")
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
            OPEN_FILTER,
        )

        if not file_path:
            return  # Annulé
        self.open_path(file_path, confirmed=True)

    def open_path(self, file_path: str, confirmed: bool = False) -> bool:
        """Ouvre un projet .chore ou une archive .zip (menu Ouvrir, fichiers récents)."""
        if not confirmed and not self._check_unsaved_changes():
            return False
        if file_path.lower().endswith(".zip"):
            self._on_open_archive(file_path, confirmed=True)
            return True

        try:
            self._current_projet = XmlSerializer.load(file_path)
            self._current_file_path = file_path
            self._is_dirty = False
            self._refresh_ui()
            self._update_title()
            self._status_bar.showMessage(f"Projet chargé : {os.path.basename(file_path)}")
            self._add_recent(file_path)
            self._maybe_warn_unknown()
            return True
        except Exception as ex:
            QMessageBox.critical(
                self,
                "Erreur d'ouverture",
                f"Impossible de charger le fichier :\n{ex}",
            )
            return False

    # ------------------------------------------------------------------
    # Fichiers récents
    # ------------------------------------------------------------------
    RECENT_MAX = 10

    def recent_files(self) -> list:
        v = self._settings.value("recent_files", [])
        if isinstance(v, str):          # QSettings rend une chaîne seule pour une liste d'un élément
            v = [v]
        return [x for x in (v or []) if x]

    def _add_recent(self, path: str) -> None:
        path = os.path.abspath(path)
        key = os.path.normcase(path)
        lst = [path] + [x for x in self.recent_files() if os.path.normcase(x) != key]
        self._settings.setValue("recent_files", lst[:self.RECENT_MAX])

    def _remove_recent(self, path: str) -> None:
        self._settings.setValue("recent_files", [x for x in self.recent_files() if x != path])

    def _fill_recent_menu(self) -> None:
        m = self.menu_recents
        m.clear()
        lst = self.recent_files()
        if not lst:
            a = m.addAction("(aucun fichier récent)")
            a.setEnabled(False)
            return
        for i, path in enumerate(lst):
            name = os.path.basename(path)
            exists = os.path.exists(path)
            # « & » dans un nom de fichier doit être doublé (sinon Qt en fait un raccourci)
            label = (f"&{i + 1}  " if i < 9 else "    ") + name.replace("&", "&&") \
                + ("" if exists else "  (introuvable)")
            a = m.addAction(label)
            a.setToolTip(path)
            a.setStatusTip(path)
            a.triggered.connect(lambda _=False, p=path: self._open_recent(p))
        m.setToolTipsVisible(True)
        m.addSeparator()
        m.addAction("Vider la liste").triggered.connect(lambda: self._settings.setValue("recent_files", []))

    def _open_recent(self, path: str) -> None:
        if not os.path.exists(path):
            rep = QMessageBox.question(
                self, "Fichier introuvable",
                f"Le fichier n'existe plus à cet emplacement :\n{path}\n\n"
                "Le retirer de la liste des fichiers récents ?")
            if rep == QMessageBox.StandardButton.Yes:
                self._remove_recent(path)
            return
        self.open_path(path)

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
            self._add_recent(self._current_file_path)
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

    # =========================================================================
    # THÈME
    # =========================================================================

    def _on_theme_selected(self, group: str, key: str) -> None:
        style, mode = themes.saved_choice()
        if group == "style":
            style = key
        else:
            mode = key
        _, real_mode = themes.apply(QApplication.instance(), style, mode, save=True)
        self._refresh_colors()
        mode_txt = themes.MODES[mode] + (f" ({themes.MODES[real_mode].lower()})" if mode == "auto" else "")
        self._status_bar.showMessage(f"Thème : {themes.STYLES[style]}, {mode_txt.lower()}", 5000)

    def _on_system_scheme_changed(self, *_):
        """Le système passe en clair / sombre : suivi si le thème est « Comme le système »."""
        if themes.saved_choice()[1] == "auto":
            themes.apply(QApplication.instance())
            self._refresh_colors()

    def _refresh_colors(self) -> None:
        """Redessine ce qui utilise les couleurs des combattants (elles dépendent du thème)."""
        self.tab_combattants.refresh()
        self.tab_chore.refresh_all()
        self.tab_projet.refresh_theme()

    # =========================================================================
    # LEXIQUES
    # =========================================================================

    def _lexique_name(self) -> str:
        return lexique_name(self._options.file_path, self._options.base_dir)

    def _init_lexique(self) -> None:
        saved = self._settings.value("lexique", "", type=str)
        if saved and os.path.exists(saved) and saved != self._options.file_path:
            ok, _ = self._options.set_file(saved)
        self._refresh_lexique_list()
        self.tab_chore.lexique_name = self._lexique_name()

    def _refresh_lexique_list(self) -> None:
        current = os.path.normcase(os.path.abspath(self._options.file_path))
        self.combo_lexique.blockSignals(True)
        self.combo_lexique.clear()
        found = False
        for nom, path in list_lexiques(self._options.base_dir):
            self.combo_lexique.addItem(nom, path)
            if os.path.normcase(os.path.abspath(path)) == current:
                self.combo_lexique.setCurrentIndex(self.combo_lexique.count() - 1)
                found = True
        if not found:                      # lexique hors du dossier (ou supprimé) : on l'affiche quand même
            self.combo_lexique.addItem(os.path.splitext(os.path.basename(current))[0],
                                       self._options.file_path)
            self.combo_lexique.setCurrentIndex(self.combo_lexique.count() - 1)
        self.combo_lexique.blockSignals(False)

    def select_lexique(self, path: str) -> bool:
        """Sélectionne un lexique par son chemin (liste actualisée)."""
        self._refresh_lexique_list()
        target = os.path.normcase(os.path.abspath(path))
        for i in range(self.combo_lexique.count()):
            if os.path.normcase(os.path.abspath(self.combo_lexique.itemData(i))) == target:
                if i == self.combo_lexique.currentIndex():
                    self._apply_lexique(path)
                else:
                    self.combo_lexique.setCurrentIndex(i)     # → _on_lexique_selected
                return True
        return self._apply_lexique(path)

    @pyqtSlot(int)
    def _on_lexique_selected(self, index: int) -> None:
        path = self.combo_lexique.itemData(index)
        if path:
            self._apply_lexique(path)

    def _apply_lexique(self, path: str) -> bool:
        same = os.path.abspath(path) == os.path.abspath(self._options.file_path)
        ok, msg = self._options.set_file(path) if not same else self._options.reload()
        if not ok:
            QMessageBox.warning(
                self, "Lexique illisible",
                f"Le lexique n'a pas pu être chargé :\n{msg}\n\nLe lexique précédent est conservé.")
            self._refresh_lexique_list()
            return False
        self._settings.setValue("lexique", self._options.file_path)
        self.tab_chore.lexique_name = self._lexique_name()
        self.tab_chore.rebuild_table()
        self._status_bar.showMessage(f"Lexique « {self._lexique_name()} » : {msg}.")
        self._maybe_warn_unknown()
        return True

    @pyqtSlot()
    def _on_open_lexiques_dir(self) -> None:
        folder = lexiques_dir(self._options.base_dir)
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError:
            pass
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(folder)):
            QMessageBox.information(self, "Dossier des lexiques",
                                    f"Le dossier des lexiques se trouve ici :\n{folder}")

    def _maybe_warn_unknown(self) -> None:
        """En arrivant sur le tableau : message (une fois par projet et par lexique) si des termes sont inconnus."""
        unknown = self.tab_chore.update_banner()
        if self.tabs.currentWidget() is not self.tab_chore or not unknown:
            return
        key = os.path.abspath(self._options.file_path)
        if key in self._warned_unknown:
            return
        self._warned_unknown.add(key)
        QTimer.singleShot(0, self._on_review_terms)

    @pyqtSlot()
    def _on_review_terms(self) -> None:
        """Fenêtre des termes absents du lexique : ajouter / remplacer / laisser."""
        unknown = self.tab_chore.unknown_terms()
        nom = self._lexique_name()
        if not unknown:
            QMessageBox.information(self, "Lexique",
                                    f"Tous les termes du projet sont dans le lexique « {nom} ».")
            return
        dlg = TermesInconnusDialog(
            unknown, nom,
            {"Main": self._options.mains, "Zone": self._options.zones,
             "Deplacement": self._options.deplacements}, self)
        dlg.exec()
        if dlg.choice == "change_lexique":
            QTimer.singleShot(0, self.combo_lexique.showPopup)
            return
        if dlg.choice != "apply":
            return
        to_add, to_replace = dlg.result_lists()
        self._apply_term_changes(to_add, to_replace)

    def _apply_term_changes(self, to_add: dict, to_replace: list) -> None:
        messages = []
        if to_replace:
            n = sum(replace_term(self._current_projet, k, old, new) for k, old, new in to_replace)
            messages.append(f"{n} case(s) remplacée(s)")
            self.mark_as_dirty()
        if any(to_add.values()):
            path = self._options.file_path
            try:
                added = append_terms_to_csv(path, to_add)
            except (PermissionError, OSError):
                rep = QMessageBox.question(
                    self, "Lexique protégé",
                    f"Le lexique « {self._lexique_name()} » ne peut pas être modifié "
                    "(fichier en lecture seule ou dossier protégé).\n\n"
                    "Enregistrer une copie du lexique, avec les termes ajoutés, à un autre endroit ?")
                if rep != QMessageBox.StandardButton.Yes:
                    added = 0
                else:
                    folder = lexiques_dir(self._options.base_dir)
                    dest, _ = QFileDialog.getSaveFileName(
                        self, "Enregistrer le lexique modifié",
                        os.path.join(folder, os.path.basename(path)), "Lexique (*.csv)")
                    if not dest:
                        added = 0
                    else:
                        if not dest.lower().endswith(".csv"):
                            dest += ".csv"
                        shutil.copyfile(path, dest)
                        added = append_terms_to_csv(dest, to_add, backup=False)
                        path = dest
            except ValueError as e:
                QMessageBox.warning(self, "Lexique", f"Impossible d'ajouter les termes :\n{e}")
                added = 0
            if added:
                messages.append(f"{added} terme(s) ajouté(s) au lexique « {lexique_name(path, self._options.base_dir)} »")
                self.select_lexique(path)       # recharge le lexique (et le tableau)
        self.tab_chore.rebuild_table()
        if messages:
            self._status_bar.showMessage(" ; ".join(messages) + ".", 8000)

    # =========================================================================
    # ARCHIVE ZIP (projet + lexique)
    # =========================================================================

    @pyqtSlot()
    def _on_search(self) -> None:
        """Ctrl+F : ouvre l'onglet Chorégraphie et sa barre de recherche."""
        self.tabs.setCurrentWidget(self.tab_chore)
        self.tab_chore.open_search()

    def _on_export_archive(self) -> None:
        self._collect_ui_data()
        unknown = self.tab_chore.unknown_terms()
        if unknown:
            rep = QMessageBox.question(
                self, "Termes absents du lexique",
                f"{len(unknown)} terme(s) du projet ne sont pas dans le lexique « {self._lexique_name()} ».\n"
                "Ils seront bien dans l'archive, mais pas dans le lexique transmis.\n\n"
                "Exporter quand même ?")
            if rep != QMessageBox.StandardButton.Yes:
                return
        if self._current_file_path:
            base = os.path.splitext(os.path.basename(self._current_file_path))[0]
            start = os.path.join(os.path.dirname(self._current_file_path), base + ".zip")
        else:
            base = self._current_projet.titre or "Projet"
            start = base + ".zip"
        formats = [self.combo_page_size.itemText(i) for i in range(self.combo_page_size.count())]
        # Bande son : mémorisée par projet (chemin du .chore), jamais écrite dans le .chore
        # (clé = empreinte du chemin : les \\ et : des chemins Windows ne vont pas dans une clé QSettings)
        audio_key = ("bande_son/" + hashlib.sha1(os.path.abspath(self._current_file_path).encode("utf-8")).hexdigest()
                     if self._current_file_path else "")
        audio_saved = self._settings.value(audio_key, "", type=str) if audio_key else ""
        dlg = _ExportArchiveDialog(base + XmlSerializer.FILE_EXTENSION,
                                   os.path.basename(self._options.file_path),
                                   self._settings.value("archive_pdf", True, type=bool),
                                   self.combo_page_size.currentText(), formats, self,
                                   audio_path=audio_saved, with_audio=bool(audio_saved))
        if not self._exec_export_dialog(dlg):
            return
        with_pdf, page_size = dlg.chk_pdf.isChecked(), dlg.combo_format.currentText()
        audio = dlg.audio_path()
        self._settings.setValue("archive_pdf", with_pdf)
        if audio_key:
            self._settings.setValue(audio_key, audio)
        zip_path, _ = QFileDialog.getSaveFileName(self, "Exporter une archive (projet + lexique)",
                                                  start, ARCHIVE_FILTER)
        if not zip_path:
            return
        if not zip_path.lower().endswith(".zip"):
            zip_path += ".zip"
        try:
            with tempfile.TemporaryDirectory() as tmp:
                chore = os.path.join(tmp, base + XmlSerializer.FILE_EXTENSION)
                XmlSerializer.save(self._current_projet, chore)
                with open(chore, "rb") as f:
                    data = f.read()
                pdf = None
                if with_pdf:
                    pdf = os.path.join(tmp, base + ".pdf")
                    PdfExporter.generate(self._current_projet, pdf, page_size)
                write_archive(zip_path, base + XmlSerializer.FILE_EXTENSION, data,
                              self._options.file_path, pdf, audio or None)
        except Exception as ex:
            QMessageBox.critical(self, "Erreur d'export", f"Impossible de créer l'archive :\n{ex}")
            return
        self._status_bar.showMessage(
            f"Archive créée : {os.path.basename(zip_path)} (projet + lexique « {self._lexique_name()} »"
            f"{' + PDF' if with_pdf else ''}{' + bande son' if audio else ''})", 8000)

    def _exec_export_dialog(self, dlg) -> bool:
        """Isolé pour les tests automatiques."""
        return dlg.exec() == QDialog.DialogCode.Accepted

    def _on_open_archive(self, zip_path: str = "", confirmed: bool = False) -> None:
        if not confirmed and not self._check_unsaved_changes():
            return
        if not zip_path:
            zip_path, _ = QFileDialog.getOpenFileName(self, "Ouvrir une archive (projet + lexique)",
                                                      "", ARCHIVE_FILTER)
            if not zip_path:
                return
        try:
            chore_name, chore_data, csv_name, csv_data, warnings = read_archive(zip_path)
            with tempfile.TemporaryDirectory() as tmp:
                chore = os.path.join(tmp, chore_name)
                with open(chore, "wb") as f:
                    f.write(chore_data)
                projet = XmlSerializer.load(chore)
        except Exception as ex:
            QMessageBox.critical(self, "Erreur d'ouverture", f"Impossible de lire l'archive :\n{ex}")
            return

        lexique_path = self._import_lexique(csv_name, csv_data) if csv_name else None

        self._current_projet = projet
        self._current_file_path = ""
        self._is_dirty = False
        self._refresh_ui()
        self._update_title()
        if lexique_path:
            self.select_lexique(lexique_path)
        else:
            warnings.append("L'archive ne contient pas de lexique : le lexique actuel est conservé.")
        self._status_bar.showMessage(
            f"Archive ouverte : {os.path.basename(zip_path)}. "
            "Utilisez « Enregistrer sous » pour garder le projet en .chore.", 10000)
        if warnings:
            QMessageBox.information(self, "Archive", "\n".join(warnings))
        self._add_recent(zip_path)
        self._offer_audio(zip_path)
        self._maybe_warn_unknown()

    def _offer_audio(self, zip_path: str) -> None:
        """L'archive contient une bande son : proposer de l'enregistrer à côté (le logiciel ne la lit pas)."""
        try:
            audios = archive_audio(zip_path)
        except Exception:
            return
        if not audios:
            return
        names = ", ".join(os.path.basename(a) for a in audios)
        box = QMessageBox(self)
        box.setWindowTitle("Bande son")
        box.setText(f"L'archive contient la bande son : {names}.\n"
                    "Le logiciel ne la lit pas ; vous pouvez l'enregistrer pour l'écouter.")
        b_save = box.addButton("Enregistrer la bande son...", QMessageBox.ButtonRole.AcceptRole)
        box.addButton("Plus tard", QMessageBox.ButtonRole.RejectRole)
        if not self._exec_audio_box(box) or box.clickedButton() is not b_save:
            return
        folder = os.path.dirname(zip_path)
        for member in audios:
            name = os.path.basename(member)
            dest, _ = QFileDialog.getSaveFileName(self, "Enregistrer la bande son",
                                                  os.path.join(folder, name),
                                                  f"Bande son (*{os.path.splitext(name)[1]})")
            if dest:
                try:
                    extract_from_archive(zip_path, member, dest)
                    self._status_bar.showMessage(f"Bande son enregistrée : {dest}", 8000)
                except OSError as ex:
                    QMessageBox.warning(self, "Bande son", f"Impossible d'enregistrer le fichier :\n{ex}")

    def _exec_audio_box(self, box) -> bool:
        """Isolé pour les tests automatiques."""
        box.exec()
        return True

    def _import_lexique(self, csv_name: str, csv_data: bytes):
        """Copie le lexique de l'archive dans le dossier « Lexiques ». Retourne son chemin, ou None."""
        default = self._options.base_dir and os.path.join(self._options.base_dir, csv_name)
        if default and os.path.exists(default) and open(default, "rb").read() == csv_data:
            return default                              # identique au lexique par défaut
        folder = lexiques_dir(self._options.base_dir)
        dest = os.path.join(folder, csv_name)
        # Même contenu déjà présent (éventuellement sous un autre nom, ex. « nom (2).csv ») : on le réutilise
        for _, path in list_lexiques(self._options.base_dir):
            try:
                if os.path.exists(path) and open(path, "rb").read() == csv_data:
                    return path
            except OSError:
                pass
        try:
            os.makedirs(folder, exist_ok=True)
            if os.path.exists(dest):
                if open(dest, "rb").read() == csv_data:
                    return dest                         # déjà présent, identique
                box = QMessageBox(self)
                box.setWindowTitle("Lexique déjà présent")
                box.setText(f"Un lexique « {os.path.splitext(csv_name)[0]} » existe déjà, "
                            "avec un contenu différent de celui de l'archive.")
                b_replace = box.addButton("Remplacer", QMessageBox.ButtonRole.AcceptRole)
                b_both = box.addButton("Garder les deux", QMessageBox.ButtonRole.AcceptRole)
                box.addButton("Ne pas importer le lexique", QMessageBox.ButtonRole.RejectRole)
                box.exec()
                if box.clickedButton() is b_both:
                    dest = unique_path(dest)
                elif box.clickedButton() is b_replace:
                    shutil.copyfile(dest, dest + ".bak")
                else:
                    return None
            with open(dest, "wb") as f:
                f.write(csv_data)
            return dest
        except OSError as ex:
            QMessageBox.warning(self, "Lexique", f"Impossible d'enregistrer le lexique de l'archive :\n{ex}")
            return None

    @pyqtSlot()
    def _on_shortcuts_help(self) -> None:
        """F1 : liste des raccourcis clavier."""
        lignes = [
            ("Général", [
                ("Ctrl+1 … Ctrl+4", "Onglet Projet / Combattants / Assistants / Chorégraphie"),
                ("Ctrl+N / Ctrl+O", "Nouveau projet / Ouvrir"),
                ("Ctrl+S / Ctrl+Maj+S", "Enregistrer / Enregistrer sous"),
                ("F5", "Recharger le lexique (fichier CSV)"),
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
            ("Recherche", [
                ("Ctrl+F", "Rechercher dans toute la chorégraphie"),
                ("Entrée / F3", "Résultat suivant"),
                ("Maj+Entrée / Maj+F3", "Résultat précédent"),
                ("Échap", "Fermer la recherche"),
            ]),
            ("Filtres", [
                ("Alt+1 … Alt+9", "N'afficher que le 1er … 9e combattant (re-appui : tous)"),
                ("Alt+Maj+1 … 9", "Ajouter / retirer ce combattant de l'affichage"),
                ("Alt+0", "Tout afficher (combattants et colonnes)"),
            ]),
            ("Phrases d'armes", [
                ("Alt+Page préc. / suiv.", "Phrase précédente / suivante"),
                ("Ctrl+Maj+N", "Nouvelle phrase"),
                ("Ctrl+D", "Dupliquer la ou les phrases sélectionnées"),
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
