#!/usr/bin/env bash
# ============================================================
# Éditeur Chorégraphique ASL-FFE
# Script d'installation automatique — Linux
# Compatible : Ubuntu, Debian, Fedora, Arch, Mint, openSUSE, NixOS
#
# Ce script :
#   1. Détecte la distribution et installe Python si nécessaire
#   2. Crée l'environnement virtuel (venv)
#   3. Installe les dépendances PyQt6 et ReportLab
#   4. Crée le script de lancement et l'entrée de menu .desktop
#
# Utilisation :
#   chmod +x installer_linux.sh
#   ./installer_linux.sh
# ============================================================

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Se placer dans le dossier du script (racine du repo git)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo ""
echo -e "${BLUE} ================================================${NC}"
echo -e "${BLUE}  Éditeur Chorégraphique ASL-FFE${NC}"
echo -e "${BLUE}  Installation automatique — Linux${NC}"
echo -e "${BLUE} ================================================${NC}"
echo ""

# ── Étape 1 : Vérifier / Installer Python 3.10+ ─────────────
echo -e "${YELLOW}[1/4] Vérification de Python...${NC}"

PYTHON_CMD=""
for cmd in python3.12 python3.11 python3.10 python3; do
    if command -v "$cmd" &>/dev/null; then
        VERSION=$("$cmd" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
        MAJOR=$(echo "$VERSION" | cut -d. -f1)
        MINOR=$(echo "$VERSION" | cut -d. -f2)
        if [ "$MAJOR" -ge 3 ] && [ "$MINOR" -ge 10 ]; then
            PYTHON_CMD="$cmd"
            break
        fi
    fi
done

if [ -z "$PYTHON_CMD" ]; then
    echo -e "${YELLOW} Python 3.10+ non trouvé. Tentative d'installation...${NC}"

    if command -v apt &>/dev/null; then
        echo " Distribution Debian/Ubuntu détectée."
        sudo apt update -qq
        sudo apt install -y python3 python3-pip python3-venv
    elif command -v dnf &>/dev/null; then
        echo " Distribution Fedora/RHEL détectée."
        sudo dnf install -y python3 python3-pip
    elif command -v pacman &>/dev/null; then
        echo " Distribution Arch Linux détectée."
        sudo pacman -Sy --noconfirm python python-pip
    elif command -v zypper &>/dev/null; then
        echo " Distribution openSUSE détectée."
        sudo zypper install -y python3 python3-pip
    else
        echo -e "${RED} ERREUR : Gestionnaire de paquets non reconnu.${NC}"
        echo " Installez manuellement Python 3.10+ puis relancez ce script."
        exit 1
    fi

    PYTHON_CMD=$(command -v python3)
    if [ -z "$PYTHON_CMD" ]; then
        echo -e "${RED} ERREUR : L'installation de Python a échoué.${NC}"
        exit 1
    fi
    VERSION=$("$PYTHON_CMD" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
fi

echo -e "${GREEN} Python $VERSION détecté ($PYTHON_CMD).${NC}"

# Vérifier que python3-venv est disponible
if ! "$PYTHON_CMD" -m venv --help &>/dev/null; then
    echo " Installation du module venv..."
    if command -v apt &>/dev/null; then
        sudo apt install -y python3-venv
    fi
fi

# ── Étape 2 : Créer l'environnement virtuel ─────────────────
echo ""
echo -e "${YELLOW}[2/4] Création de l'environnement virtuel...${NC}"

if [ -d "venv" ]; then
    echo " Environnement virtuel déjà présent, réutilisation."
else
    "$PYTHON_CMD" -m venv venv
    if [ $? -ne 0 ]; then
        echo -e "${RED} ERREUR : Impossible de créer l'environnement virtuel.${NC}"
        exit 1
    fi
    echo -e "${GREEN} Environnement virtuel créé dans : $SCRIPT_DIR/venv/${NC}"
fi

# ── Étape 3 : Installer les dépendances ─────────────────────
echo ""
echo -e "${YELLOW}[3/4] Installation des dépendances (PyQt6 + ReportLab)...${NC}"
echo " Cela peut prendre 2 à 5 minutes selon votre connexion..."
echo ""

"$SCRIPT_DIR/venv/bin/python" -m pip install --upgrade pip --quiet
"$SCRIPT_DIR/venv/bin/python" -m pip install PyQt6 reportlab --quiet

if [ $? -ne 0 ]; then
    echo -e "${RED} ERREUR : L'installation des dépendances a échoué.${NC}"
    echo " Vérifiez votre connexion internet et relancez ce script."
    exit 1
fi

echo -e "${GREEN} Dépendances installées avec succès.${NC}"

# ── Étape 4 : Créer le lanceur et l'entrée de menu ──────────
echo ""
echo -e "${YELLOW}[4/4] Création du lanceur et du menu d'application...${NC}"

# Créer lancer_chore.sh en utilisant directement l'exécutable venv
cat > "$SCRIPT_DIR/lancer_chore.sh" << LAUNCHER
#!/usr/bin/env bash
SCRIPT_DIR="\$(cd "\$(dirname "\$0")" && pwd)"
cd "\$SCRIPT_DIR/choregraphie_editor"
exec "\$SCRIPT_DIR/venv/bin/python" "\$SCRIPT_DIR/choregraphie_editor/main.py"
LAUNCHER

chmod +x "$SCRIPT_DIR/lancer_chore.sh"
echo -e "${GREEN} Script lancer_chore.sh créé.${NC}"

# Créer le fichier .desktop pour le menu d'application
DESKTOP_DIR="$HOME/.local/share/applications"
mkdir -p "$DESKTOP_DIR"

cat > "$DESKTOP_DIR/editeur-chore.desktop" << DESKTOP
[Desktop Entry]
Name=Éditeur Chorégraphique ASL-FFE
Name[fr]=Éditeur Chorégraphique ASL-FFE
Comment=Éditeur de chorégraphies d'escrime artistique
Comment[fr]=Éditeur de chorégraphies d'escrime artistique
Exec=$SCRIPT_DIR/lancer_chore.sh
Icon=applications-sports
Terminal=false
Type=Application
Categories=Education;Sports;
Path=$SCRIPT_DIR/choregraphie_editor
StartupNotify=true
DESKTOP

chmod +x "$DESKTOP_DIR/editeur-chore.desktop"

# Mettre à jour la base des applications
if command -v update-desktop-database &>/dev/null; then
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null
fi

echo -e "${GREEN} Entrée de menu créée.${NC}"

# Créer également un raccourci sur le Bureau si le dossier existe
BUREAU="$HOME/Bureau"
[ -d "$HOME/Desktop" ] && BUREAU="$HOME/Desktop"

if [ -d "$BUREAU" ]; then
    cp "$DESKTOP_DIR/editeur-chore.desktop" "$BUREAU/"
    chmod +x "$BUREAU/editeur-chore.desktop"
    command -v gio &>/dev/null && gio trust "$BUREAU/editeur-chore.desktop" 2>/dev/null
    echo -e "${GREEN} Raccourci créé sur le Bureau.${NC}"
fi

# ── Fin ─────────────────────────────────────────────────────
echo ""
echo -e "${GREEN} ================================================${NC}"
echo -e "${GREEN}  Installation terminée avec succès !${NC}"
echo ""
echo "  Pour lancer le logiciel :"
echo "  - Double-cliquez sur l'icône Bureau"
echo "  - OU depuis le menu d'application"
echo "  - OU tapez dans le Terminal :"
echo "    $SCRIPT_DIR/lancer_chore.sh"
echo -e "${GREEN} ================================================${NC}"
echo ""