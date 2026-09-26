#!/usr/bin/env bash
# ============================================================
# Éditeur Chorégraphique ASL-FFE
# Script d'installation automatique — macOS
#
# Ce script :
#   1. Vérifie que Python 3.10+ est installé
#   2. Crée l'environnement virtuel (venv)
#   3. Installe les dépendances PyQt6 et ReportLab
#   4. Crée un script de lancement double-cliquable (.command)
#
# Utilisation :
#   chmod +x installer_macos.sh
#   ./installer_macos.sh
# ============================================================

# Couleurs pour l'affichage terminal
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Se placer dans le dossier du script (racine du repo git)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo ""
echo -e "${BLUE} ================================================${NC}"
echo -e "${BLUE}  Éditeur Chorégraphique ASL-FFE${NC}"
echo -e "${BLUE}  Installation automatique — macOS${NC}"
echo -e "${BLUE} ================================================${NC}"
echo ""

# ── Étape 1 : Vérifier Python 3.10+ ─────────────────────────
echo -e "${YELLOW}[1/4] Vérification de Python...${NC}"

# Chercher python3 disponible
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
    echo -e "${RED} ERREUR : Python 3.10 ou supérieur est requis.${NC}"
    echo ""
    echo " Installez Python depuis :"
    echo " https://www.python.org/downloads/macos/"
    echo ""
    echo " Après l'installation, relancez ce script."
    exit 1
fi

echo -e "${GREEN} Python $VERSION détecté ($PYTHON_CMD).${NC}"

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
    echo " Si l'erreur est liée au réseau/SSL, exécutez 'Install Certificates.command'"
    echo " présent dans /Applications/Python 3.x/"
    exit 1
fi

echo -e "${GREEN} Dépendances installées avec succès.${NC}"

# ── Étape 4 : Créer le lanceur .command ─────────────────────
echo ""
echo -e "${YELLOW}[4/4] Création du lanceur...${NC}"

# Script Shell d'exécution
cat > "$SCRIPT_DIR/lancer_chore.sh" << LAUNCHER
#!/usr/bin/env bash
SCRIPT_DIR="\$(cd "\$(dirname "\$0")" && pwd)"
cd "\$SCRIPT_DIR/choregraphie_editor"
exec "\$SCRIPT_DIR/venv/bin/python" "\$SCRIPT_DIR/choregraphie_editor/main.py"
LAUNCHER

chmod +x "$SCRIPT_DIR/lancer_chore.sh"

# Fichier .command double-cliquable sous macOS
LANCEUR="$SCRIPT_DIR/Lancer_Editeur.command"

cat > "$LANCEUR" << LAUNCHER
#!/usr/bin/env bash
SCRIPT_DIR="\$(cd "\$(dirname "\$0")" && pwd)"
"\$SCRIPT_DIR/lancer_chore.sh"
LAUNCHER

chmod +x "$LANCEUR"

# Créer un raccourci sur le Bureau si accessible
if [ -d "$HOME/Desktop" ]; then
    ln -sf "$LANCEUR" "$HOME/Desktop/Lancer_Editeur.command" 2>/dev/null
    echo -e "${GREEN} Raccourci créé sur le Bureau.${NC}"
fi

# ── Fin ─────────────────────────────────────────────────────
echo ""
echo -e "${GREEN} ================================================${NC}"
echo -e "${GREEN}  Installation terminée avec succès !${NC}"
echo ""
echo "  Pour lancer le logiciel :"
echo "  - Double-cliquez sur 'Lancer_Editeur.command' (dans le dossier ou sur le Bureau)"
echo "  - OU tapez dans le Terminal :"
echo "    $SCRIPT_DIR/lancer_chore.sh"
echo -e "${GREEN} ================================================${NC}"
echo ""