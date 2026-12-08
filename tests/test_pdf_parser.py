
from io import BytesIO

import pytest
from reportlab.pdfgen import canvas

from src.pdf_parser import extract_text_from_pdf


def create_test_pdf(text):
    output = BytesIO()
    pdf = canvas.Canvas(output)
    pdf.drawString(50, 750, text)
    pdf.save()
    output.seek(0)
    return output


def test_extract_text_from_pdf():
    pdf_file = create_test_pdf(
        "Developed a Python application for data cleaning."
    )

    result = extract_text_from_pdf(pdf_file)

    assert "Developed a Python application" in result


def test_empty_pdf():
    pdf_file = create_test_pdf("")

    with pytest.raises(ValueError, match="No readable text"):
        extract_text_from_pdf(pdf_file)


def test_invalid_pdf():
    with pytest.raises(ValueError, match="Could not read"):
        extract_text_from_pdf(BytesIO(b"This is not a PDF"))


def test_pdf_as_bytes():
    pdf_file = create_test_pdf("Worked with SQL databases.")
    pdf_bytes = pdf_file.getvalue()

    result = extract_text_from_pdf(pdf_bytes)

    assert "SQL databases" in result
