# -*- coding: utf-8 -*-
"""
Éditeur Markdown pour le champ « Information » (intrigue, musiques...).

- Zone d'écriture avec coloration en direct : titres plus grands, gras en gras,
  italique en italique, listes, liens, citations... (les symboles restent visibles
  mais discrets, comme dans Obsidian en mode édition).
- Une seule zone, comme Obsidian : en mode « Direct », le texte est mis en forme et les
  symboles Markdown (**, ##, [](...)) ne s'affichent que sur la ligne du curseur.
- Affichage : Direct / Markdown (tous les symboles) / Aperçu (rendu complet, tableaux...),
  mémorisé par le logiciel. Rendu Markdown intégré à Qt, aucune bibliothèque en plus.
- Barre de boutons, clic droit « Mise en forme » et raccourcis (Ctrl+B, Ctrl+I, Ctrl+K).
- Entrée dans une liste : la puce suivante est ajoutée automatiquement.

Le texte reste enregistré tel quel (texte brut) dans le fichier .chore :
compatible V2, et lisible même sans mise en forme.
"""
import re

from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QSettings, QRegularExpression
from PyQt6.QtGui import (
    QSyntaxHighlighter, QTextCharFormat, QFont, QColor, QTextCursor, QKeySequence, QShortcut, QAction,
)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QTextBrowser, QToolButton, QMenu,
    QSplitter, QButtonGroup, QFrame, QSizePolicy,
)


def markdown_with_line_breaks(text: str) -> str:
    """
    Un retour à la ligne simple reste un retour à la ligne (comme dans Obsidian),
    pour que les textes déjà écrits sans Markdown gardent leur mise en page.
    """
    out, in_code = [], False
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if (not in_code and line.strip() and nxt.strip() and not line.lstrip().startswith("|")
                and not line.endswith("  ")):
            line += "  "
        out.append(line)
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Coloration en direct
# ---------------------------------------------------------------------------
class MarkdownHighlighter(QSyntaxHighlighter):
    HEADING = QRegularExpression(r"^(#{1,6})\s+(.*)$")
    LIST = QRegularExpression(r"^(\s*)([-*+]|\d+[.)])\s+(\[[ xX]\]\s+)?")
    QUOTE = QRegularExpression(r"^\s*>.*$")
    HR = QRegularExpression(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$")
    TABLE = QRegularExpression(r"^\s*\|.*$")
    INLINE = [
        ("code", QRegularExpression(r"`[^`]+`")),
        ("bold", QRegularExpression(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1")),
        ("italic", QRegularExpression(r"(?<![*_\w])([*_])(?![*_\s])(.+?)(?<![*_\s])\1(?![*_\w])")),
        ("strike", QRegularExpression(r"~~(?=\S)(.+?)(?<=\S)~~")),
        ("link", QRegularExpression(r"\[([^\]]+)\]\(([^)\s]+)\)")),
    ]

    def __init__(self, document, colors):
        super().__init__(document)
        self.colors = colors

    def set_colors(self, colors):
        self.colors = colors
        self.rehighlight()

    def _fmt(self, color=None, bold=False, italic=False, size=None, strike=False, underline=False, mono=False):
        f = QTextCharFormat()
        if color:
            f.setForeground(QColor(color))
        if bold:
            f.setFontWeight(QFont.Weight.Bold)
        if italic:
            f.setFontItalic(True)
        if size:
            f.setFontPointSize(size)
        if strike:
            f.setFontStrikeOut(True)
        if underline:
            f.setFontUnderline(True)
        if mono:
            f.setFontFamilies(["Consolas", "Menlo", "DejaVu Sans Mono", "monospace"])
        return f

    # Mode « direct » (comme Obsidian) : les symboles Markdown sont masqués, sauf sur la ligne
    # du curseur. Masqué = police minuscule et transparente : le caractère ne prend plus de place.
    live = False
    active_block = -1

    def _hidden(self):
        f = QTextCharFormat()
        f.setFontPointSize(0.1)
        f.setForeground(QColor(0, 0, 0, 0))
        return f

    def _marker(self, start, length, fmt=None):
        """Symbole Markdown : masqué en mode direct (hors ligne du curseur), sinon discret."""
        if length <= 0:
            return
        if self.live and self.currentBlock().blockNumber() != self.active_block:
            self.setFormat(start, length, self._hidden())
        else:
            self.setFormat(start, length, fmt or self._fmt(self.colors["muted"]))

    def _merge(self, start, length, fmt):
        """Ajoute une mise en forme sans effacer la précédente (ex. gras dans un titre)."""
        for i in range(start, start + length):
            f = self.format(i)
            f.merge(fmt)
            self.setFormat(i, 1, f)

    def highlightBlock(self, text):
        c = self.colors
        base = self.document().defaultFont().pointSizeF() or 10
        muted = self._fmt(c["muted"])
        # Bloc de code ``` ... ```
        prev = self.previousBlockState()
        in_code = prev == 1
        if text.lstrip().startswith("```"):
            self.setFormat(0, len(text), self._fmt(c["muted"], mono=True))
            self.setCurrentBlockState(0 if in_code else 1)
            return
        if in_code:
            self.setFormat(0, len(text), self._fmt(c["code"], mono=True))
            self.setCurrentBlockState(1)
            return
        self.setCurrentBlockState(0)

        markers = []          # symboles à masquer / griser, appliqués en dernier
        m = self.HEADING.match(text)
        if m.hasMatch():
            level = len(m.captured(1))
            size = base + {1: 7, 2: 4, 3: 2}.get(level, 1)
            self.setFormat(0, len(text), self._fmt(c["heading"], bold=True, size=size))
            markers.append((0, m.capturedStart(2), self._fmt(c["muted"], bold=True, size=size)))
        elif self.HR.match(text).hasMatch():
            self.setFormat(0, len(text), muted)
            return
        else:
            if self.QUOTE.match(text).hasMatch():
                self.setFormat(0, len(text), self._fmt(c["muted"], italic=True))
                q = re.match(r"^\s*>\s?", text)
                markers.append((0, q.end(), None))
            if self.TABLE.match(text).hasMatch():
                for i, ch in enumerate(text):
                    if ch in "|-:" and (ch == "|" or set(text.strip()) <= set("|-: ")):
                        self.setFormat(i, 1, muted)
            m = self.LIST.match(text)
            if m.hasMatch():
                self.setFormat(m.capturedStart(2), m.capturedLength(2), self._fmt(c["accent"], bold=True))
                if m.capturedLength(3):
                    self.setFormat(m.capturedStart(3), m.capturedLength(3), self._fmt(c["accent"], bold=True))

        for kind, rx in self.INLINE:
            it = rx.globalMatch(text)
            while it.hasNext():
                mm = it.next()
                s, n = mm.capturedStart(), mm.capturedLength()
                if kind == "code":
                    self._merge(s, n, self._fmt(c["code"], mono=True))
                    markers += [(s, 1, None), (s + n - 1, 1, None)]
                elif kind == "bold":
                    self._merge(s, n, self._fmt(bold=True))
                    markers += [(s, 2, None), (s + n - 2, 2, None)]
                elif kind == "italic":
                    self._merge(s, n, self._fmt(italic=True))
                    markers += [(s, 1, None), (s + n - 1, 1, None)]
                elif kind == "strike":
                    self._merge(s, n, self._fmt(strike=True))
                    markers += [(s, 2, None), (s + n - 2, 2, None)]
                elif kind == "link":
                    self._merge(mm.capturedStart(1), mm.capturedLength(1), self._fmt(c["accent"], underline=True))
                    markers += [(s, 1, None), (mm.capturedEnd(1), s + n - mm.capturedEnd(1), None)]
        for start, length, fmt in markers:
            self._marker(start, length, fmt)


# ---------------------------------------------------------------------------
# Zone d'écriture
# ---------------------------------------------------------------------------
class _MarkdownTextEdit(QPlainTextEdit):
    LIST_RX = re.compile(r"^(\s*)([-*+]|\d+[.)])(\s+)(\[[ xX]\]\s+)?(.*)$")

    def __init__(self, owner):
        super().__init__()
        self._owner = owner

    def keyPressEvent(self, event):
        # Entrée dans une liste : continuer la liste (ou la terminer si l'élément est vide)
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            cur = self.textCursor()
            line = cur.block().text()
            m = self.LIST_RX.match(line)
            if m and cur.positionInBlock() == len(line):
                indent, marker, space, box, content = m.groups()
                if not content.strip():
                    cur.movePosition(QTextCursor.MoveOperation.StartOfBlock, QTextCursor.MoveMode.KeepAnchor)
                    cur.removeSelectedText()
                    return
                if marker[:-1].isdigit():
                    marker = f"{int(marker[:-1]) + 1}{marker[-1]}"
                cur.insertText("\n" + indent + marker + space + ("[ ] " if box else ""))
                self.setTextCursor(cur)
                return
        # Tab / Maj+Tab dans une liste : décaler l'élément
        if event.key() in (Qt.Key.Key_Tab, Qt.Key.Key_Backtab) and self.LIST_RX.match(self.textCursor().block().text()):
            self._owner.indent_lines(event.key() == Qt.Key.Key_Tab and not event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
            return
        super().keyPressEvent(event)

    def contextMenuEvent(self, event):
        menu = self.createStandardContextMenu()
        menu.insertMenu(menu.actions()[0], self._owner.format_menu(menu))
        menu.insertSeparator(menu.actions()[1])
        menu.exec(event.globalPos())


# ---------------------------------------------------------------------------
# Composant complet
# ---------------------------------------------------------------------------
class MarkdownEditor(QWidget):
    textChanged = pyqtSignal()
    MODES = (("live", "Direct"), ("source", "Markdown"), ("preview", "Aperçu"))
    _OLD_MODES = {"both": "live", "write": "source"}

    def __init__(self, parent=None, colors=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)

        # --- barre de boutons
        bar = QHBoxLayout()
        bar.setSpacing(3)
        self._buttons = []

        def btn(text, tip, slot, bold=False, italic=False, strike=False):
            b = QToolButton()
            b.setText(text)
            b.setToolTip(tip)
            b.setAutoRaise(False)
            f = b.font()
            f.setBold(bold); f.setItalic(italic); f.setStrikeOut(strike)
            b.setFont(f)
            b.clicked.connect(slot)
            bar.addWidget(b)
            self._buttons.append(b)
            return b

        self.btn_heading = QToolButton()
        self.btn_heading.setText("Titre")
        self.btn_heading.setToolTip("Titre de niveau 1, 2 ou 3")
        self.btn_heading.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        hm = QMenu(self.btn_heading)
        for lvl, label in ((1, "Titre 1  (#)"), (2, "Titre 2  (##)"), (3, "Titre 3  (###)"), (0, "Texte normal")):
            hm.addAction(label, lambda l=lvl: self.set_heading(l))
        self.btn_heading.setMenu(hm)
        bar.addWidget(self.btn_heading)
        self._buttons.append(self.btn_heading)
        btn("G", "Gras (Ctrl+B)", lambda: self.wrap("**"), bold=True)
        btn("I", "Italique (Ctrl+I)", lambda: self.wrap("*"), italic=True)
        btn("S", "Barré", lambda: self.wrap("~~"), strike=True)
        bar.addWidget(self._sep())
        btn("Liste", "Liste à puces", lambda: self.toggle_prefix("- "))
        btn("1. Liste", "Liste numérotée", lambda: self.toggle_prefix("1. ", numbered=True))
        btn("Case", "Case à cocher (liste de tâches)", lambda: self.toggle_prefix("- [ ] "))
        btn("Citation", "Citation", lambda: self.toggle_prefix("> "))
        bar.addWidget(self._sep())
        btn("Lien", "Lien (Ctrl+K)", self.insert_link)
        btn("Tableau", "Insérer un tableau", self.insert_table)
        btn("Séparateur", "Ligne de séparation", self.insert_rule)
        bar.addStretch()

        # --- choix de l'affichage
        self._mode_group = QButtonGroup(self)
        self._mode_group.setExclusive(True)
        self._mode_buttons = {}
        for key, label in self.MODES:
            b = QToolButton()
            b.setText(label)
            b.setCheckable(True)
            b.setToolTip({"live": "Mise en forme en direct : les symboles Markdown n'apparaissent\n"
                                  "que sur la ligne où se trouve le curseur (comme Obsidian)",
                          "source": "Texte Markdown avec tous les symboles visibles",
                          "preview": "Lecture : rendu complet (tableaux, cases à cocher...)"}[key])
            b.clicked.connect(lambda _=False, k=key: self.set_mode(k, save=True))
            self._mode_group.addButton(b)
            bar.addWidget(b)
            self._mode_buttons[key] = b
        lay.addLayout(bar)

        # --- texte + aperçu
        self.edit = _MarkdownTextEdit(self)
        self.edit.setTabChangesFocus(False)
        self.preview = QTextBrowser()
        self.preview.setOpenExternalLinks(True)
        self.preview.setPlaceholderText("Aperçu de la mise en forme")
        self.split = QSplitter(Qt.Orientation.Horizontal)
        self.split.addWidget(self.edit)
        self.split.addWidget(self.preview)
        self.split.setChildrenCollapsible(False)
        self.split.setSizes([1, 1])
        lay.addWidget(self.split, stretch=1)

        self.highlighter = MarkdownHighlighter(self.edit.document(), colors or default_colors(False))
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(150)
        self._timer.timeout.connect(self._update_preview)
        self.edit.textChanged.connect(self._timer.start)
        self.edit.cursorPositionChanged.connect(self._on_cursor_moved)
        self.edit.textChanged.connect(self.textChanged.emit)

        for seq, slot in (("Ctrl+B", lambda: self.wrap("**")), ("Ctrl+I", lambda: self.wrap("*")),
                          ("Ctrl+K", self.insert_link)):
            sc = QShortcut(QKeySequence(seq), self.edit)
            sc.setContext(Qt.ShortcutContext.WidgetShortcut)
            sc.activated.connect(slot)

        self.set_mode(QSettings("ASL-FFE", "EditeurChore").value("markdown_mode", "live", type=str))

    @staticmethod
    def _sep():
        f = QFrame()
        f.setFrameShape(QFrame.Shape.VLine)
        f.setFrameShadow(QFrame.Shadow.Sunken)
        return f

    # ---------------------------------------------------------------- API (comme QTextEdit)
    def setPlainText(self, text: str) -> None:
        self.edit.setPlainText(text)
        self._update_preview()

    def toPlainText(self) -> str:
        return self.edit.toPlainText()

    def setPlaceholderText(self, text: str) -> None:
        self.edit.setPlaceholderText(text)

    def set_colors(self, colors) -> None:
        self.highlighter.set_colors(colors)

    # ---------------------------------------------------------------- affichage
    def mode(self) -> str:
        return next(k for k, b in self._mode_buttons.items() if b.isChecked())

    def set_mode(self, mode: str, save: bool = False) -> None:
        mode = self._OLD_MODES.get(mode, mode)
        if mode not in self._mode_buttons:
            mode = "live"
        self._mode_buttons[mode].setChecked(True)
        self.edit.setVisible(mode != "preview")
        self.preview.setVisible(mode == "preview")
        for b in self._buttons:
            b.setEnabled(mode != "preview")
        self.highlighter.live = mode == "live"
        self.highlighter.active_block = self.edit.textCursor().blockNumber()
        self.highlighter.rehighlight()
        if mode == "preview":
            self._update_preview()
        if save:
            QSettings("ASL-FFE", "EditeurChore").setValue("markdown_mode", mode)

    def _on_cursor_moved(self) -> None:
        """Mode direct : réafficher les symboles de la nouvelle ligne, masquer ceux de l'ancienne."""
        h = self.highlighter
        new = self.edit.textCursor().blockNumber()
        if not h.live or new == h.active_block:
            return
        doc = self.edit.document()
        old = h.active_block
        h.active_block = new
        for n in (old, new):
            b = doc.findBlockByNumber(n)
            if b.isValid():
                h.rehighlightBlock(b)

    def _update_preview(self) -> None:
        if self.mode() != "preview":
            return
        bar = self.preview.verticalScrollBar()
        pos = bar.value()
        self.preview.setMarkdown(markdown_with_line_breaks(self.edit.toPlainText()))
        bar.setValue(pos)

    # ---------------------------------------------------------------- mise en forme
    def format_menu(self, parent=None) -> QMenu:
        m = QMenu("Mise en forme", parent)
        for label, slot in (("Gras\tCtrl+B", lambda: self.wrap("**")), ("Italique\tCtrl+I", lambda: self.wrap("*")),
                            ("Barré", lambda: self.wrap("~~")), ("Code", lambda: self.wrap("`"))):
            m.addAction(label, slot)
        m.addSeparator()
        for lvl in (1, 2, 3):
            m.addAction(f"Titre {lvl}", lambda l=lvl: self.set_heading(l))
        m.addAction("Texte normal", lambda: self.set_heading(0))
        m.addSeparator()
        m.addAction("Liste à puces", lambda: self.toggle_prefix("- "))
        m.addAction("Liste numérotée", lambda: self.toggle_prefix("1. ", numbered=True))
        m.addAction("Case à cocher", lambda: self.toggle_prefix("- [ ] "))
        m.addAction("Citation", lambda: self.toggle_prefix("> "))
        m.addSeparator()
        m.addAction("Lien\tCtrl+K", self.insert_link)
        m.addAction("Tableau", self.insert_table)
        m.addAction("Ligne de séparation", self.insert_rule)
        return m

    def wrap(self, marker: str) -> None:
        """Entoure la sélection (ou le mot) avec un marqueur ; le retire s'il est déjà là."""
        cur = self.edit.textCursor()
        if not cur.hasSelection():
            cur.select(QTextCursor.SelectionType.WordUnderCursor)
        text = cur.selectedText()
        n = len(marker)
        if not text:
            cur.insertText(marker + "texte" + marker)
            cur.movePosition(QTextCursor.MoveOperation.Left, n=n)
            cur.movePosition(QTextCursor.MoveOperation.Left, QTextCursor.MoveMode.KeepAnchor, 5)
            self.edit.setTextCursor(cur)
            return
        start, end = cur.selectionStart(), cur.selectionEnd()
        doc_text = self.edit.toPlainText()
        if len(text) > 2 * n and text.startswith(marker) and text.endswith(marker):
            cur.insertText(text[n:-n])                                           # **texte** sélectionné
            end = start + len(text) - 2 * n
        elif doc_text[max(0, start - n):start] == marker and doc_text[end:end + n] == marker:
            cur.setPosition(start - n); cur.setPosition(end + n, QTextCursor.MoveMode.KeepAnchor)
            cur.insertText(text)                                                 # marqueurs autour
            start, end = start - n, end - n
        else:
            cur.insertText(marker + text + marker)
            start, end = start + n, end + n
        cur.setPosition(start); cur.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
        self.edit.setTextCursor(cur)
        self.edit.setFocus()

    def _selected_blocks(self):
        """Lignes (blocs) touchées par la sélection, ou la ligne du curseur."""
        cur = self.edit.textCursor()
        doc = self.edit.document()
        start, end = cur.selectionStart(), cur.selectionEnd()
        if end > start and doc.findBlock(end).position() == end:
            end -= 1                          # sélection qui s'arrête au début de la ligne suivante
        b, last = doc.findBlock(start), doc.findBlock(end)
        blocks = [b]
        while b != last and b.next().isValid():
            b = b.next()
            blocks.append(b)
        return blocks

    def _replace_lines(self, func) -> None:
        blocks = self._selected_blocks()
        cur = self.edit.textCursor()
        cur.beginEditBlock()
        for i, b in enumerate(blocks):
            new = func(b.text(), i)
            if new != b.text():
                c = QTextCursor(b)
                c.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
                c.insertText(new)
        cur.endEditBlock()
        # sélectionner les lignes modifiées
        first, last = blocks[0], blocks[-1]
        c = QTextCursor(self.edit.document())
        c.setPosition(first.position())
        c.setPosition(last.position() + last.length() - 1, QTextCursor.MoveMode.KeepAnchor)
        self.edit.setTextCursor(c)
        self.edit.setFocus()

    _PREFIX_RX = re.compile(r"^(\s*)(- \[[ xX]\] |[-*+] |\d+[.)] |> )")

    def toggle_prefix(self, prefix: str, numbered: bool = False) -> None:
        """Ajoute (ou retire) une puce / numéro / case / citation au début des lignes sélectionnées."""
        blocks = self._selected_blocks()
        kind = lambda p: "num" if p and p.strip()[0].isdigit() else (p or "").strip()
        target = "num" if numbered else prefix.strip()
        all_have = all((m := self._PREFIX_RX.match(b.text())) and kind(m.group(2)) == target
                       for b in blocks if b.text().strip())

        def f(line, i):
            if not line.strip() and len(blocks) > 1:
                return line
            m = self._PREFIX_RX.match(line)
            indent = m.group(1) if m else re.match(r"^\s*", line).group(0)
            rest = line[m.end():] if m else line[len(indent):]
            if all_have:
                return indent + rest
            p = f"{i + 1}. " if numbered else prefix
            return indent + p + rest
        self._replace_lines(f)

    def set_heading(self, level: int) -> None:
        def f(line, i):
            rest = re.sub(r"^#{1,6}\s*", "", line)
            return ("#" * level + " " + rest) if level else rest
        self._replace_lines(f)

    def indent_lines(self, more: bool) -> None:
        self._replace_lines(lambda line, i: ("  " + line) if more else re.sub(r"^ {1,2}", "", line))

    def _insert_block(self, text: str, select: tuple = None) -> None:
        cur = self.edit.textCursor()
        cur.clearSelection()
        before = "" if cur.positionInBlock() == 0 and not cur.block().text() else "\n\n"
        if cur.positionInBlock() == 0 and not cur.block().text():
            prev = cur.block().previous()
            before = "\n" if prev.isValid() and prev.text().strip() else ""
        start = cur.position() + len(before)
        cur.insertText(before + text + "\n")
        if select:
            cur.setPosition(start + select[0]); cur.setPosition(start + select[1], QTextCursor.MoveMode.KeepAnchor)
        self.edit.setTextCursor(cur)
        self.edit.setFocus()

    def insert_link(self) -> None:
        cur = self.edit.textCursor()
        label = cur.selectedText() or "texte du lien"
        start = cur.selectionStart() if cur.hasSelection() else cur.position()
        cur.insertText(f"[{label}](https://)")
        url_start = start + len(label) + 3
        cur.setPosition(url_start); cur.setPosition(url_start + 8, QTextCursor.MoveMode.KeepAnchor)
        self.edit.setTextCursor(cur)
        self.edit.setFocus()

    def insert_table(self) -> None:
        table = "| Colonne 1 | Colonne 2 | Colonne 3 |\n| --- | --- | --- |\n|  |  |  |\n|  |  |  |"
        self._insert_block(table, (2, 11))

    def insert_rule(self) -> None:
        self._insert_block("---")


def default_colors(dark: bool) -> dict:
    if dark:
        return {"muted": "#8a8f98", "heading": "#e8e8e8", "accent": "#5b9bd5", "code": "#e0a45c"}
    return {"muted": "#9aa0a6", "heading": "#1f2328", "accent": "#1f6fd0", "code": "#b3541e"}
