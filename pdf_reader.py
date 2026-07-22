import os
import pdfplumber
import docx

def extract_text(file_path: str) -> str:
    """Extract raw text from PDF, DOCX, or TXT files."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = os.path.splitext(file_path)[1].lower()
    if extension == ".pdf":
        return _extract_pdf_text(file_path)
    if extension in {".docx", ".doc"}:
        return _extract_docx_text(file_path)
    if extension == ".txt":
        return _extract_txt_text(file_path)

    raise ValueError(f"Unsupported file type: {extension}")


def _extract_pdf_text(pdf_path: str) -> str:
    text = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text.append(page_text)
    return "\n".join(text).strip()


def _extract_docx_text(docx_path: str) -> str:
    document = docx.Document(docx_path)
    paragraphs = [para.text for para in document.paragraphs if para.text]
    return "\n".join(paragraphs).strip()


def _extract_txt_text(txt_path: str) -> str:
    with open(txt_path, encoding="utf-8", errors="ignore") as handle:
        return handle.read().strip()