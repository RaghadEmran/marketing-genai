from typing import Tuple
from pypdf import PdfReader
from docx import Document

def read_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    texts = []
    for page in reader.pages:
        texts.append(page.extract_text() or "")
    return "\n".join(texts).strip()

def read_docx(file_path: str) -> str:
    doc = Document(file_path)
    return "\n".join([p.text for p in doc.paragraphs]).strip()

def ingest_file(file_path: str) -> Tuple[str, str]:
    lower = file_path.lower()
    if lower.endswith(".pdf"):
        return read_pdf(file_path), "pdf"
    if lower.endswith(".docx"):
        return read_docx(file_path), "docx"
    if lower.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().strip(), "txt"
    raise ValueError("Unsupported file type. Use PDF/DOCX/TXT.")
