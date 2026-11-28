"""PDF document parser supporting PyPDF, pdfplumber, and pytesseract OCR fallback."""
import io
from pathlib import Path
from typing import Optional
import pypdf
import pdfplumber
from src.config.logging_config import logger


def extract_text_from_pdf(file_path: str) -> str:
    """Extract raw text from PDF with multiple parsing strategies and OCR fallback.

    Args:
        file_path: Path to the target PDF file.

    Returns:
        Extracted text content.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF file not found at: {file_path}")

    extracted_pages = []

    # Strategy 1: pdfplumber (best for layout and table preservation)
    try:
        with pdfplumber.open(str(path)) as pdf:
            for page_num, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text and text.strip():
                    extracted_pages.append(text.strip())
        if extracted_pages:
            full_text = "\n\n".join(extracted_pages)
            if len(full_text.strip()) > 50:
                logger.info("Successfully extracted %d characters using pdfplumber.", len(full_text))
                return full_text
    except Exception as exc:
        logger.warning("pdfplumber extraction failed (%s); trying PyPDF.", exc)

    # Strategy 2: PyPDF fallback
    try:
        reader = pypdf.PdfReader(str(path))
        extracted_pages = []
        for page in reader.pages:
            t = page.extract_text()
            if t and t.strip():
                extracted_pages.append(t.strip())
        if extracted_pages:
            full_text = "\n\n".join(extracted_pages)
            if len(full_text.strip()) > 50:
                logger.info("Successfully extracted %d characters using PyPDF.", len(full_text))
                return full_text
    except Exception as exc:
        logger.warning("PyPDF extraction failed: %s", exc)

    # Strategy 3: OCR fallback using pytesseract if available
    try:
        import pytesseract
        from PIL import Image

        logger.info("Attempting OCR text extraction on PDF pages.")
        with pdfplumber.open(str(path)) as pdf:
            ocr_text_list = []
            for page in pdf.pages:
                im = page.to_image(resolution=150).original
                ocr_text = pytesseract.image_to_string(im)
                if ocr_text.strip():
                    ocr_text_list.append(ocr_text.strip())
            if ocr_text_list:
                return "\n\n".join(ocr_text_list)
    except Exception as ocr_exc:
        logger.info("OCR extraction was not required or unavailable: %s", ocr_exc)

    return "\n\n".join(extracted_pages) if extracted_pages else ""
