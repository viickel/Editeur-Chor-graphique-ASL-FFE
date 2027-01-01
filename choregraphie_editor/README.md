# Éditeur Chorégraphique ASL-FFE — Version 2

Migration multiplateforme (Windows · macOS · Linux) du projet VB.NET original.  
Développé en **Python 3.10+** avec **PyQt6** (interface) et **ReportLab** (export PDF).

---

## Prérequis

- **Python 3.10 ou supérieur**  
  Télécharger sur https://www.python.org/downloads/

---

## Installation

Ouvrir un terminal dans le dossier `choregraphie_editor/` puis :

```bash
pip install -r requirements.txt
```

---

## Lancement

```bash
python main.py
```

---

## Structure du projet

```
choregraphie_editor/
├── main.py                        ← Point d'entrée
├── requirements.txt               ← Dépendances pip
├── OptionsMouvements.csv          ← Options des menus déroulants (éditable)
│
├── models/                        ← Modèles de données (classes métier)
│   ├── mouvement.py               ← class Mouvement
│   ├── action.py                  ← class Action
│   ├── combattant.py              ← class Combattant
│   ├── assistant.py               ← class Assistant
│   ├── phrase_darmes.py           ← class PhraseDArmes
│   ├── projet_choregraphique.py   ← class ProjetChoregraphique
│   └── mouvement_options_loader.py← Lecture du CSV
│
├── serialization/
│   └── xml_serializer.py          ← Lecture/écriture XML (.chore)
│
├── ui/                            ← Interface à onglets
│   ├── main_window.py             ← Fenêtre principale (barre de fichier + onglets)
│   ├── tab_projet.py              ← Onglet « Projet »
│   ├── tab_participants.py        ← Onglets « Combattants » et « Assistants »
│   ├── tab_choregraphie.py        ← Onglet « Chorégraphie » (légende, phrases, tableau)
│   ├── actions_table.py           ← Tableau des actions (widget réutilisable)
│   ├── fighter_legend.py          ← Cartes colorées des combattants
│   └── combattant_colors.py       ← Palette de couleurs (clair / sombre)
│
└── export/
    └── pdf_exporter.py            ← Génération PDF (ReportLab)
```

---

## Rétrocompatibilité des fichiers XML (V1 → V2)

Les fichiers `.chore` créés avec la **version 1 (VB.NET)** s'ouvrent  
**directement** dans la V2 sans aucune conversion.

Les fichiers créés avec la V2 restent lisibles par la V1.

---

## Personnaliser les options de mouvements

Éditer le fichier `OptionsMouvements.csv` avec un éditeur de texte  
(LibreOffice Calc, Excel, Notepad++…).

Format attendu (séparateur `;`) :
```
Main;Deplacement;Zone
Attaque;Fente;Zone 1
Parade;Esquive;Zone 2
...
```

---

## Créer l'exécutable Windows

Seule la compilation **Windows** est maintenue (la compilation macOS ne fonctionnait pas).
Elle est faite automatiquement par GitHub Actions (`.github/workflows/build.yml`) à chaque
push sur `master`, `main` ou `V3` ; l'exécutable est disponible dans l'onglet *Actions*
(artefact `EditeurChore-windows`).

Pour compiler à la main, sous Windows, depuis ce dossier :

```bat
pip install -r requirements-build-windows.txt
pyinstaller --noconfirm EditeurChoreASL.spec
copy OptionsMouvements.csv dist\EditeurChore\
```

L'exécutable est `dist\EditeurChore\EditeurChore.exe`. Le fichier `OptionsMouvements.csv`
placé à côté de l'exe peut être modifié puis rechargé sans fermer le logiciel
(menu *Outils › Recharger le lexique* ou **F5**). D'autres lexiques peuvent être déposés dans le dossier `Lexiques/` et choisis dans la liste « Lexique ».

**macOS / Linux** : pas d'exécutable, utiliser `installer_macos.sh` / `installer_linux.sh`
à la racine du dépôt (création d'un environnement virtuel Python + lanceur).

---

## Dépendances

| Bibliothèque | Rôle | Équivalent V1 |
|---|---|---|
| PyQt6 | Interface graphique | WinForms (.NET) |
| ReportLab | Export PDF | iTextSharp |
