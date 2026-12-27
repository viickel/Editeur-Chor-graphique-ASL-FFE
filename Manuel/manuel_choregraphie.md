# Manuel d'utilisation — Éditeur Chorégraphique ASL-FFE V3

> **Version de développement.** La V3 est en test (pré-version). Pour la saison en cours,
> la **V2 reste la version officielle** demandée par la FFE. Les fichiers `.chore` sont
> compatibles dans les deux sens (voir [section 15](#15-compatibilité-des-fichiers)).
>
> Toutes les captures d'écran de ce manuel utilisent un **projet fictif**
> (combattants « Alpha », « Bravo », « Charlie », « Delta », « Club Exemple »).

---

## Table des matières

1. [Présentation](#1-présentation)
2. [Ce qui change par rapport à la V2](#2-ce-qui-change-par-rapport-à-la-v2)
3. [Installation et lancement](#3-installation-et-lancement)
4. [Interface principale : les onglets](#4-interface-principale--les-onglets)
5. [Onglet Projet](#5-onglet-projet)
6. [Onglet Combattants (et leurs couleurs)](#6-onglet-combattants-et-leurs-couleurs)
7. [Onglet Assistants](#7-onglet-assistants)
8. [Onglet Chorégraphie](#8-onglet-chorégraphie)
9. [Les phrases d'armes](#9-les-phrases-darmes)
10. [Le tableau des actions](#10-le-tableau-des-actions)
11. [Filtrer l'affichage : combattants et colonnes](#11-filtrer-laffichage--combattants-et-colonnes)
12. [Raccourcis clavier](#12-raccourcis-clavier)
13. [Sauvegarder, ouvrir, exporter en PDF](#13-sauvegarder-ouvrir-exporter-en-pdf)
14. [Personnaliser les options de mouvements (CSV)](#14-personnaliser-les-options-de-mouvements-csv)
15. [Compatibilité des fichiers](#15-compatibilité-des-fichiers)

---

## 1. Présentation

L'**Éditeur Chorégraphique ASL-FFE** est un logiciel destiné aux clubs de sabre laser ASL-FFE,
mais il peut être adapté pour l'escrime artistique. Il permet de :

- Rédiger et structurer des chorégraphies (Kata, Duel, Bataille, Ensemble)
- Décrire précisément les mouvements de chaque combattant, action par action
- Sauvegarder les chorégraphies dans un fichier XML portable (format `.chore`)
- Exporter la chorégraphie complète en PDF pour la soumettre aux juges ou l'imprimer

Le logiciel fonctionne sur **Windows, macOS et Linux**.

---

## 2. Ce qui change par rapport à la V2

| V2 | V3 |
|---|---|
| Une fenêtre principale qui ouvre d'autres fenêtres (combattants, phrases, actions) | **Une seule fenêtre à onglets** : Projet, Combattants, Assistants, Chorégraphie |
| Boutons « Mettre à jour » / « Valider et fermer » | Les modifications sont **appliquées immédiatement** |
| Une phrase d'armes à la fois | **Plusieurs phrases affichables** à la suite dans le même tableau |
| Toutes les colonnes de tous les combattants toujours affichées | **Filtres** : un seul combattant, ou seulement les colonnes utiles |
| Une liste déroulante dans chaque case, à la souris | Tableau **façon tableur, utilisable au clavier**, avec **recherche** dans les listes, copier / coller, annuler |
| Couleurs des combattants imposées | **Couleurs personnalisables** (interface et PDF) |
| Redémarrer le logiciel après modification du CSV | **Rechargement du CSV à chaud** (touche F5) |
| CSV caché dans `_internal/` (Windows) | CSV **à côté de l'exécutable**, facile à modifier |
| PDF : texte long qui déborde sur la case voisine | PDF : **retour à la ligne** dans les cases |
| Supprimer un combattant laissait ses mouvements dans les actions | Ses mouvements sont supprimés, les cibles qui le visaient remises à « aucune » |

La liste des mouvements (`OptionsMouvements.csv`) a aussi été mise à jour d'après le
cahier technique : les **postures de garde** (prime, seconde, tierce, quarte…) sont
disponibles dans les colonnes **Zone**.

---

## 3. Installation et lancement

### Télécharger la bonne version

Les fichiers se trouvent dans la page **Releases** du dépôt GitHub
(section *Assets* de la version voulue) :

| Système | Archive à télécharger | Mode de fonctionnement |
|---|---|---|
| Windows | `EditeurChore-windows-<version>.zip` | Exécutable autonome, rien à installer |
| macOS | `EditeurChore-macos-linux-<version>.zip` | Script d'installation + Python |
| Linux | `EditeurChore-macos-linux-<version>.zip` | Script d'installation + Python |

---

### Installation Windows

La version Windows est un exécutable autonome. Python n'est pas nécessaire.

1. Téléchargez `EditeurChore-windows-<version>.zip`
2. Clic droit sur le zip → **Extraire tout...** (ne lancez pas le logiciel depuis le zip)
3. Ouvrez le dossier `EditeurChore` et double-cliquez sur **`EditeurChore.exe`**

```
EditeurChore/
├── EditeurChore.exe          ← le logiciel
├── OptionsMouvements.csv     ← la liste des mouvements, modifiable
└── _internal/                ← fichiers du logiciel, ne pas toucher
```

> **Note :** au premier lancement, Windows peut afficher « Windows a protégé votre ordinateur ».
> Cliquez sur **Informations complémentaires** puis **Exécuter quand même**.
> Ce message apparaît car le logiciel n'est pas signé avec un certificat commercial.

---

### Installation macOS

La version macOS fonctionne avec Python. Un script d'installation fait tout le travail.

#### Prérequis — Installer Python

1. Rendez-vous sur `https://www.python.org/downloads/macos/`
2. Cliquez sur **Download Python 3.x.x** et lancez l'installation
   (**Continuer** à chaque étape, puis **Installer**).
3. À la fin, une fenêtre de dossier s'ouvre : double-cliquez sur
   **`Install Certificates.command`** et attendez qu'il se termine.

> Cette dernière étape est obligatoire : sans elle, le script d'installation
> échouera au téléchargement des dépendances.

#### Installation du logiciel

1. Téléchargez `EditeurChore-macos-linux-<version>.zip` et décompressez-le dans vos **Documents**.

```
EditeurChore-macos-linux/
├── installer_macos.sh        ← script d'installation macOS
├── installer_linux.sh        ← script d'installation Linux
├── shell.nix                 ← environnement NixOS
└── choregraphie_editor/
    ├── main.py
    └── OptionsMouvements.csv ← la liste des mouvements, modifiable
```

2. Ouvrez le **Terminal** (`Cmd + Espace` → tapez **Terminal** → Entrée).
3. Lancez le script d'installation (astuce : tapez `bash ` puis glissez le fichier
   `installer_macos.sh` depuis le Finder dans le Terminal, puis Entrée) :

```bash
bash ~/Documents/EditeurChore-macos-linux/installer_macos.sh
```

4. Le script :
   - vérifie que Python 3.10+ est disponible ;
   - crée un environnement virtuel `venv/` dans le dossier ;
   - installe PyQt6 et ReportLab ;
   - crée le lanceur **`Lancer_Editeur.command`** et un raccourci sur le Bureau.

#### Lancer le logiciel

- **Double-cliquez** sur `Lancer_Editeur.command` (dans le dossier ou sur le Bureau)
- **Ou** dans le Terminal : `~/Documents/EditeurChore-macos-linux/lancer_chore.sh`

> **Premier lancement :** si macOS affiche « impossible d'ouvrir car le développeur
> ne peut pas être identifié », faites **clic droit → Ouvrir → Ouvrir quand même**.
> macOS mémorise l'autorisation.

---

### Installation Linux

Le script détecte votre distribution et installe Python si nécessaire
(Ubuntu, Debian, Linux Mint, Fedora, Arch, Manjaro, openSUSE…).

1. Téléchargez `EditeurChore-macos-linux-<version>.zip` et décompressez-le
   (Documents, clé USB…).
2. Ouvrez un terminal dans le dossier extrait
   (clic droit dans le dossier → **Ouvrir un terminal ici**).
3. Lancez le script :

```bash
bash installer_linux.sh
```

> Le mot de passe administrateur (`sudo`) peut être demandé si Python
> n'est pas encore installé.

4. Le script crée l'environnement virtuel, installe PyQt6 et ReportLab, puis crée
   le lanceur `lancer_chore.sh`, une entrée dans le **menu d'application**
   et un raccourci sur le Bureau.

#### Lancer le logiciel

- Icône du Bureau, **ou** menu d'application, **ou** dans le terminal : `./lancer_chore.sh`

#### NixOS

Utilisez le fichier `shell.nix` fourni :

```bash
nix-shell
```

```bash
cd choregraphie_editor && python main.py
```

---

### Mettre à jour le logiciel

- **Windows :** remplacez le dossier `EditeurChore` par le nouveau. Pensez à garder une
  copie de votre `OptionsMouvements.csv` si vous l'avez modifié.
- **macOS / Linux :** remplacez le dossier `choregraphie_editor/` par le nouveau ;
  le dossier `venv/` et les lanceurs restent valables.

> Vos fichiers `.chore` ne sont jamais stockés dans le dossier du logiciel :
> une mise à jour ne les touche pas.

---

## 4. Interface principale : les onglets

Tout se passe dans une seule fenêtre. En haut, la barre **Fichier et export**
(Nouveau, Ouvrir, Enregistrer, Enregistrer sous, format de page, Générer PDF),
puis quatre onglets :

| Onglet | Raccourci | Contenu |
|---|---|---|
| **Projet** | `Ctrl+1` | Titre, club, durées, catégorie, intrigue |
| **Combattants** | `Ctrl+2` | Liste des escrimeurs et leur fiche (dont la couleur) |
| **Assistants** | `Ctrl+3` | Assistants plateau / figurants |
| **Chorégraphie** | `Ctrl+4` | Phrases d'armes et tableau des actions |

Les menus en haut de la fenêtre :

- **Fichier** : nouveau, ouvrir, enregistrer, quitter ;
- **Outils** : recharger `OptionsMouvements.csv` (`F5`), ouvrir `OptionsMouvements.csv` ;
- **Affichage** : changer d'onglet ;
- **Aide** : **Raccourcis clavier** (`F1`), à propos.

L'interface suit le thème clair ou sombre de votre système :

![Thème sombre](./Images/v3/v3_theme_sombre.png)

---

## 5. Onglet Projet

![Onglet Projet](./Images/v3/v3_onglet_projet.png)

1. Cliquez sur **Nouveau** (ou `Ctrl+N`).
2. Remplissez les informations générales :
   - **Titre** : nom de la chorégraphie ;
   - **Club** : nom du club ;
   - **Durée** : au format `03m:45s`, ou en secondes (`250s`) ;
   - **Durée d'opposition** : même format ;
   - **Intrigue** : texte libre (scénario, musiques, informations à transmettre).
3. Ajoutez les combattants (onglet **Combattants**).
4. La **catégorie** est calculée automatiquement :

| Nombre de combattants | Catégorie |
|---|---|
| 1 | Kata |
| 2 | Duel |
| 3 et plus | Bataille |
| 3 et plus + case **Mouvement d'ensemble** cochée | Ensemble |

---

## 6. Onglet Combattants (et leurs couleurs)

![Onglet Combattants et choix de la couleur](./Images/v3/v3_couleur_combattant.png)

La liste est à gauche, la fiche du combattant sélectionné à droite.
**Les modifications sont appliquées immédiatement**, il n'y a plus de bouton « Valider ».

- **Ajouter** : crée un combattant (ID attribué automatiquement), puis remplissez sa fiche.
- **Nom** et **Prénom** sont obligatoires : un champ vidé est entouré de rouge et
  l'ancienne valeur est conservée.
- **Monter / Descendre** : change l'ordre des combattants (ordre du tableau et du PDF).
- **Supprimer** : après confirmation, supprime aussi ses mouvements dans toutes les actions,
  et les cibles qui le visaient sont remises à « aucune ».

### Choisir la couleur d'un combattant

Le champ **Couleur** de la fiche propose :

- les **8 teintes prédéfinies** (Bleu, Vert, Rouge, Jaune, Violet, Orange, Cyan, Gris) ;
- **Autre couleur...** : n'importe quelle couleur, avec le sélecteur de couleur ;
- **Automatique** : revient à la couleur attribuée par défaut.

La couleur est utilisée partout : cartes de l'onglet Chorégraphie, colonnes du tableau,
et PDF. Le logiciel en déduit automatiquement des variantes lisibles (fond clair pour le
PDF et le thème clair, fond foncé pour le thème sombre).

> Si deux combattants ont la même couleur, un message orange l'indique sous le champ
> (« Même couleur que : ... »).

---

## 7. Onglet Assistants

Fonctionnement identique à l'onglet Combattants. Champs disponibles :

| Champ | Obligatoire | Description |
|---|---|---|
| Nom | Oui | Nom de famille |
| Prénom | Oui | Prénom |
| Licence | Non | Numéro de licence FFE |
| Rôle | Non | Fonction dans la chorégraphie (texte libre : assistant, figurant…) |

---

## 8. Onglet Chorégraphie

![Onglet Chorégraphie](./Images/v3/v3_choregraphie.png)

La chorégraphie est organisée en deux niveaux :

```
Chorégraphie
├── Phrase d'armes 1
│   ├── Action 1  (mouvements simultanés de tous les combattants)
│   ├── Action 2
│   └── Action 3
└── Phrase d'armes 2
    ├── Action 1
    └── Action 2
```

L'onglet se divise en deux parties :

- **À gauche**
  - **Combattants** : une carte colorée par combattant (ID, nom, capitaine).
    Les cartes servent aussi de **filtre** (voir [section 11](#11-filtrer-laffichage--combattants-et-colonnes)).
  - **Phrases d'armes** : la liste des phrases et leurs boutons.
- **À droite**
  - la **description** de la phrase affichée, modifiable directement ;
  - le bouton **Recharger le CSV** ;
  - les boutons des actions et la ligne **Colonnes** ;
  - le **tableau des actions**.

La séparation entre les deux parties (et entre les cartes et la liste des phrases)
peut être déplacée à la souris.

---

## 9. Les phrases d'armes

Une **phrase d'armes** regroupe une séquence d'actions cohérentes
(une attaque, une riposte, un désarmement…).

| Bouton | Action | Clavier |
|---|---|---|
| **Ajouter** | Nouvelle phrase après la phrase sélectionnée | `Ctrl+Maj+N` |
| **Supprimer** | Supprime la ou les phrases sélectionnées (après confirmation) | `Suppr` dans la liste |
| **Monter / Descendre** | Change l'ordre (numéros recalculés) | `Alt+Haut` / `Alt+Bas` dans la liste |
| **Afficher toutes les phrases** | Sélectionne toutes les phrases | `Ctrl+A` dans la liste |

- **Description** : sélectionnez une phrase, puis modifiez le champ en haut à droite
  (`Ctrl+E` pour y aller directement). La liste se met à jour en même temps.
- **Phrase suivante / précédente** : `Alt+Page suivante` / `Alt+Page précédente`.
- Le nombre d'actions de chaque phrase est indiqué entre parenthèses dans la liste.

### Afficher plusieurs phrases

**Ctrl + clic** ou **Maj + clic** dans la liste pour sélectionner plusieurs phrases :
leurs actions s'affichent à la suite, séparées par une ligne-titre grise, et sont
numérotées « phrase.action » (1.1, 1.2, 2.1…).

![Plusieurs phrases affichées](./Images/v3/v3_plusieurs_phrases.png)

> La description ne se modifie que lorsqu'une seule phrase est sélectionnée.

---

## 10. Le tableau des actions

Une **action** est un instant de la chorégraphie où tous les combattants
effectuent leurs mouvements en même temps. Le tableau affiche **une ligne par action**
et **un groupe de colonnes par combattant**, dans sa couleur.

| Colonne | Description |
|---|---|
| **Main D** | Technique de la main droite |
| **Zone MD** | Zone visée ou posture de garde de la main droite |
| **Cible MD** *(3 combattants et plus)* | Combattant visé par la main droite |
| **Main G** | Technique de la main gauche |
| **Zone MG** | Zone visée ou posture de garde de la main gauche |
| **Cible MG** *(3 combattants et plus)* | Combattant visé par la main gauche |
| **Déplacement** | Type de déplacement |
| **Commentaire** | Note libre |

### Gérer les actions

| Bouton | Action | Clavier |
|---|---|---|
| **Ajouter action** | Insère une action **après la ligne sélectionnée** (à la fin s'il n'y en a pas) | `Inser` |
| **Supprimer action** | Supprime l'action sélectionnée (après confirmation), les suivantes sont renumérotées | `Ctrl+Suppr` |
| **Monter / Descendre** | Déplace l'action dans sa phrase | `Alt+Haut` / `Alt+Bas` |

### Saisir un mouvement

Le tableau fonctionne comme un tableur :

- **Se déplacer** : flèches, `Tab` / `Maj+Tab`, ou clic. Les lignes-titres sont sautées.
- **Ouvrir la liste d'une case** : `Entrée`, `F2`, double-clic, ou clic sur la
  petite flèche à droite de la case.
- **Chercher dans la liste** : sélectionnez une case et **tapez directement** quelques
  lettres. La liste ne montre plus que les mouvements qui contiennent ce texte ;
  `Entrée` choisit le premier, ou utilisez les flèches puis `Entrée`.
- **Annuler la saisie** en cours : `Échap`.
- **Commentaire** : tapez le texte puis `Entrée`.
- **Cible** : la liste des combattants, chacun dans sa couleur, plus « (aucune) ».

![Recherche dans la liste en tapant « quar »](./Images/v3/v3_saisie_clavier.png)

> Seules les valeurs de la liste (`OptionsMouvements.csv`) sont acceptées dans les
> colonnes Main, Zone et Déplacement. Une valeur inconnue est ignorée et un message
> s'affiche en bas de la fenêtre.

### Vider, copier, coller, annuler

- **Sélectionner plusieurs cases** : `Maj` + flèches, `Maj` + clic, ou `Ctrl` + clic.
- **Vider** les cases sélectionnées : `Suppr`.
- **Copier / coller** : `Ctrl+C` / `Ctrl+V`. Le collage part de la case sélectionnée,
  vers la droite et vers le bas (en sautant les colonnes masquées). Pratique pour
  recopier les mouvements d'un combattant à un autre. Les données copiées sont
  aussi compatibles avec un tableur (Excel, LibreOffice).
- **Annuler** la dernière modification de cases (saisie, `Suppr`, collage) : `Ctrl+Z`
  (plusieurs fois pour remonter plus loin).

---

## 11. Filtrer l'affichage : combattants et colonnes

Sur une Bataille ou un Ensemble, le tableau devient vite très large.
Les filtres permettent de **n'afficher que ce qui est utile**. Ils ne changent que
l'affichage : **rien n'est supprimé**, et les filtres ne sont **pas enregistrés**
dans le fichier `.chore`.

### N'afficher qu'un combattant

- **Clic sur la carte** d'un combattant (à gauche) : seules ses colonnes restent affichées.
  Sa carte est encadrée, les autres sont grisées.
- **Nouveau clic** sur la même carte : tout le monde est réaffiché.
- **Ctrl + clic** sur d'autres cartes : ajoute ou retire des combattants de l'affichage.
- Au clavier : `Alt+1` … `Alt+9` (1re … 9e carte), `Alt+Maj+1` … `9` pour ajouter / retirer.

![Un seul combattant affiché](./Images/v3/v3_filtre_combattant.png)

### Choisir les colonnes

- **Pour tous les combattants** : la ligne **Colonnes** au-dessus du tableau.
  Décochez par exemple **Main G** si personne n'utilise la main gauche.
  Une case grisée signifie que la colonne est affichée pour certains combattants seulement.
- **Pour un seul combattant** : bouton **Colonnes** de sa carte. Exemple : une personne
  qui ne combat qu'à la main droite → choix rapide **Seulement main droite + déplacement**.
  La carte indique alors le nombre de colonnes affichées (« Colonnes : 4/8 »).

![Colonnes choisies pour un combattant](./Images/v3/v3_filtre_colonnes.png)

### Tout réafficher

Bouton **Tout afficher** (en haut à droite du tableau) ou `Alt+0`.

---

## 12. Raccourcis clavier

La liste complète s'affiche dans le logiciel avec **`F1`** (menu Aide › Raccourcis clavier).

![Liste des raccourcis (F1)](./Images/v3/v3_raccourcis.png)

| Général | |
|---|---|
| `Ctrl+1` … `Ctrl+4` | Onglet Projet / Combattants / Assistants / Chorégraphie |
| `Ctrl+N` / `Ctrl+O` | Nouveau projet / Ouvrir |
| `Ctrl+S` / `Ctrl+Maj+S` | Enregistrer / Enregistrer sous |
| `F5` | Recharger `OptionsMouvements.csv` |
| `F1` | Liste des raccourcis |

| Tableau des actions | |
|---|---|
| Flèches, `Tab`, `Maj+Tab` | Se déplacer de case en case |
| `Entrée`, `F2`, double-clic | Ouvrir la liste de la case |
| Taper du texte | Chercher dans la liste |
| `Échap` | Annuler la saisie en cours |
| `Suppr` | Vider les cases sélectionnées |
| `Ctrl+C` / `Ctrl+V` | Copier / coller des cases |
| `Ctrl+Z` | Annuler la dernière modification de cases |
| `Inser` | Ajouter une action après la ligne courante |
| `Ctrl+Suppr` | Supprimer l'action courante |
| `Alt+Haut` / `Alt+Bas` | Monter / descendre l'action |

| Filtres | |
|---|---|
| `Alt+1` … `Alt+9` | N'afficher que le 1er … 9e combattant (re-appui : tous) |
| `Alt+Maj+1` … `9` | Ajouter / retirer ce combattant de l'affichage |
| `Alt+0` | Tout afficher |

| Phrases d'armes | |
|---|---|
| `Alt+Page préc.` / `Alt+Page suiv.` | Phrase précédente / suivante |
| `Ctrl+Maj+N` | Nouvelle phrase |
| `Ctrl+E` | Modifier la description de la phrase |
| `F6` | Passer de la liste des phrases au tableau et inversement |
| Dans la liste : `Suppr` | Supprimer la ou les phrases |
| Dans la liste : `Alt+Haut` / `Alt+Bas` | Déplacer la phrase |
| Dans la liste : `Entrée` | Aller au tableau |

---

## 13. Sauvegarder, ouvrir, exporter en PDF

### Enregistrer et ouvrir

- `Ctrl+S` ou **Enregistrer** : sauvegarde dans le fichier courant.
- `Ctrl+Maj+S` ou **Enregistrer sous** : choisir un nouvel emplacement.
- `Ctrl+O` ou **Ouvrir** : ouvrir un fichier `.chore`.

S'il reste des modifications non enregistrées, le logiciel propose de les enregistrer
avant d'ouvrir un autre projet ou de quitter. Un astérisque `*` dans le titre de la
fenêtre signale des modifications non enregistrées.

> Si vous envoyez un fichier `.chore` créé avec un CSV personnalisé,
> transmettez aussi votre `OptionsMouvements.csv`.

### Exporter en PDF

1. Choisissez le **format de page** : A4 Paysage *(recommandé)*, A4 Portrait,
   A3 Paysage, A3 Portrait.
2. Cliquez sur **Générer PDF** et choisissez l'emplacement du fichier.

| Page | Contenu |
|---|---|
| **Page de garde** | Titre, club, catégorie, durées, intrigue, combattants avec leur couleur, assistants |
| **Une page par phrase** | Légende des couleurs, puis un bloc par combattant avec ses mouvements action par action |

![Exemple de page de phrase dans le PDF](./Images/v3/v3_pdf.png)

- Les textes longs **passent à la ligne** dans leur case.
- Au-delà de 8 actions, la phrase continue sur une nouvelle page (« suite »).
- Les lignes vides (par exemple Main G jamais utilisée) ne sont pas imprimées.
- Les filtres d'affichage n'ont **pas d'effet sur le PDF** : il contient toujours tout.

---

## 14. Personnaliser les options de mouvements (CSV)

Les listes du tableau (Main, Zone, Déplacement) viennent du fichier
`OptionsMouvements.csv`.

### Emplacement du fichier

| Système | Emplacement |
|---|---|
| Windows | À côté de `EditeurChore.exe` |
| macOS / Linux | `choregraphie_editor/OptionsMouvements.csv` |

Le menu **Outils › Ouvrir OptionsMouvements.csv…** ouvre directement le fichier utilisé.

### Format du fichier

Ouvrez-le avec un éditeur de texte ou un tableur (Excel, LibreOffice Calc).
Le séparateur est le **point-virgule** `;`.

```
Main;Deplacement;Zone

Attaque;Fente;Zone 1
Parade;Esquive;Zone 2
Estoc;Volte;Tierce
Feinte;Balestra;Quarte
```

- **Main** : listes « Main D » et « Main G » ;
- **Deplacement** : liste « Déplacement » ;
- **Zone** : listes « Zone MD » et « Zone MG » (zones du corps et postures de garde).

Les colonnes sont indépendantes : une ligne peut ne remplir qu'une colonne.
Une case vide est toujours proposée en haut des listes.

### Prendre en compte les modifications sans redémarrer

Enregistrez le CSV, puis dans le logiciel : **`F5`**, menu **Outils › Recharger
OptionsMouvements.csv**, ou bouton **Recharger le CSV**. Les listes sont mises à jour
immédiatement, sans perdre votre travail. Si le fichier est illisible, l'ancienne liste
est conservée et un message l'explique.

> Une valeur déjà saisie dans un projet mais absente du nouveau CSV n'est pas perdue :
> elle reste affichée et enregistrée.

---

## 15. Compatibilité des fichiers

- Les fichiers `.chore` de la **V1** et de la **V2** s'ouvrent normalement en V3.
- Un fichier enregistré en **V3** s'ouvre en V2. Seule nouveauté du format : la
  **couleur choisie** d'un combattant (balise `Couleur`), écrite seulement si une couleur
  est choisie. La V2 l'ignore et reprend les couleurs automatiques.
- Les filtres d'affichage ne sont pas enregistrés dans le fichier.

---

*Éditeur Chorégraphique ASL-FFE — Version 3 (développement) | Sabre Laser et Escrime Artistique*
