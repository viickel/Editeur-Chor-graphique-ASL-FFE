# Manuel d'utilisation — Éditeur Chorégraphique ASL-FFE v2

---

## Table des matières

1. [Présentation](#1-présentation)
2. [Installation et lancement](#2-installation-et-lancement)
3. [Interface principale](#3-interface-principale)
4. [Créer un nouveau projet](#4-créer-un-nouveau-projet)
5. [Gérer les combattants](#5-gérer-les-combattants)
6. [Gérer les assistants plateau](#6-gérer-les-assistants-plateau)
7. [Éditer la chorégraphie](#7-éditer-la-chorégraphie)
8. [Les phrases d'armes](#8-les-phrases-darmes)
9. [Les actions et mouvements](#9-les-actions-et-mouvements)
10. [Sauvegarder et ouvrir un projet](#10-sauvegarder-et-ouvrir-un-projet)
11. [Exporter en PDF](#11-exporter-en-pdf)
12. [Personnaliser les options de mouvements](#12-personnaliser-les-options-de-mouvements)
13. [Compatibilité des fichiers V1](#13-compatibilité-des-fichiers-v1)

---

## 1. Présentation

L'**Éditeur Chorégraphique ASL-FFE** est un logiciel destiné aux clubs de sabre laser ASL-FFE,
mais il peut être adapté pour l'escrime artistique. Il permet de :

- Rédiger et structurer des chorégraphies (Kata, Duel, Bataille, Ensemble)
- Décrire précisément les mouvements de chaque combattant action par action
- Sauvegarder les chorégraphies dans un fichier XML portable (format `.chore`)
- Exporter la chorégraphie complète en PDF pour la soumettre aux juges ou l'imprimer

Le logiciel fonctionne sur **Windows, macOS et Linux**.

---

## 2. Installation et lancement

### Télécharger la bonne version

Trois archives sont disponibles en téléchargement selon votre système d'exploitation :

| Système | Archive à télécharger | Mode de fonctionnement |
|---|---|---|
| Windows | `EditeurChore-Windows.zip` | Exécutable autonome, rien à installer |
| macOS | `EditeurChore-macOS.zip` | Script + Python à installer |
| Linux | `EditeurChore-Linux.zip` | Script + Python à installer |

---

### 🪟 Installation Windows

La version Windows est un exécutable autonome. Python n'est pas nécessaire.

1. Téléchargez `EditeurChore-Windows.zip`
2. Décompressez l'archive dans le dossier de votre choix (Documents, Bureau…)
3. Ouvrez le dossier extrait et double-cliquez sur **`EditeurChore.exe`**

> **Note :** Au premier lancement, Windows Defender peut afficher un avertissement.
> Cliquez sur **"Informations complémentaires"** puis **"Exécuter quand même"**.
> Ce message apparaît car le logiciel n'est pas signé avec un certificat commercial,
> il est sans danger.

---

### 🍎 Installation macOS

La version macOS fonctionne via Python. Un script d'installation automatise toutes les étapes.

#### Prérequis — Installer Python

**1.** Ouvrez votre navigateur et rendez-vous sur :
```
https://www.python.org/downloads/macos/
```

**2.** Cliquez sur le gros bouton **"Download Python 3.x.x"** et lancez l'installation.
Cliquez sur **Continuer** à chaque étape, puis **Installer**.

**3.** À la fin de l'installation, une fenêtre de dossier s'ouvre automatiquement.
Double-cliquez sur **`Install Certificates.command`** et attendez qu'il se termine.

> ⚠️ Cette dernière étape est obligatoire. Sans elle, le script d'installation
> échouera lors du téléchargement des dépendances.

#### Installation du logiciel

**1.** Téléchargez `EditeurChore-macOS.zip` et décompressez-le dans vos **Documents**.

Le dossier extrait contient :
```
📁 EditeurChore-macOS/
├── installer_macos.sh              ← script d'installation
└── Editeur-Chor-graphique-ASL-FFE/
    └── choregraphie_editor/
        └── main.py
```

**2.** Ouvrez le **Terminal** (`Cmd + Espace` → tapez **Terminal** → Entrée).

**3.** Rendez le script exécutable en tapant cette commande, puis appuyez sur Entrée :
```bash
chmod +x ~/Documents/EditeurChore-macOS/installer_macos.sh
```
> 💡 Astuce : tapez `chmod +x ` puis glissez le fichier `installer_macos.sh`
> depuis le Finder directement dans le Terminal. Le chemin s'insère automatiquement.

**4.** Lancez le script d'installation :
```bash
~/Documents/EditeurChore-macOS/installer_macos.sh
```

**5.** Le script effectue automatiquement les opérations suivantes :
- Vérifie que Python 3.10+ est disponible
- Crée un environnement virtuel `venv/` dans le dossier du projet
- Installe les dépendances PyQt6 et ReportLab
- Crée un fichier **`Lancer_Editeur.command`** double-cliquable
- Crée un raccourci sur le Bureau

#### Lancer le logiciel

Après l'installation, deux méthodes sont disponibles :

- **Double-cliquez** sur `Lancer_Editeur.command` dans le dossier ou sur le Bureau
- **Ou** depuis le Terminal : `~/Documents/EditeurChore-macOS/lancer_chore.sh`

> **Premier lancement :** macOS peut afficher "impossible d'ouvrir car le développeur
> ne peut pas être identifié". Faites un **clic droit → Ouvrir → Ouvrir quand même**.
> Vous n'aurez à faire cela qu'**une seule fois**, macOS mémorise l'autorisation.

---

### 🐧 Installation Linux

La version Linux fonctionne via Python. Le script d'installation détecte automatiquement
votre distribution et installe Python si nécessaire.

**Distributions compatibles :** Ubuntu, Debian, Linux Mint, Fedora, RHEL, Arch Linux,
Manjaro, openSUSE, NixOS et toute distribution utilisant `apt`, `dnf`, `pacman` ou `zypper`.

#### Installation du logiciel

**1.** Téléchargez `EditeurChore-Linux.zip` et décompressez-le dans vos **Documents**
(ou à l'emplacement de votre choix, y compris une clé USB).

Le dossier extrait contient :
```
📁 EditeurChore-Linux/
├── installer_linux.sh              ← script d'installation
└── Editeur-Chor-graphique-ASL-FFE/
    └── choregraphie_editor/
        └── main.py
```

**2.** Ouvrez un Terminal dans le dossier extrait.
Sur la plupart des environnements de bureau : clic droit dans le dossier → **Ouvrir un terminal ici**.

**3.** Rendez le script exécutable et lancez-le :
```bash
chmod +x installer_linux.sh
./installer_linux.sh
```

> Sur Ubuntu/Debian, le mot de passe administrateur (`sudo`) peut être demandé
> si Python n'est pas encore installé sur le système.

**4.** Le script effectue automatiquement les opérations suivantes :
- Détecte votre distribution et installe Python 3.10+ si nécessaire
- Crée un environnement virtuel `venv/` dans le dossier du projet
- Installe les dépendances PyQt6 et ReportLab
- Crée le script de lancement `lancer_chore.sh`
- Ajoute une entrée dans le **menu d'application** (Éducation/Sports)
- Crée un raccourci sur le Bureau

#### Lancer le logiciel

Après l'installation, trois méthodes sont disponibles :

- **Double-cliquez** sur l'icône créée sur le Bureau
- **Ou** via le menu d'application de votre bureau (GNOME, KDE, XFCE, Cinnamon…)
- **Ou** depuis le Terminal : `./lancer_chore.sh`

#### Note NixOS

Sur NixOS, le script d'installation standard ne fonctionnera pas car `pip` est
restreint par défaut. Utilisez plutôt le fichier `default.nix` fourni séparément
pour intégrer le logiciel dans votre configuration NixOS ou Home Manager.

---

### Mettre à jour le logiciel

Pour mettre à jour vers une nouvelle version :

**1.** Téléchargez la nouvelle archive pour votre système.

**2.** Remplacez uniquement le dossier `Editeur-Chor-graphique-ASL-FFE/`
par le nouveau. Le dossier `venv/` et les scripts de lancement sont conservés
et continuent de fonctionner sans réinstallation.

**3.** Sur Windows, remplacez simplement le contenu du dossier par la nouvelle version.

> 💡 Vos fichiers `.chore` (chorégraphies sauvegardées) ne sont jamais stockés
> dans le dossier du logiciel. Ils se trouvent à l'endroit où vous les avez enregistrés
> et ne seront jamais écrasés lors d'une mise à jour.

---

## 3. Interface principale

À l'ouverture, la fenêtre principale se présente ainsi :

![Interface](./Images/Interface_principale.png)

> L'interface s'adapte également en mode sombre selon les préférences système.

### Zones de l'interface

| Zone | Description |
|---|---|
| **Barre de fichier** | Création, ouverture, sauvegarde du projet et export PDF |
| **Informations projet** | Titre, durée, club, catégorie calculée automatiquement |
| **Intrigue** | Description narrative libre de la chorégraphie |
| **Chorégraphie** | Bouton d'accès à l'éditeur de phrases d'armes et d'actions |
| **Combattants** | Liste des escrimeurs du projet |
| **Assistants** | Liste des assistants plateau |

---

## 4. Créer un nouveau projet

1. Cliquer sur **Nouveau** (ou `Ctrl+N`)
2. Remplir les informations générales :
   - **Titre** : nom de la chorégraphie
   - **Club** : nom du club présentant la chorégraphie
   - **Durée** : durée totale au format `03m:45s` par défaut, mais peut aussi être écrit `250s`
   - **Durée d'opposition** : durée de la phase d'opposition au même format
   - **Intrigue** : texte libre décrivant le scénario, les musiques utilisées
     et toute information complémentaire à transmettre
3. Ajouter les combattants (voir section 5)
4. La **catégorie** est calculée automatiquement selon le nombre de combattants :

| Nombre de combattants | Catégorie |
|---|---|
| 1 | Kata *(fonction créée avant la mise à jour du règlement 2025-2026)* |
| 2 | Duel |
| 3 et plus | Bataille |
| 3 et plus + case `Mouvement d'ensemble` cochée | Ensemble |

---

## 5. Gérer les combattants

Cliquer sur **Éditer les combattants** pour ouvrir le gestionnaire.

### Ajouter un combattant

1. Remplir les champs **Nom** et **Prénom** (obligatoires)
2. Remplir le **Numéro de licence FFE** (optionnel)
3. Cocher **Capitaine** si applicable
4. Cliquer sur **Ajouter**

### Modifier un combattant

1. Sélectionner le combattant dans la liste de gauche
2. Modifier les champs dans le formulaire de droite
3. Cliquer sur **Mettre à jour**

### Supprimer un combattant

1. Sélectionner le combattant dans la liste
2. Cliquer sur **Supprimer** et confirmer

> **Attention :** Supprimer un combattant ne supprime pas les mouvements qui lui sont
> associés dans les actions existantes. Il est recommandé de supprimer les combattants
> avant de saisir les actions.

Cliquer sur **Valider et fermer** pour appliquer les modifications.

---

## 6. Gérer les assistants plateau

Cliquer sur **Éditer les assistants** pour ouvrir le gestionnaire.

Le fonctionnement est identique à celui des combattants. Les champs disponibles sont :

| Champ | Obligatoire | Description |
|---|---|---|
| Nom | Oui | Nom de famille |
| Prénom | Oui | Prénom |
| Licence | Non | Numéro de licence FFE |
| Rôle | Non | Fonction dans la chorégraphie (ex : Assistant, Figurant). Le texte est libre dans le cas où la fédération ajouterait de nouveaux rôles |

---

## 7. Éditer la chorégraphie

Cliquer sur le bouton **Éditer la Chorégraphie** pour accéder à l'éditeur structuré.

La chorégraphie est organisée en deux niveaux imbriqués :

```
Chorégraphie
└── Phrase d'armes 1
│   ├── Action 1  (mouvements simultanés de tous les combattants)
│   ├── Action 2
│   └── Action 3
└── Phrase d'armes 2
    ├── Action 1
    └── Action 2
```

---

## 8. Les phrases d'armes

Une **phrase d'armes** est une section de la chorégraphie regroupant une séquence
d'actions cohérentes (une attaque, une riposte, un désarmement…).

### Ajouter une phrase

1. Saisir une **description** dans le champ texte (obligatoire)
2. Cliquer sur **Ajouter phrase**

### Réordonner les phrases

Sélectionner une phrase et utiliser les boutons **▲ Monter** / **▼ Descendre**.
Les numéros sont recalculés automatiquement.

### Modifier la description

1. Sélectionner la phrase dans la liste
2. Modifier le texte de description
3. Cliquer sur **Mettre à jour**

### Accéder aux actions d'une phrase

Sélectionner la phrase puis cliquer sur **Éditer les Actions →**.

---

## 9. Les actions et mouvements

Une **action** représente un instant T de la chorégraphie où tous les combattants
effectuent leurs mouvements simultanément.

### Structure du tableau des actions

Le tableau affiche une ligne par action et un groupe de colonnes par combattant.
Chaque combattant est identifié par une **couleur distincte** appliquée à ses colonnes,
ce qui facilite la lecture sur les grandes grilles (Bataille, Ensemble).

| Colonne | Description |
|---|---|
| **N°** | Numéro d'ordre de l'action |
| **Main D** | Technique de la main droite |
| **Zone MD** | Zone corporelle ciblée par la main droite |
| **🎯 Cible MD** *(si > 2 combattants)* | Combattant ciblé par la main droite |
| **Main G** | Technique de la main gauche |
| **Zone MG** | Zone corporelle ciblée par la main gauche |
| **🎯 Cible MG** *(si > 2 combattants)* | Combattant ciblé par la main gauche |
| **Déplacement** | Type de déplacement effectué |
| **Commentaire** | Note libre sur le mouvement |

> Les colonnes **🎯 Cible MD** et **🎯 Cible MG** n'apparaissent qu'à partir de
> 3 combattants (Bataille). Elles affichent le nom du combattant ciblé avec sa couleur
> identifiante, plutôt qu'un identifiant numérique brut.

### Ajouter une action

Cliquer sur **＋ Ajouter action**. Une nouvelle ligne vide est créée pour tous les combattants.

### Saisir un mouvement

Cliquer sur une cellule du tableau :
- Les colonnes **Main**, **Zone** et **Déplacement** proposent un menu déroulant
  issu du fichier `OptionsMouvements.csv`
- La colonne **Commentaire** est un champ texte libre
- Les colonnes **🎯 Cible** affichent la liste des combattants par nom

### Réordonner les actions

Sélectionner une ligne et utiliser **▲ Monter** / **▼ Descendre**.

### Supprimer une action

Sélectionner la ligne et cliquer sur **✕ Supprimer**.

---

## 10. Sauvegarder et ouvrir un projet

### Enregistrer

- **`Ctrl+S`** ou bouton **Enregistrer** : sauvegarde dans le fichier courant
- **`Ctrl+Shift+S`** ou **Enregistrer sous** : choisir un nouveau chemin

Les fichiers sont enregistrés au format `.chore` (XML lisible).

> Si vous envoyez un fichier `.chore` créé avec un CSV personnalisé,
> transmettez également votre fichier `OptionsMouvements.csv`.
> Sans lui, le destinataire ne pourra pas voir les options personnalisées
> dans les menus déroulants.

### Ouvrir

- **`Ctrl+O`** ou bouton **Ouvrir** : sélectionner un fichier `.chore`

> Si des modifications non sauvegardées existent, le logiciel propose
> de les enregistrer avant de continuer.

### Indicateur de modifications

Un astérisque `*` dans la barre de titre indique des modifications non sauvegardées :

```
Éditeur Chorégraphique ASL-FFE — Ma Choré *
```

---

## 11. Exporter en PDF

1. Sélectionner le **format de page** dans la liste déroulante :
   - A4 Paysage *(recommandé pour les tableaux larges)*
   - A4 Portrait
   - A3 Paysage
   - A3 Portrait
2. Cliquer sur **Générer PDF**
3. Choisir l'emplacement de sauvegarde du fichier

### Contenu du PDF généré

| Page | Contenu |
|---|---|
| **Page de garde** | Titre, club, catégorie, durées, intrigue, liste des combattants avec leur couleur identifiante, liste des assistants |
| **Une page par phrase** | Tableau complet des actions avec les mouvements de chaque combattant, légende des couleurs en haut de page |

> Afin de rester lisible, si une phrase comporte plus de 8 actions,
> le logiciel répartit automatiquement le tableau sur plusieurs pages
> à partir de la 9ème action.

---

## 12. Personnaliser les options de mouvements

Les menus déroulants du tableau des actions sont alimentés par le fichier
`OptionsMouvements.csv`, situé dans le dossier `choregraphie_editor/`.

### Emplacement du fichier

| Système | Emplacement |
|---|---|
| Windows | Dans le dossier `_internal/` à côté de `EditeurChore.exe` |
| macOS | `EditeurChore-macOS/Editeur-Chor-graphique-ASL-FFE/choregraphie_editor/OptionsMouvements.csv` |
| Linux | `EditeurChore-Linux/Editeur-Chor-graphique-ASL-FFE/choregraphie_editor/OptionsMouvements.csv` |

### Format du fichier

Ouvrir avec un éditeur de texte (Notepad, TextEdit, gedit…)
ou un tableur (Excel, LibreOffice Calc). Le séparateur est le **point-virgule** `;`.

```
Main;Deplacement;Zone
;; 
Attaque;Fente;Zone 1
Parade;Esquive;Zone 2
Estoc;Volte;Zone 3
Feinte;Balestra;Zone 1-2
```

- **Colonne Main** : alimente les menus "Main Droite" et "Main Gauche"
- **Colonne Deplacement** : alimente le menu "Déplacement"
- **Colonne Zone** : alimente les menus "Zone MD" et "Zone MG"

Les colonnes sont indépendantes : chaque ligne peut remplir une colonne
sans remplir les autres.

> ⚠️ Conservez toujours une **ligne vide** en haut du fichier (après l'en-tête)
> pour pouvoir sélectionner une case vide dans les menus déroulants.

> Redémarrez le logiciel après toute modification du CSV
> pour que les changements soient pris en compte.

---

## 13. Compatibilité des fichiers V1

Les fichiers `.chore` créés avec la **version 1 du logiciel (VB.NET / Windows uniquement)**
sont entièrement compatibles avec la version 2. Il suffit de les ouvrir normalement via **Ouvrir**.

Les fichiers créés avec la V2 restent également lisibles par la V1.

---

*Éditeur Chorégraphique ASL-FFE — Version 2 | Sabre Laser et Escrime Artistique*