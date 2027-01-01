# -*- coding: utf-8 -*-
"""
Lexiques (listes de mouvements) : plusieurs fichiers CSV au choix.

Le lexique par défaut reste OptionsMouvements.csv (à côté du logiciel). Les autres
lexiques sont des CSV de même format (Main;Deplacement;Zone) déposés dans le
dossier « Lexiques » à côté du logiciel.

Le fichier .chore N'ENREGISTRE PAS le lexique utilisé (format inchangé) : c'est
l'archive zip (projet + lexique) qui permet de transmettre les deux ensemble.

Ce module ne dépend pas de Qt : il est testable seul.
"""

import csv
import io
import os
import shutil
import zipfile
from collections import Counter
from typing import Dict, List, Optional, Tuple

from models.mouvement_options_loader import OPTIONS_FILE_NAME, CSV_SEPARATOR

LEXIQUES_DIR = "Lexiques"

# Colonne du CSV → champs des mouvements qui l'utilisent
KIND_FIELDS: Dict[str, Tuple[str, ...]] = {
    "Main":        ("main_droite", "main_gauche"),
    "Zone":        ("zone_main_droite", "zone_main_gauche"),
    "Deplacement": ("deplacement",),
}
KIND_LABELS = {"Main": "Main", "Zone": "Zone", "Deplacement": "Déplacement"}


# =============================================================================
# Liste des lexiques disponibles
# =============================================================================
def lexiques_dir(base_dir: str) -> str:
    return os.path.join(base_dir, LEXIQUES_DIR)


def list_lexiques(base_dir: str) -> List[Tuple[str, str]]:
    """
    [(nom affiché, chemin)] : le lexique par défaut d'abord, puis ceux du dossier
    « Lexiques » par ordre alphabétique.
    """
    result = [(f"{os.path.splitext(OPTIONS_FILE_NAME)[0]} (par défaut)",
               os.path.join(base_dir, OPTIONS_FILE_NAME))]
    folder = lexiques_dir(base_dir)
    if os.path.isdir(folder):
        noms = sorted((f for f in os.listdir(folder) if f.lower().endswith(".csv")),
                      key=str.lower)
        result += [(os.path.splitext(f)[0], os.path.join(folder, f)) for f in noms]
    return result


def lexique_name(path: str, base_dir: str) -> str:
    for nom, p in list_lexiques(base_dir):
        if os.path.normcase(os.path.abspath(p)) == os.path.normcase(os.path.abspath(path)):
            return nom
    return os.path.splitext(os.path.basename(path))[0]


# =============================================================================
# Termes du projet absents du lexique
# =============================================================================
def options_by_kind(options) -> Dict[str, set]:
    return {"Main": set(options.mains), "Zone": set(options.zones),
            "Deplacement": set(options.deplacements)}


def _iter_mouvements(projet):
    for phrase in projet.choregraphie_sections:
        for action in phrase.liste_actions:
            for m in action.mouvements:
                yield m


def find_unknown_terms(projet, options) -> List[Tuple[str, str, int]]:
    """[(colonne, terme, nombre d'utilisations)] des termes absents du lexique."""
    known = options_by_kind(options)
    counts: Counter = Counter()
    for m in _iter_mouvements(projet):
        for kind, fields in KIND_FIELDS.items():
            for f in fields:
                val = (getattr(m, f, "") or "").strip()
                if val and val not in known[kind]:
                    counts[(kind, val)] += 1
    order = list(KIND_FIELDS)
    return [(k, t, n) for (k, t), n in sorted(counts.items(),
                                              key=lambda kv: (order.index(kv[0][0]), kv[0][1].lower()))]


def replace_term(projet, kind: str, old: str, new: str) -> int:
    """Remplace un terme dans tout le projet (colonnes de ce type). Retourne le nombre de cases."""
    n = 0
    for m in _iter_mouvements(projet):
        for f in KIND_FIELDS[kind]:
            if (getattr(m, f, "") or "").strip() == old:
                setattr(m, f, new)
                n += 1
    return n


# =============================================================================
# Ajout de termes dans un CSV (encodage et fins de ligne conservés)
# =============================================================================
def _detect_format(path: str) -> Tuple[str, str, List[List[str]]]:
    raw = open(path, "rb").read()
    newline = "\r\n" if b"\r\n" in raw else "\n"
    for enc in ("utf-8-sig", "cp1252"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("Encodage du fichier non reconnu.")
    # Un fichier UTF-8 sans BOM reste sans BOM
    if enc == "utf-8-sig" and not raw.startswith(b"\xef\xbb\xbf"):
        enc = "utf-8"
    rows = list(csv.reader(io.StringIO(text), delimiter=CSV_SEPARATOR))
    return enc, newline, rows


def append_terms_to_csv(path: str, terms: Dict[str, List[str]], backup: bool = True) -> int:
    """
    Ajoute des termes à la fin du CSV, chacun dans sa colonne (Main / Deplacement / Zone).
    Une copie « .bak » du fichier est faite avant modification.
    Retourne le nombre de termes ajoutés. Lève PermissionError si le fichier est protégé.
    """
    enc, newline, rows = _detect_format(path)
    headers = [h.strip() for h in rows[0]] if rows else []
    try:
        idx = {k: headers.index(k) for k in KIND_FIELDS}
    except ValueError:
        raise ValueError("En-tête attendu : Main;Deplacement;Zone")
    width = max(len(headers), max(idx.values()) + 1)

    existing = {k: {(r[i].strip() if i < len(r) else "") for r in rows[1:]} for k, i in idx.items()}
    new_rows = []
    for kind, values in terms.items():
        for v in values:
            v = v.strip()
            if not v or v in existing[kind]:
                continue
            row = [""] * width
            row[idx[kind]] = v
            new_rows.append(row)
            existing[kind].add(v)
    if not new_rows:
        return 0

    raw = open(path, "rb").read()
    out = io.StringIO()
    writer = csv.writer(out, delimiter=CSV_SEPARATOR, lineterminator=newline)
    for r in new_rows:
        writer.writerow(r)
    addition = out.getvalue()
    prefix = "" if raw.endswith(b"\n") or not raw else newline
    data = (prefix + addition).encode("utf-8" if enc.startswith("utf-8") else enc)

    if backup:
        shutil.copyfile(path, path + ".bak")
    with open(path, "ab") as f:
        f.write(data)
    return len(new_rows)


# =============================================================================
# Archive zip : projet (.chore) + lexique (.csv)
# =============================================================================
AUDIO_EXTENSIONS = (".mp3", ".wav")


def write_archive(zip_path: str, chore_name: str, chore_bytes: bytes, lexique_path: str,
                  pdf_path: Optional[str] = None, audio_path: Optional[str] = None) -> None:
    """
    Crée l'archive : <projet>.chore + le CSV du lexique (nom de fichier d'origine)
    + éventuellement le PDF (<projet>.pdf), preuve de ce qui a été envoyé,
    + éventuellement la bande son (fichier fourni par les combattants, nom d'origine).
    """
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(chore_name, chore_bytes)
        z.write(lexique_path, os.path.basename(lexique_path))
        if pdf_path:
            z.write(pdf_path, os.path.splitext(chore_name)[0] + ".pdf")
        if audio_path:
            # Déjà compressé (MP3) ou peu compressible (WAV) : stocké tel quel, plus rapide
            z.write(audio_path, os.path.basename(audio_path), compress_type=zipfile.ZIP_STORED)


def archive_audio(zip_path: str) -> List[str]:
    """Noms (dans l'archive) des fichiers de bande son (.mp3, .wav)."""
    with zipfile.ZipFile(zip_path) as z:
        return [i.filename for i in z.infolist() if not i.is_dir()
                and i.filename.lower().endswith(AUDIO_EXTENSIONS)
                and "__MACOSX" not in i.filename and not os.path.basename(i.filename).startswith(".")]


def extract_from_archive(zip_path: str, member: str, dest_path: str) -> None:
    """Copie un fichier de l'archive vers dest_path (sans suivre les chemins internes)."""
    with zipfile.ZipFile(zip_path) as z, z.open(member) as src, open(dest_path, "wb") as out:
        shutil.copyfileobj(src, out)


def read_archive(zip_path: str) -> Tuple[str, bytes, Optional[str], Optional[bytes], List[str]]:
    """
    Lit une archive. Retourne (nom .chore, contenu, nom .csv | None, contenu | None, avertissements).
    Les dossiers internes sont ignorés (on cherche les fichiers partout dans l'archive).
    """
    warnings = []
    with zipfile.ZipFile(zip_path) as z:
        files = [i for i in z.infolist() if not i.is_dir()
                 and not os.path.basename(i.filename).startswith(("._", "."))
                 and "__MACOSX" not in i.filename]
        chores = [i for i in files if i.filename.lower().endswith(".chore")]
        csvs = [i for i in files if i.filename.lower().endswith(".csv")]
        if not chores:
            raise ValueError("L'archive ne contient aucun fichier .chore.")
        if len(chores) > 1:
            warnings.append(f"{len(chores)} fichiers .chore trouvés : "
                            f"« {os.path.basename(chores[0].filename)} » est ouvert.")
        if len(csvs) > 1:
            warnings.append(f"{len(csvs)} lexiques trouvés : "
                            f"« {os.path.basename(csvs[0].filename)} » est utilisé.")
        chore = chores[0]
        csv_info = csvs[0] if csvs else None
        return (os.path.basename(chore.filename), z.read(chore),
                os.path.basename(csv_info.filename) if csv_info else None,
                z.read(csv_info) if csv_info else None, warnings)


def unique_path(path: str) -> str:
    """« nom.csv » existe déjà → « nom (2).csv », « nom (3).csv »…"""
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    i = 2
    while os.path.exists(f"{base} ({i}){ext}"):
        i += 1
    return f"{base} ({i}){ext}"
