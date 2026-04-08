"""
Parst einen Lebenslauf (.docx) in ein strukturiertes Dictionary.
"""

from docx import Document


SECTION_HEADERS = {"PROFIL", "BERUFSERFAHRUNG", "AUSBILDUNG", "KENNTNISSE & SKILLS"}


def parse_cv(docx_path: str) -> dict:
    """
    Parst den CV und gibt ein Dictionary zurück:
    {
        "name": str,
        "contact": str,
        "profil": str,
        "berufserfahrung": str,
        "ausbildung": str,
        "skills_left": str,
        "skills_right": str,
    }
    """
    doc = Document(docx_path)
    result = {
        "name": "",
        "contact": "",
        "profil": "",
        "berufserfahrung": "",
        "ausbildung": "",
        "skills_left": "",
        "skills_right": "",
    }

    # Table 0: Header mit Name und Kontaktdaten
    if doc.tables:
        header_table = doc.tables[0]
        cell_text = header_table.rows[0].cells[0].text.strip()
        lines = cell_text.split("\n")
        result["name"] = lines[0].strip() if lines else ""
        result["contact"] = "\n".join(lines[1:]).strip() if len(lines) > 1 else ""

    # Table 1: Skills
    if len(doc.tables) >= 2:
        skills_table = doc.tables[1]
        row = skills_table.rows[0]
        result["skills_left"] = row.cells[0].text.strip()
        result["skills_right"] = row.cells[1].text.strip()

    # Paragraphen nach Sektionen gruppieren
    current_section = None
    section_texts = {h: [] for h in SECTION_HEADERS}

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text in SECTION_HEADERS:
            current_section = text
            continue
        if current_section and text:
            section_texts[current_section].append(paragraph.text)

    result["profil"] = "\n".join(section_texts.get("PROFIL", []))
    result["berufserfahrung"] = "\n".join(section_texts.get("BERUFSERFAHRUNG", []))
    result["ausbildung"] = "\n".join(section_texts.get("AUSBILDUNG", []))

    return result
