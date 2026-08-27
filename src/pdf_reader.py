from pathlib import Path
from pypdf import PdfReader


def extract_text_from_pdf(pdf_path):
    pdf_path = Path(pdf_path)

    reader = PdfReader(pdf_path)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text.strip()


if __name__ == "__main__":
    pdf_file = Path("data/cvs/candidate_01.pdf")

    text = extract_text_from_pdf(pdf_file)

    print("=" * 60)
    print("EXTRACTED CV TEXT")
    print("=" * 60)
    print(text)
