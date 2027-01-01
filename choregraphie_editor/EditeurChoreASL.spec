# -*- mode: python ; coding: utf-8 -*-
#
# Compilation de l'exécutable WINDOWS de l'Éditeur Chorégraphique ASL-FFE (V3).
#
# Utilisation (depuis le dossier choregraphie_editor, sous Windows) :
#     pip install -r requirements-build-windows.txt
#     pyinstaller --noconfirm EditeurChoreASL.spec
#
# Résultat : dist\EditeurChore\EditeurChore.exe (mode « dossier », démarrage rapide).
# Les thèmes .qss et une copie de secours du CSV sont embarqués dans _internal\ ;
# le workflow GitHub copie en plus OptionsMouvements.csv À CÔTÉ de l'exe pour que
# l'utilisateur puisse le modifier puis le recharger à chaud (F5).
#
# macOS / Linux : pas de compilation, utiliser installer_macos.sh / installer_linux.sh.

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('OptionsMouvements.csv', '.'),
        ('dark.qss', '.'),
        ('light.qss', '.'),
        ('tokyo_night.qss', '.'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='EditeurChore',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='EditeurChore',
)
