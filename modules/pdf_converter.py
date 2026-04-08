"""
Konvertiert .docx Dateien zu PDF.
Nutzt docx2pdf (benötigt Microsoft Word auf macOS).
"""

import io
import os
import tempfile


def convert_to_pdf(docx_bytes: io.BytesIO) -> io.BytesIO:
    """
    Konvertiert ein .docx BytesIO zu PDF BytesIO.
    Benötigt Microsoft Word auf macOS.
    """
    try:
        from docx2pdf import convert
    except ImportError:
        raise RuntimeError("docx2pdf ist nicht installiert. Bitte `pip install docx2pdf` ausführen.")

    with tempfile.TemporaryDirectory() as tmpdir:
        docx_path = os.path.join(tmpdir, "document.docx")
        pdf_path = os.path.join(tmpdir, "document.pdf")

        with open(docx_path, "wb") as f:
            f.write(docx_bytes.getvalue())

        try:
            convert(docx_path, pdf_path)
        except Exception as e:
            raise RuntimeError(
                f"PDF-Konvertierung fehlgeschlagen: {e}\n"
                "Stelle sicher, dass Microsoft Word installiert ist."
            )

        with open(pdf_path, "rb") as f:
            pdf_buffer = io.BytesIO(f.read())
            pdf_buffer.seek(0)
            return pdf_buffer
