from io import BytesIO
from pathlib import Path

from pypdf import PdfReader


def extract_text_from_pdf(pdf_file):
    """
    Extract readable text from a PDF file.

    Accepts:
    - A PDF file path
    - A file-like object, such as Streamlit UploadedFile
    - PDF content as bytes

    Returns extracted text as a string.
    """

    try:
        if isinstance(pdf_file, bytes):
            pdf_file = BytesIO(pdf_file)

        if hasattr(pdf_file, "seek"):
            pdf_file.seek(0)

        reader = PdfReader(pdf_file, strict=False)

        if reader.is_encrypted:
            try:
                result = reader.decrypt("")
            except Exception as exc:
                raise ValueError(
                    "This PDF is password-protected."
                ) from exc

            if not result:
                raise ValueError(
                    "This PDF is password-protected."
                )

        extracted_pages = []

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                extracted_pages.append(page_text)

        extracted_text = "\n".join(extracted_pages).strip()

        if not extracted_text:
            raise ValueError(
                "No readable text found. This may be a scanned "
                "PDF and require OCR."
            )

        return extracted_text

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError(
            "Could not read this PDF. Please upload a valid PDF file."
        ) from exc
