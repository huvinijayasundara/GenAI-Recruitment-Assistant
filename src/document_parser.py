"""
Universal document extraction utilities.

Supports:
    - PDF
    - DOCX
    - TXT
    - MD

This module is independent of the job or profession.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path


# ============================================================
# PDF
# ============================================================

def extract_pdf_text(data: bytes) -> str:
    """
    Extract readable text from a PDF.
    """

    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise ImportError(
            "pypdf is required. Run: pip install pypdf"
        ) from exc

    reader = PdfReader(BytesIO(data))

    pages = []

    for page in reader.pages:
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""

        if text.strip():
            pages.append(text)

    return "\n".join(pages).strip()


# ============================================================
# DOCX
# ============================================================

def extract_docx_text(data: bytes) -> str:
    """
    Extract paragraphs and table contents from DOCX.
    """

    try:
        from docx import Document
    except ImportError as exc:
        raise ImportError(
            "python-docx is required. "
            "Run: pip install python-docx"
        ) from exc

    document = Document(BytesIO(data))

    paragraphs = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if text:
            paragraphs.append(text)

    for table in document.tables:
        for row in table.rows:

            values = []

            for cell in row.cells:
                text = cell.text.strip()

                if text:
                    values.append(text)

            if values:
                paragraphs.append(" | ".join(values))

    return "\n".join(paragraphs).strip()


# ============================================================
# TEXT
# ============================================================

def extract_txt_text(data: bytes) -> str:
    """
    Extract text from TXT or Markdown files.
    """

    encodings = [
        "utf-8",
        "utf-8-sig",
        "cp1252",
        "latin-1",
    ]

    for encoding in encodings:
        try:
            return data.decode(encoding).strip()
        except UnicodeDecodeError:
            continue

    raise ValueError(
        "Unable to decode text file."
    )


# ============================================================
# UNIVERSAL
# ============================================================

def extract_text_from_bytes(
    data: bytes,
    filename: str,
) -> str:
    """
    Select parser based on file extension.
    """

    extension = Path(filename).suffix.lower()

    if extension == ".pdf":
        return extract_pdf_text(data)

    if extension == ".docx":
        return extract_docx_text(data)

    if extension in {".txt", ".text", ".md"}:
        return extract_txt_text(data)

    raise ValueError(
        f"Unsupported file type: {extension}. "
        "Supported formats: PDF, DOCX, TXT, MD."
    )


def extract_text_from_file(
    filename: str | Path,
) -> str:
    """
    Read a file and extract its text.
    """

    path = Path(filename)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {path}"
        )

    data = path.read_bytes()

    return extract_text_from_bytes(
        data,
        path.name,
    )


def validate_extracted_text(
    text: str,
    filename: str,
) -> str:
    """
    Validate extracted document text.
    """

    if not text or not text.strip():
        raise ValueError(
            f"No readable text found in {filename}."
        )

    if len(text.strip()) < 30:
        raise ValueError(
            f"Very little readable text was found "
            f"in {filename}."
        )

    return text.strip()