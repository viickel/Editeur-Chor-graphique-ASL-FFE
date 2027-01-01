# -*- coding: utf-8 -*-
"""
Chargeur des options de mouvements depuis le fichier CSV.

Lit le fichier OptionsMouvements.csv et expose les listes d'options
pour les menus déroulants de l'éditeur.
Équivalent de la classe MouvementOptionsLoader.vb du projet VB.NET original.

Le fichier CSV attend un en-tête "Main;Deplacement;Zone" (séparateur point-virgule).
"""

import os
import sys
import csv
from typing import List


# Nom du fichier de configuration des mouvements (identique à la V1)
OPTIONS_FILE_NAME = "OptionsMouvements.csv"

# Séparateur CSV (identique à la V1)
CSV_SEPARATOR = ";"

# Contenu par défaut si le fichier est absent (identique à la V1)
DEFAULT_CSV_CONTENT = [
    ["Main", "Deplacement", "Zone"],
    ["", "", ""],
    ["Amputer", "Appel", "Zone 1"],
    ["Attaque", "Balestra", "Zone 2"],
    ["Attaque latérale", "Bond arrière", "Zone 3"],
    ["Blocage avec la main", "Bond avant", "Zone 4"],
    ["Parade", "Fente", "Zone 5"],
    ["Estoc", "Esquive", "Zone 6"],
    ["Feinte", "Volte", "Zone 1-2"],
    ["Coup de poing", "Pas chassé", "Zone 3-5"],
    ["Coup de pied", "Roulade", ""],
    ["Désarmer", "Saut", ""],
]


class MouvementOptionsLoader:
    """
    Charge et expose les options de mouvements depuis le fichier CSV.

    Les listes sont utilisées pour peupler les menus déroulants du tableau
    d'édition des actions (ui/actions_table.py).

    Attributs
    ----------
    mains : list[str]
        Options disponibles pour les colonnes "Main Droite" et "Main Gauche".
    deplacements : list[str]
        Options disponibles pour la colonne "Déplacement".
    zones : list[str]
        Options disponibles pour les colonnes "Zone MD" et "Zone MG".
    """

    def __init__(self, base_dir: str = None):
        """
        Constructeur — charge les options immédiatement.

        Paramètres
        ----------
        base_dir : str | None
            Répertoire dans lequel chercher le fichier CSV.
            Si None, voir _default_base_dir().
        """
        self.mains: List[str] = []
        self.deplacements: List[str] = []
        self.zones: List[str] = []

        # Déterminer le répertoire de base pour trouver le CSV
        if base_dir is None:
            base_dir = self._default_base_dir()

        self._base_dir = base_dir
        self._file_path = os.path.join(base_dir, OPTIONS_FILE_NAME)
        self._load_options()

    @property
    def base_dir(self) -> str:
        """Dossier du logiciel (contient OptionsMouvements.csv et le dossier « Lexiques »)."""
        return self._base_dir

    def set_file(self, path: str) -> tuple:
        """
        Change de lexique (autre fichier CSV de même format).
        En cas d'échec, le lexique actuel est conservé. Retourne (succès, message).
        """
        ancien = self._file_path
        self._file_path = path
        ok, msg = self.reload()
        if not ok:
            self._file_path = ancien
        return ok, msg

    @staticmethod
    def _default_base_dir() -> str:
        """
        Dossier où se trouve OptionsMouvements.csv.

        - Exécutable Windows (PyInstaller) : le dossier de EditeurChore.exe,
          pour que l'utilisateur puisse modifier le CSV puis le recharger (F5).
          Si le CSV n'y est pas mais existe dans « _internal », on utilise celui-là.
        - Lancement depuis les sources (venv macOS / Linux) : le dossier choregraphie_editor.
        """
        if getattr(sys, "frozen", False):
            exe_dir = os.path.dirname(os.path.abspath(sys.executable))
            internal = getattr(sys, "_MEIPASS", exe_dir)
            if (not os.path.exists(os.path.join(exe_dir, OPTIONS_FILE_NAME))
                    and os.path.exists(os.path.join(internal, OPTIONS_FILE_NAME))):
                return internal
            return exe_dir
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    @property
    def file_path(self) -> str:
        """Chemin complet du fichier CSV utilisé (utile pour l'afficher à l'utilisateur)."""
        return self._file_path

    def _read_rows(self) -> list:
        """
        Lit le fichier CSV et retourne la liste de ses lignes.

        Encodages essayés dans l'ordre :
          1. UTF-8 (avec ou sans BOM)  - LibreOffice, éditeurs de texte
          2. cp1252                    - Excel sous Windows en français
        """
        derniere_erreur = None
        for encodage in ("utf-8-sig", "cp1252"):
            try:
                with open(self._file_path, encoding=encodage, newline="") as f:
                    return list(csv.reader(f, delimiter=CSV_SEPARATOR))
            except UnicodeDecodeError as e:
                derniere_erreur = e
        raise derniere_erreur

    @staticmethod
    def _parse_rows(rows: list) -> tuple:
        """Extrait (mains, déplacements, zones). Lève ValueError si invalide."""
        if not rows:
            raise ValueError("Le fichier CSV est vide.")

        headers = [h.strip() for h in rows[0]]
        try:
            idx_main = headers.index("Main")
            idx_deplacement = headers.index("Deplacement")
            idx_zone = headers.index("Zone")
        except ValueError as e:
            raise ValueError(
                f"En-tête manquant dans '{OPTIONS_FILE_NAME}' : {e}. "
                f"Attendu : Main;Deplacement;Zone"
            )

        mains, deplacements, zones = [], [], []
        for row in rows[1:]:
            if not row:
                continue
            for idx, cible in ((idx_main, mains),
                               (idx_deplacement, deplacements),
                               (idx_zone, zones)):
                if idx < len(row):
                    val = row[idx].strip()
                    if val and val not in cible:
                        cible.append(val)
        return mains, deplacements, zones

    def _load_options(self) -> None:
        """Charge les options depuis le CSV (le crée par défaut s'il est absent)."""
        if not os.path.exists(self._file_path):
            self._create_default_options_file()

        try:
            mains, deplacements, zones = self._parse_rows(self._read_rows())
        except Exception as e:
            print(f"[MouvementOptionsLoader] Erreur de chargement CSV : {e}")
            self._load_fallback_options()
            return

        self.mains = mains
        self.deplacements = deplacements
        self.zones = zones

    def reload(self) -> tuple:
        """
        Relit le CSV à chaud, sans redémarrer le logiciel.

        Un échec NE remplace PAS les options actuelles (elles sont conservées).
        Retourne (succès: bool, message: str).
        """
        try:
            if not os.path.exists(self._file_path):
                raise FileNotFoundError(f"Fichier introuvable : {self._file_path}")
            mains, deplacements, zones = self._parse_rows(self._read_rows())
        except Exception as e:
            return False, str(e)

        self.mains = mains
        self.deplacements = deplacements
        self.zones = zones
        return True, (
            f"{len(mains)} mains, {len(deplacements)} déplacements, {len(zones)} zones"
        )

    def _load_fallback_options(self) -> None:
        """Charge des options minimales codées en dur en cas d'échec du CSV."""
        self.mains = ["Attaque", "Parade", "Estoc", "Feinte", "Désarmer"]
        self.deplacements = ["Fente", "Esquive", "Volte", "Balestra", "Pas chassé"]
        self.zones = ["Zone 1", "Zone 2", "Zone 3", "Zone 4", "Zone 5", "Zone 6"]

    def _create_default_options_file(self) -> None:
        """Crée le fichier CSV par défaut si absent (identique au comportement V1)."""
        try:
            with open(self._file_path, encoding="utf-8-sig", newline="", mode="w") as f:
                writer = csv.writer(f, delimiter=CSV_SEPARATOR)
                for row in DEFAULT_CSV_CONTENT:
                    writer.writerow(row)
            print(f"[MouvementOptionsLoader] Fichier par défaut créé : {self._file_path}")
        except Exception as e:
            print(f"[MouvementOptionsLoader] Impossible de créer le fichier par défaut : {e}")

    def get_mains_avec_vide(self) -> List[str]:
        """Retourne la liste des mains précédée d'une entrée vide (pour les ComboBox)."""
        return [""] + self.mains

    def get_deplacements_avec_vide(self) -> List[str]:
        """Retourne la liste des déplacements précédée d'une entrée vide."""
        return [""] + self.deplacements

    def get_zones_avec_vide(self) -> List[str]:
        """Retourne la liste des zones précédée d'une entrée vide."""
        return [""] + self.zones
