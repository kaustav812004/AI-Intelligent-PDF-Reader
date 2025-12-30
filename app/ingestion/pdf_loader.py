import fitz  # PyMuPDF
from pdf2image import convert_from_path
import pytesseract


def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    pages = []

    for i, page in enumerate(doc):
        text = page.get_text().strip()

        # OCR only if text is missing
        if not text:
            images = convert_from_path(
                pdf_path,
                dpi=300,
                first_page=i + 1,
                last_page=i + 1
            )
            text = pytesseract.image_to_string(
                images[0],
                lang="eng",
                config="--oem 3 --psm 6"
            )

        pages.append({
            "page": i + 1,
            "text": text.strip()
        })

    return pages
