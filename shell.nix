{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  name = "editeur-choregraphique-env";

  # Bibliothèques nécessaires à l'exécution et au rendu graphique
  buildInputs = [
    # Interpréteur et bibliothèques Python gérées par Nix
    pkgs.python3
    pkgs.python3Packages.pyqt6
    pkgs.python3Packages.reportlab

    # Dépendances système pour Qt6 et OpenGL
    pkgs.qt6.qtbase
    pkgs.qt6.qtsvg
    pkgs.qt6.qtwayland
    pkgs.mesa
    pkgs.libGL
    pkgs.xorg.libX11
    # Requis par le plugin Qt « xcb » (sessions X11) depuis Qt 6.5
    pkgs.xcb-util-cursor

    # Boîtes de dialogue GTK (Ouvrir / Enregistrer sous) :
    # sans leurs schémas GSettings, l'application s'arrête avec
    # « Settings schema 'org.gtk.Settings.FileChooser' is not installed ».
    pkgs.gtk3
    pkgs.gsettings-desktop-schemas
    # Icônes affichées dans ces boîtes de dialogue
    pkgs.adwaita-icon-theme
    pkgs.hicolor-icon-theme
  ];

  # Outils de compilation/packaging
  nativeBuildInputs = [
    pkgs.qt6.wrapQtAppsHook
  ];

  # Configuration de l'environnement au lancement
  shellHook = ''
    echo "--- Environnement Nix (PyQt6 + OpenGL) activé ---"

    # 1. Chemin vers les bibliothèques OpenGL/Mesa (erreur libGL.so.1)
    #    et xcb-cursor (plugin « xcb » sous X11)
    export LD_LIBRARY_PATH=${pkgs.lib.makeLibraryPath [ pkgs.mesa pkgs.libGL pkgs.xorg.libX11 pkgs.xcb-util-cursor ]}:$LD_LIBRARY_PATH

    # 2. Chemin vers les plugins Qt pour éviter l'erreur de rendu des fenêtres
    export QT_QPA_PLATFORM_PLUGIN_PATH="${pkgs.qt6.qtbase}/lib/qt-6/plugins/platforms"

    # 3. Schémas GSettings de GTK : indispensables aux boîtes de dialogue
    #    « Ouvrir » / « Enregistrer sous » (sinon plantage GLib-GIO-ERROR)
    export XDG_DATA_DIRS="${pkgs.gtk3}/share/gsettings-schemas/${pkgs.gtk3.name}:${pkgs.gsettings-desktop-schemas}/share/gsettings-schemas/${pkgs.gsettings-desktop-schemas.name}:${pkgs.adwaita-icon-theme}/share:${pkgs.hicolor-icon-theme}/share:''${XDG_DATA_DIRS:-/usr/local/share:/usr/share}"

    # 4. Création automatique de l'environnement virtuel pour les autres dépendances pip
    if [ ! -d ".venv" ]; then
      python3 -m venv .venv
    fi
    source .venv/bin/activate

    # Installation/Mise à jour des outils via pip
    pip install --upgrade pip
    if [ -f "choregraphie_editor/requirements.txt" ]; then
        pip install -r choregraphie_editor/requirements.txt
    fi

    echo "Python $(python --version) est prêt."
  '';
}
