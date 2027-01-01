# -*- coding: utf-8 -*-
"""
Test de fumée de l'éditeur, lancé par la compilation GitHub (macOS, Linux).

À lancer depuis le dossier choregraphie_editor, avec QT_QPA_PLATFORM=offscreen :
    python smoke_test.py <dossier_de_sortie>

Crée un projet fictif (aucun vrai nom), passe par les onglets, édite le tableau,
applique un filtre, enregistre / relit le fichier .chore, génère un PDF et
enregistre des captures d'écran dans <dossier_de_sortie>.
Code de sortie 0 = tout va bien.
"""
import os
import platform
import sys

sys.path.insert(0, os.getcwd())
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "smoke-output")
os.makedirs(OUT, exist_ok=True)

from PyQt6.QtWidgets import QApplication, QMessageBox  # noqa: E402
from PyQt6.QtCore import QT_VERSION_STR, PYQT_VERSION_STR  # noqa: E402

app = QApplication(sys.argv)
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)

from ui.main_window import MainWindow  # noqa: E402
from models import Combattant, PhraseDArmes, Action, Mouvement  # noqa: E402
from serialization.xml_serializer import XmlSerializer  # noqa: E402
from export.pdf_exporter import PdfExporter  # noqa: E402

errors = []


def check(label, cond):
    print(("OK    " if cond else "ECHEC ") + label, flush=True)
    if not cond:
        errors.append(label)


print(f"Système : {platform.system()} {platform.release()} — processeur {platform.machine()}")
print(f"Python {platform.python_version()} — Qt {QT_VERSION_STR} — PyQt {PYQT_VERSION_STR}")

w = MainWindow()
w.resize(1280, 720)
w.show()
app.processEvents()

p = w._current_projet
p.titre = "Test automatique"
p.nom_du_club = "Club Exemple"
p.liste_combattants = [Combattant(i + 1, "Exemple", n) for i, n in enumerate(["Alpha", "Bravo", "Charlie"])]
p.liste_combattants[1].couleur = "#FF69B4"
for k in range(2):
    ph = PhraseDArmes(k + 1, f"Phrase de test {k + 1}")
    for j in range(3):
        a = Action(j + 1)
        a.mouvements = [Mouvement(c.id, main_droite="Attaque", zone_main_droite="Tierce",
                                  deplacement="Marche", cible_main_droite_id=(c.id % 3) + 1)
                        for c in p.liste_combattants]
        ph.liste_actions.append(a)
    p.choregraphie_sections.append(ph)
w._refresh_ui()

check(f"CSV chargé ({w._options.file_path})", len(w._options.get_mains_avec_vide()) > 10)
for i in range(w.tabs.count()):
    w.tabs.setCurrentIndex(i)
    app.processEvents()
    w.grab().save(os.path.join(OUT, f"onglet_{i + 1}.png"))
check("4 onglets affichés", w.tabs.count() == 4)

ch = w.tab_chore
ch.list_phrases.selectAll()
app.processEvents()
at = ch.actions
check("tableau : 2 phrases, 8 lignes", at.table.rowCount() == 8)
at.commit_values([(1, 0, "Parade")])
check("modification d'une case", p.choregraphie_sections[0].liste_actions[0].mouvements[0].main_droite == "Parade")
at.table.setCurrentCell(1, 0)          # une action de la phrase 1
at.add_action()
check("ajout d'une action (Inser)", len(p.choregraphie_sections[0].liste_actions) == 4)
at.toggle_fighter(2)
app.processEvents()
visibles = [c for c in range(at.table.columnCount()) if not at.table.isColumnHidden(c)]
check("filtre combattant", len(visibles) == 8)
w.grab().save(os.path.join(OUT, "filtre_combattant.png"))
at.reset_filters()

chore = os.path.join(OUT, "test.chore")
XmlSerializer.save(p, chore)
q = XmlSerializer.load(chore)
check("enregistrer / relire le .chore", len(q.choregraphie_sections) == 2 and q.liste_combattants[1].couleur == "#FF69B4")

ok, msg = w._options.reload()
check(f"rechargement du CSV : {msg}", ok)

pdf = os.path.join(OUT, "test.pdf")
PdfExporter.generate(p, pdf, "A4 Paysage")
check("génération du PDF", os.path.getsize(pdf) > 5000)

w._is_dirty = False
w.close()
print("RÉSULTAT :", "tout est OK" if not errors else f"{len(errors)} échec(s) : {errors}")
sys.exit(1 if errors else 0)
