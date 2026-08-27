from pathlib import Path

from src.pdf_reader import extract_text_from_pdf
from src.scoring import score_candidate, print_score


def main():
    pdf_path = Path("data/cvs/candidate_01.pdf")

    print("=" * 60)
    print("SCORING TEST")
    print("=" * 60)

    print(f"Reading: {pdf_path}")

    cv_text = extract_text_from_pdf(str(pdf_path))

    result = score_candidate(
        candidate_text=cv_text,
        candidate_name=pdf_path.name,
    )

    print_score(result)


if __name__ == "__main__":
    main()
