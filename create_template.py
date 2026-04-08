"""
Erstellt ein Template aus dem Original-Lebenslauf.
Ersetzt Profil-Text und Skills-Tabelle durch Platzhalter,
behält alle Formatierungen (Schriftart, Größe, Farbe) bei.
"""

import os
import copy
from docx import Document


ORIGINAL_CV = "/Users/samilozturk/Documents/Lebenslauf_Samil_Oeztuerk_updated.docx"
TEMPLATE_OUTPUT = os.path.join(os.path.dirname(__file__), "templates", "cv_template.docx")


def replace_paragraph_text_keep_format(paragraph, new_text):
    """Ersetzt den Text eines Paragraphen, behält die Formatierung des ersten Runs."""
    if not paragraph.runs:
        paragraph.text = new_text
        return

    first_run = paragraph.runs[0]
    first_run.text = new_text

    for run in paragraph.runs[1:]:
        run.text = ""


def replace_cell_text_keep_format(cell, new_text):
    """Ersetzt den gesamten Text einer Tabellenzelle, behält die Formatierung."""
    for i, paragraph in enumerate(cell.paragraphs):
        if i == 0:
            replace_paragraph_text_keep_format(paragraph, new_text)
        else:
            for run in paragraph.runs:
                run.text = ""
            paragraph.text = ""


def create_template():
    doc = Document(ORIGINAL_CV)

    # Finde den PROFIL-Paragraphen und ersetze den nachfolgenden Text
    found_profil = False
    for paragraph in doc.paragraphs:
        if found_profil:
            replace_paragraph_text_keep_format(paragraph, "{{PROFIL}}")
            found_profil = False
            break
        if paragraph.text.strip() == "PROFIL":
            found_profil = True

    # Finde die Skills-Tabelle (Table 1 = zweite Tabelle)
    if len(doc.tables) >= 2:
        skills_table = doc.tables[1]
        row = skills_table.rows[0]
        replace_cell_text_keep_format(row.cells[0], "{{SKILLS_LEFT}}")
        replace_cell_text_keep_format(row.cells[1], "{{SKILLS_RIGHT}}")

    os.makedirs(os.path.dirname(TEMPLATE_OUTPUT), exist_ok=True)
    doc.save(TEMPLATE_OUTPUT)
    print(f"Template erstellt: {TEMPLATE_OUTPUT}")


if __name__ == "__main__":
    create_template()
