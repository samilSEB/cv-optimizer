"""
Schreibt den optimierten Lebenslauf in eine .docx Datei.
Verwendet das Template mit Platzhaltern und behält die Formatierung bei.
"""

import io
import os
from docx import Document


TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "..", "templates", "cv_template.docx")


def _replace_paragraph_placeholder(paragraph, placeholder, new_text):
    """Ersetzt einen Platzhalter in einem Paragraphen, behält Formatierung des ersten Runs."""
    full_text = paragraph.text
    if placeholder not in full_text:
        return False

    if not paragraph.runs:
        paragraph.text = new_text
        return True

    first_run = paragraph.runs[0]
    first_run.text = new_text
    for run in paragraph.runs[1:]:
        run.text = ""
    return True


def _replace_cell_placeholder(cell, placeholder, new_text):
    """Ersetzt einen Platzhalter in einer Tabellenzelle mit separaten Paragraphen pro Zeile."""
    full_text = cell.text.strip()
    if placeholder not in full_text:
        return False

    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    import copy

    first_para = cell.paragraphs[0]

    # Speichere Formatierung des ersten Runs
    font_name = None
    font_size = None
    font_bold = None
    para_format_xml = None

    if first_para.runs:
        fmt = first_para.runs[0].font
        font_name = fmt.name
        font_size = fmt.size
        font_bold = fmt.bold

    # Speichere Paragraph-Formatierung (Spacing etc.)
    if first_para._element.find(qn("w:pPr")) is not None:
        para_format_xml = copy.deepcopy(first_para._element.find(qn("w:pPr")))

    # Lösche alle existierenden Paragraphen aus der Zelle
    tc = cell._element
    for p_elem in tc.findall(qn("w:p")):
        tc.remove(p_elem)

    # Erstelle neue Paragraphen für jede Zeile
    lines = new_text.split("\n")
    for line in lines:
        new_p = OxmlElement("w:p")
        if para_format_xml is not None:
            new_p.append(copy.deepcopy(para_format_xml))

        new_r = OxmlElement("w:r")
        rPr = OxmlElement("w:rPr")

        if font_name:
            rFonts = OxmlElement("w:rFonts")
            rFonts.set(qn("w:ascii"), font_name)
            rFonts.set(qn("w:hAnsi"), font_name)
            rPr.append(rFonts)
        if font_size:
            sz = OxmlElement("w:sz")
            sz.set(qn("w:val"), str(int(font_size.pt * 2)))
            rPr.append(sz)
            szCs = OxmlElement("w:szCs")
            szCs.set(qn("w:val"), str(int(font_size.pt * 2)))
            rPr.append(szCs)
        if font_bold:
            b = OxmlElement("w:b")
            rPr.append(b)

        new_r.append(rPr)
        t = OxmlElement("w:t")
        t.set(qn("xml:space"), "preserve")
        t.text = line
        new_r.append(t)
        new_p.append(new_r)
        tc.append(new_p)

    return True


def write_optimized_cv(profil: str, skills_left: str, skills_right: str, template_path: str = None) -> io.BytesIO:
    """
    Erstellt einen optimierten CV als .docx BytesIO.
    """
    if template_path is None:
        template_path = TEMPLATE_PATH

    doc = Document(template_path)

    # Ersetze Profil-Platzhalter in Paragraphen
    for paragraph in doc.paragraphs:
        _replace_paragraph_placeholder(paragraph, "{{PROFIL}}", profil)

    # Ersetze Skills-Platzhalter in der Tabelle
    if len(doc.tables) >= 2:
        skills_table = doc.tables[1]
        row = skills_table.rows[0]
        _replace_cell_placeholder(row.cells[0], "{{SKILLS_LEFT}}", skills_left)
        _replace_cell_placeholder(row.cells[1], "{{SKILLS_RIGHT}}", skills_right)

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer
