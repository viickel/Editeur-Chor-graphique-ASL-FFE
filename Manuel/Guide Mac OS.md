# Éditeur Chorégraphique ASL-FFE
## Guide d'installation macOS — Version simple

> Ce guide est rédigé pour des utilisateurs sans connaissance en informatique.
> Suivez les étapes dans l'ordre, sans en sauter aucune.
> Durée totale : environ 15 minutes.

---

## Ce dont vous avez besoin

- Un Mac sous macOS 11 (Big Sur) ou plus récent
- Une connexion internet
- Environ 500 Mo d'espace disponible sur le disque

---

## ÉTAPE 1 — Télécharger Python

Python est le moteur qui fait fonctionner le logiciel. Il est gratuit et sans danger.

**1.1** Ouvrez votre navigateur (Safari, Chrome…) et allez sur :
```
https://www.python.org/downloads/macos/
```

**1.2** Cliquez sur le gros bouton jaune **"Download Python 3.x.x"**
(le numéro exact importe peu, prenez la version proposée par défaut).

**1.3** Une fois téléchargé, double-cliquez sur le fichier `.pkg` dans votre dossier
Téléchargements pour lancer l'installation.

**1.4** Cliquez sur **Continuer** à chaque étape, puis sur **Installer**.
Entrez votre mot de passe Mac si demandé.

**1.5** À la fin de l'installation, une fenêtre de dossier s'ouvre automatiquement.
Double-cliquez sur **"Install Certificates.command"**.
Une fenêtre noire s'ouvre, attend quelques secondes, puis se ferme.
C'est normal, ne la fermez pas vous-même.

> ⚠️ Cette dernière étape est obligatoire. Sans elle, le logiciel
> ne pourra pas se connecter à internet pour certaines fonctions.

---

## ÉTAPE 2 — Télécharger le logiciel

**2.1** Allez sur la page GitHub du projet :
```
https://github.com/viickel/Editeur-Chor-graphique-ASL-FFE
```

**2.2** Cliquez sur le bouton vert **"Code"**, puis sur **"Download ZIP"**.

**2.3** Un fichier ZIP se télécharge dans votre dossier Téléchargements.
Double-cliquez dessus pour le décompresser.
Un nouveau dossier apparaît : **Editeur-Chor-graphique-ASL-FFE-master**.

**2.4** Déplacez ce dossier à un endroit définitif sur votre Mac,
par exemple dans vos **Documents** :

```
📁 Documents/
└── Editeur-Chor-graphique-ASL-FFE-master/
    └── choregraphie_editor/
        └── main.py   ← c'est le fichier qui lance le logiciel
```

> 💡 Ne laissez pas le dossier dans Téléchargements, il pourrait être
> supprimé lors d'un nettoyage. Placez-le dans Documents ou sur le Bureau.

---

## ÉTAPE 3 — Installer les dépendances

Les dépendances sont des composants supplémentaires dont le logiciel a besoin.
On les installe en une seule commande.

**3.1** Ouvrez le **Terminal**.
Pour le trouver : appuyez sur `Cmd + Espace`, tapez **Terminal**, appuyez sur Entrée.

**3.2** Dans le Terminal, tapez la commande suivante et appuyez sur Entrée :

```bash
pip3 install PyQt6 reportlab
```

> Si un message d'erreur mentionne `--break-system-packages`, tapez plutôt :
> ```bash
> pip3 install PyQt6 reportlab --break-system-packages
> ```

**3.3** Des lignes de texte défilent pendant environ 1 à 2 minutes.
Attendez que le Terminal s'arrête et vous redonne la main
(vous revoyez l'invite de commande `%` ou `$`).

**3.4** Vérifiez que l'installation a réussi en tapant :

```bash
python3 -c "import PyQt6; print('OK')"
```

Si le Terminal affiche `OK`, tout est prêt. Passez à l'étape 4.

---

## ÉTAPE 4 — Créer le fichier de lancement

Pour ne pas avoir à ouvrir le Terminal à chaque fois,
nous allons créer un raccourci cliquable.

**4.1** Ouvrez le **TextEdit** (Éditeur de texte).
Pour le trouver : `Cmd + Espace` → tapez **TextEdit** → Entrée.

**4.2** Dans le menu en haut : **Format → Convertir en texte brut**.

**4.3** Copiez-collez exactement ce texte dans TextEdit :

```
#!/bin/bash
cd "$(dirname "$0")"
python3 "./Editeur-Chor-graphique-ASL-FFE-master/choregraphie_editor/main.py"
```

**4.4** Sauvegardez le fichier :
- `Cmd + S`
- Naviguez vers vos **Documents**
- Nommez le fichier : `lancer_chore.sh`
- Décochez "Ajouter l'extension .txt" si la case est cochée
- Cliquez sur **Enregistrer**

**4.5** Retournez dans le Terminal et rendez le script exécutable
en tapant cette commande (copiez-la telle quelle) :

```bash
chmod +x ~/Documents/lancer_chore.sh
```

---

## ÉTAPE 5 — Lancer le logiciel

**5.1** Dans le Terminal, tapez :

```bash
~/Documents/lancer_chore.sh
```

L'interface du logiciel doit s'ouvrir. 🎉

---

## ÉTAPE 6 — Créer un raccourci sur le Bureau (optionnel)

Pour lancer le logiciel d'un double-clic sans ouvrir le Terminal :

**6.1** Ouvrez **Automator**.
Pour le trouver : `Cmd + Espace` → tapez **Automator** → Entrée.

**6.2** Cliquez sur **Nouveau document**, puis choisissez **Application** → **Choisir**.

**6.3** Dans la barre de recherche à gauche, tapez **shell**.
Double-cliquez sur **"Exécuter un script Shell"**.

**6.4** Dans la zone de texte qui apparaît, effacez ce qui est écrit
et collez ceci :

```bash
~/Documents/lancer_chore.sh
```

**6.5** Cliquez sur **Fichier → Enregistrer**.
- Nommez l'application : `Éditeur Chorégraphique ASL-FFE`
- Choisissez le **Bureau** comme emplacement
- Cliquez sur **Enregistrer**

**6.6** Une icône apparaît sur votre Bureau.
Double-cliquez dessus pour lancer le logiciel directement.

> ⚠️ Si macOS affiche "impossible d'ouvrir car le développeur ne peut pas
> être identifié" : faites un **clic droit** sur l'icône → **Ouvrir** →
> **Ouvrir quand même**. Vous n'aurez à faire cela qu'une seule fois.

---

## Problèmes fréquents

### ❌ "python3 : commande introuvable"

Python n'est pas installé ou mal installé.
Recommencez l'étape 1 depuis le début.

### ❌ "No module named 'PyQt6'"

Les dépendances ne sont pas installées.
Recommencez l'étape 3.

### ❌ Le logiciel s'ouvre mais l'interface est toute blanche ou grise

Tapez cette commande dans le Terminal puis relancez :

```bash
pip3 install --upgrade PyQt6
```

### ❌ "Permission denied" sur lancer_chore.sh

```bash
chmod +x ~/Documents/lancer_chore.sh
```

### ❌ Je ne retrouve pas le dossier du logiciel

Ouvrez le Finder, cliquez sur **Documents** dans la colonne de gauche.
Le dossier `Editeur-Chor-graphique-ASL-FFE-master` doit s'y trouver.

---

## Mettre à jour le logiciel

Quand une nouvelle version est disponible :

**1.** Téléchargez le nouveau ZIP depuis GitHub (étape 2).

**2.** Supprimez l'ancien dossier `Editeur-Chor-graphique-ASL-FFE-master`
dans vos Documents.

**3.** Décompressez le nouveau ZIP dans Documents.

**4.** Le fichier `lancer_chore.sh` et le raccourci Bureau n'ont pas
besoin d'être recréés. Ils continuent de fonctionner.

> 💡 Vos chorégraphies sauvegardées (fichiers `.chore`) ne sont pas
> dans le dossier du logiciel. Elles sont à l'endroit où vous les avez
> enregistrées et ne seront jamais supprimées lors d'une mise à jour.

---

## Besoin d'aide ?

Si le problème persiste après avoir suivi ce guide,
signalez-le sur la page GitHub du projet en indiquant :
- La version de votre macOS (Menu Apple → À propos de ce Mac)
- Le message d'erreur exact affiché dans le Terminal


---

*Éditeur Chorégraphique ASL-FFE — Guide macOS | ASL-FFE Escrime Artistique*
