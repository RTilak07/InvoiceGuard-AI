
import os

import fitz
import pytesseract
from dotenv import load_dotenv
from PIL import Image

from io import BytesIO

load_dotenv()

# Optional: Set the Tesseract executable path in .env
TESSERACT_PATH = os.getenv("TESSERACT_CMD")

if TESSERACT_PATH:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extract text from a PDF.
    Uses OCR for pages with little or no selectable text.
    """

    extracted_pages = []

    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")

        if document.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        if len(document) == 0:
            raise ValueError("The uploaded PDF is empty.")

        if len(document) > 20:
            raise ValueError("PDF cannot contain more than 20 pages.")

        for page_number, page in enumerate(document):

            # First attempt: direct text extraction
            text = page.get_text().strip()

            # Second attempt: OCR for scanned pages
            if len(text) < 30:

                pix = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2),
                    alpha=False
                )

                image_bytes = pix.tobytes("png")

                image = Image.open(BytesIO(image_bytes))

                text = pytesseract.image_to_string(image).strip()

            extracted_pages.append(
                f"\n--- Page {page_number + 1} ---\n{text}"
            )

        document.close()

        final_text = "\n".join(extracted_pages)

        if not final_text.strip():
            raise ValueError("Could not extract any readable text from this PDF.")

        return final_text

    except Exception as error:
        raise ValueError(f"PDF extraction failed: {error}") from error
