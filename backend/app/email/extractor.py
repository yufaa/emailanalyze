import logging

import fitz

logger = logging.getLogger(__name__)


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as e:
        logger.warning("Cannot open PDF: %s", e)
        return ""

    if doc.is_encrypted:
        logger.warning("PDF is encrypted, cannot extract text")
        doc.close()
        return ""

    text_parts = []
    try:
        for page in doc:
            text_parts.append(page.get_text())
    except Exception as e:
        logger.warning("Error reading PDF page: %s", e)
    finally:
        doc.close()

    return "\n".join(text_parts).strip()
