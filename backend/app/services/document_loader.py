from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader


def extract_document_text(filename: str, content: bytes) -> str:
    extension = Path(filename).suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(BytesIO(content))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)

    elif extension == ".docx":
        document = Document(BytesIO(content))
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)

    elif extension == ".txt":
        text = content.decode("utf-8-sig", errors="replace")

    else:
        raise ValueError(f"Unsupported document type: {extension}")

    text = text.strip()
    if not text:
        raise ValueError(f"No readable text found in {filename}.")

    return text
