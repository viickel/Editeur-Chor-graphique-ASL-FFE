# Éditeur de Projet Chorégraphique V3 🕺⚔️

Bienvenue sur le dépôt officiel de l'Éditeur de Projet Chorégraphique. Cet outil vous permet de structurer, personnaliser et exporter vos chorégraphies et enchaînements (conçu pour les normes ASL-FFE, il reste parfaitement adaptable à l'escrime artistique).


## 📖 Documentation
Pour apprendre à utiliser l'éditeur, consultez notre guide détaillé :
**[👉 Lire le wiki d'utilisation](https://github.com/viickel/Editeur-Chor-graphique-ASL-FFE/wiki)**


## 🚀 Téléchargement

Vous pouvez récupérer la dernière version stable de l'Éditeur Chorégraphique ici :

**[👉 Télécharger la version Windows](https://github.com/viickel/Editeur-Chor-graphique-ASL-FFE/releases/latest)**

**Version de test V3 (pré-version, pour essayer les nouveautés) :**
**[👉 Télécharger la V3 bêta 2](https://github.com/viickel/Editeur-Chor-graphique-ASL-FFE/releases/tag/v3.0-beta2)**
La V2.1 reste la version officielle exigée par la FFE cette saison.

Un exécutable est fourni **uniquement pour Windows**. Sous **macOS** et **Linux**, utilisez les scripts d'installation
(`installer_macos.sh` / `installer_linux.sh`) qui créent un environnement Python et un lanceur.

# 🆕 Quoi de neuf en V3 ?

    Navigation par onglets : Projet, Combattants, Assistants et Chorégraphie dans une seule fenêtre (plus de fenêtres qui s'ouvrent les unes sur les autres).

    Onglet Chorégraphie : à gauche les combattants avec le rappel de leur couleur, puis la liste des phrases d'armes avec les boutons Ajouter / Supprimer / Monter / Descendre ; à droite le tableau des actions.

    Affichage de plusieurs phrases : Ctrl + clic ou Maj + clic dans la liste pour afficher plusieurs phrases à la suite dans le tableau (bouton « Afficher toutes les phrases »).

    Lexiques au choix : liste « Lexique » toujours visible en haut de la fenêtre (OptionsMouvements.csv + les CSV du dossier « Lexiques »), pour passer du sabre laser à l'escrime artistique ou au lexique de votre club. Rechargement à chaud (F5) sans fermer le logiciel.

    Termes absents du lexique : signalés par un bandeau et des cases encadrées en rouge ; on peut les ajouter au lexique en cours, les remplacer par un terme existant, ou les laisser.

    Archive zip (menu Fichier) : projet + lexique + PDF au choix en un seul fichier, par exemple pour un juge, qui peut lire le PDF ou ouvrir le tableau dans le logiciel.

    Filtre par combattant : un clic sur la carte colorée d'un combattant (nom + ID) n'affiche que ses colonnes ; un nouveau clic réaffiche tout le monde. Ctrl + clic pour afficher plusieurs combattants. Raccourcis Alt+1 … Alt+9, Alt+0 pour tout réafficher.

    Filtre de colonnes : la ligne « Colonnes » au-dessus du tableau masque une colonne pour tous les combattants (Main G, Cible, Commentaire…) ; le bouton « Colonnes » de chaque carte règle les colonnes d'un seul combattant (ex. une personne qui ne fait que de la main droite). Ces filtres ne changent que l'affichage : rien n'est supprimé ni enregistré dans le fichier .chore.

    Couleurs des combattants personnalisables : onglet Combattants › Couleur (8 teintes prédéfinies, « Autre couleur... » pour n'importe quelle couleur, ou « Automatique »). La couleur est utilisée dans le tableau, la légende et le PDF, en thème clair comme sombre ; un avertissement signale deux combattants de même couleur. Elle est enregistrée dans le fichier .chore (balise ignorée par la V2, qui reprend alors les couleurs automatiques).

    Tableau façon tableur, utilisable au clavier : flèches / Tab pour se déplacer, Entrée ou F2 pour ouvrir la liste, ou taper directement pour chercher (« quar » → Quarte), Suppr pour vider, Ctrl+C / Ctrl+V pour copier des cases, Ctrl+Z pour annuler, Inser pour ajouter une action, Ctrl+Suppr pour la supprimer, Alt+Haut / Alt+Bas pour la déplacer. Liste complète des raccourcis : menu Aide › Raccourcis clavier (F1).

# 🚀 Quoi de neuf en V2.0 ?

    Multi-OS : Fonctionne nativement sur Windows, macOS et Linux.

    Simplicité d'utilisation : Plus aucune installation requise. Téléchargez, décompressez et lancez le logiciel.

    Personnalisation facilitée : Vos options sont désormais stockées dans un dossier externe, simple à modifier.

    Rendu PDF optimisé : Génération de rapports encore plus propres et professionnels.

# 📦 Installation et Lancement

    Windows : téléchargez l'archive EditeurChore-windows, extrayez-la puis double-cliquez sur EditeurChore.exe.

    macOS : lancez ./installer_macos.sh depuis le dossier du dépôt, puis double-cliquez sur Lancer_Editeur.command.

    Linux : lancez ./installer_linux.sh depuis le dossier du dépôt, puis utilisez l'entrée de menu ou lancer_chore.sh.

# ⚙️ Personnalisation (Vos Mouvements)

Vous souhaitez adapter les menus déroulants à vos besoins ? Rien de plus simple :

    Windows : modifiez le fichier OptionsMouvements.csv situé à côté de EditeurChore.exe.

    macOS / Linux : modifiez choregraphie_editor/OptionsMouvements.csv.

    Enregistrez, puis dans le logiciel : menu Outils › Recharger le lexique (ou F5). Inutile de fermer le logiciel.

# ⚠️ Note : Si vous partagez vos fichiers .chore avec d'autres personnes, assurez-vous de leur transmettre également votre fichier CSV personnalisé pour que les données correspondent.

# 🎥 Tutoriel Vidéo

Pour vous guider pas à pas dans l'utilisation du logiciel, découvrez notre tutoriel vidéo complet :

TOURNAGE EN COURS

Cette version 3 est nouvelle. Si vous utilisez macOS ou Linux, n'hésitez pas à me faire un retour sur le fonctionnement du logiciel via les Issues du dépôt GitHub. Toute aide pour améliorer le code est la bienvenue !
