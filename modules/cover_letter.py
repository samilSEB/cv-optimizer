"""
Generiert ein Anschreiben als .docx Datei.
"""

import io
from datetime import datetime
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH


def create_cover_letter_docx(
    letter_body: str,
    applicant_name: str,
    applicant_address: str = "",
    company_name: str = "",
    company_address: str = "",
    job_title: str = "",
) -> io.BytesIO:
    """
    Erstellt ein Anschreiben als .docx BytesIO.
    """
    doc = Document()

    # Seitenränder
    section = doc.sections[0]
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2)

    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)

    # Absender
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(applicant_name)
    run.font.size = Pt(11)
    if applicant_address:
        run = p.add_run(f"\n{applicant_address}")
        run.font.size = Pt(11)

    doc.add_paragraph()  # Leerzeile

    # Empfänger
    if company_name or company_address:
        p = doc.add_paragraph()
        if company_name:
            p.add_run(company_name).font.size = Pt(11)
        if company_address:
            p.add_run(f"\n{company_address}").font.size = Pt(11)

    # Datum
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    date_str = datetime.now().strftime("%d. %B %Y")
    # Deutsche Monatsnamen
    month_map = {
        "January": "Januar", "February": "Februar", "March": "März",
        "April": "April", "May": "Mai", "June": "Juni",
        "July": "Juli", "August": "August", "September": "September",
        "October": "Oktober", "November": "November", "December": "Dezember",
    }
    for en, de in month_map.items():
        date_str = date_str.replace(en, de)
    run = p.add_run(f"Ludwigsburg, {date_str}")
    run.font.size = Pt(11)

    doc.add_paragraph()  # Leerzeile

    # Betreff
    p = doc.add_paragraph()
    betreff = f"Bewerbung als {job_title}" if job_title else "Bewerbung"
    run = p.add_run(betreff)
    run.bold = True
    run.font.size = Pt(11)

    doc.add_paragraph()  # Leerzeile

    # Anrede
    p = doc.add_paragraph()
    run = p.add_run("Sehr geehrte Damen und Herren,")
    run.font.size = Pt(11)

    # Fließtext
    for paragraph_text in letter_body.strip().split("\n\n"):
        p = doc.add_paragraph()
        run = p.add_run(paragraph_text.strip())
        run.font.size = Pt(11)

    doc.add_paragraph()  # Leerzeile

    # Grußformel
    p = doc.add_paragraph()
    run = p.add_run("Mit freundlichen Grüßen")
    run.font.size = Pt(11)

    p = doc.add_paragraph()
    run = p.add_run(applicant_name)
    run.font.size = Pt(11)

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer
