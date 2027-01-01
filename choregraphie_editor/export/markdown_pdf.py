# -*- coding: utf-8 -*-
"""
Conversion du texte Markdown du champ « Information » en éléments ReportLab (PDF).

Géré : titres (#, ##, ###), gras, italique, barré, `code`, liens, listes à puces
et numérotées (avec niveaux), cases à cocher, citations, lignes de séparation,
tableaux, blocs de code. Un retour à la ligne simple reste un retour à la ligne,
comme dans l'aperçu de l'éditeur : un texte sans Markdown s'imprime comme avant.
Tout le texte est échappé : aucun contenu ne peut casser la mise en page du PDF.
"""
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle, XPreformatted
from reportlab.platypus.flowables import HRFlowable

_LIST = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(?:\[([ xX])\]\s+)?(.*)$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_HR = re.compile(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$")
_TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def inline(text: str) -> str:
    """Mise en forme d'une ligne : texte échappé puis balises ReportLab."""
    codes = []

    def keep_code(m):
        codes.append(f'<font face="Courier">{escape(m.group(1))}</font>')
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", keep_code, text)
    links = []

    def keep_link(m):
        url = m.group(2).replace('"', "%22")
        links.append((m.group(1), escape(url, {'"': "&quot;"})))
        return f"\x01{len(links) - 1}\x01"

    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", keep_link, text)
    text = escape(text)
    text = re.sub(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1", r"<b>\2</b>", text)
    text = re.sub(r"(?<![*\w])([*_])(?=\S)(.+?)(?<=\S)\1(?![*\w])", r"<i>\2</i>", text)
    text = re.sub(r"~~(?=\S)(.+?)(?<=\S)~~", r"<strike>\1</strike>", text)
    text = re.sub(r"\x01(\d+)\x01", lambda m: '<link href="{1}" color="#1F4FA3"><u>{0}</u></link>'.format(
        inline(links[int(m.group(1))][0]), links[int(m.group(1))][1]), text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)
    return text


def _styles(body: ParagraphStyle, title_color) -> dict:
    h = lambda name, size, before: ParagraphStyle(name, parent=body, fontName="Helvetica-Bold", fontSize=size,
                                                  leading=size * 1.25, spaceBefore=before, spaceAfter=3,
                                                  textColor=title_color)
    return {
        "body": body,
        "h1": h("md_h1", body.fontSize + 5, 8),
        "h2": h("md_h2", body.fontSize + 3, 6),
        "h3": h("md_h3", body.fontSize + 1, 4),
        "quote": ParagraphStyle("md_quote", parent=body, leftIndent=12, textColor=colors.HexColor("#555555"),
                                fontName="Helvetica-Oblique", borderPadding=(2, 0, 2, 6)),
        "cell": ParagraphStyle("md_cell", parent=body, fontSize=max(7, body.fontSize - 1),
                               leading=max(9, body.leading - 1)),
        "code": ParagraphStyle("md_code", parent=body, fontName="Courier", fontSize=max(7, body.fontSize - 1),
                               leading=max(9, body.leading - 1), backColor=colors.HexColor("#F3F4F6"),
                               borderPadding=4, leftIndent=4, rightIndent=4),
    }


def markdown_to_flowables(text: str, body: ParagraphStyle, title_color=colors.HexColor("#1F3A5F"),
                          width: float = 17 * cm) -> list:
    st = _styles(body, title_color)
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out, para = [], []
    i = 0

    def flush():
        if para:
            out.append(Paragraph("<br/>".join(inline(l.strip()) for l in para), st["body"]))
            para.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        # Bloc de code
        if stripped.startswith("```"):
            flush()
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i]); i += 1
            out.append(XPreformatted(escape("\n".join(code)), st["code"]))
            out.append(Spacer(1, 3))
            i += 1
            continue
        if not stripped:
            flush(); i += 1
            continue
        m = _HEADING.match(stripped)
        if m:
            flush()
            out.append(Paragraph(inline(m.group(2)), st["h" + str(min(3, len(m.group(1))))]))
            i += 1
            continue
        if _HR.match(stripped):
            flush()
            out.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#BBBBBB"),
                                  spaceBefore=4, spaceAfter=4))
            i += 1
            continue
        # Tableau : ligne d'en-tête | a | b | suivie de | --- | --- |
        if stripped.startswith("|") and i + 1 < len(lines) and _TABLE_SEP.match(lines[i + 1]):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not _TABLE_SEP.match(lines[i]):
                    cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                    rows.append(cells)
                i += 1
            ncol = max(len(r) for r in rows)
            data = [[Paragraph(("<b>%s</b>" if r_i == 0 else "%s") % inline(r[c]) if c < len(r) else "", st["cell"])
                     for c in range(ncol)] for r_i, r in enumerate(rows)]
            t = Table(data, colWidths=[width / ncol] * ncol, hAlign="LEFT")
            t.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#BBBBBB")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEF1F5")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]))
            out.append(t)
            out.append(Spacer(1, 4))
            continue
        m = _LIST.match(line)
        if m:
            flush()
            indent, marker, box, content = m.groups()
            level = len(indent.replace("\t", "    ")) // 2
            if box is not None:
                bullet = "[x]" if box.lower() == "x" else "[  ]"
            elif marker[0].isdigit():
                bullet = marker[:-1] + "."
            else:
                bullet = "\u2022" if level == 0 else "\u2013"
            style = ParagraphStyle(f"md_li{level}", parent=st["body"], leftIndent=14 + 14 * level,
                                   bulletIndent=2 + 14 * level, spaceBefore=0, spaceAfter=1)
            out.append(Paragraph(inline(content), style, bulletText=bullet))
            i += 1
            continue
        if stripped.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip()[1:].strip()); i += 1
            out.append(Paragraph("<br/>".join(inline(q) for q in quote), st["quote"]))
            continue
        para.append(line)
        i += 1
    flush()
    return out
