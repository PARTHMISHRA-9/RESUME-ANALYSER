import fitz
from app.utils.app_error import AppError


def extract_text_from_pdf(path):
    try:
        text_parts = []
        with fitz.open(path) as document:
            if document.page_count == 0:
                raise AppError("PDF has no pages", 400)
            for page in document:
                text_parts.append(page.get_text("text"))
        text = "\n".join(text_parts).strip()
        if not text:
            raise AppError("No readable text found in PDF", 400)
        return text
    except AppError:
        raise
    except Exception as exc:
        raise AppError(f"Unable to parse PDF: {exc}", 400)
