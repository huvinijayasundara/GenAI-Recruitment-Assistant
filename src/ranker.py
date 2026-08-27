"""
Candidate ranking module.

Reads CVs from data/cvs, extracts candidate information,
calculates deterministic scores, and optionally generates
GenAI candidate analysis using Google Gemini.

The deterministic scoring engine remains independent from
the Generative AI layer.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.cv_parser import parse_cv
from src.document_parser import (
    extract_text_from_file,
    validate_extracted_text,
)
from src.llm import generate_candidate_analysis
from src.scoring import score_candidate


# ============================================================
# CONFIGURATION
# ============================================================

CV_DIRECTORY = Path("data/cvs")

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
    ".md",
}


# ============================================================
# RANK CANDIDATES
# ============================================================

def rank_candidates(
    job_description: str,
    job_requirements: dict[str, Any],
    cv_directory: str | Path = CV_DIRECTORY,
    generate_ai: bool = True,
) -> list[dict[str, Any]]:
    """
    Process and rank all supported CVs.

    Processing pipeline:

        CV
        ↓
        Document extraction
        ↓
        CV parsing
        ↓
        Deterministic scoring
        ↓
        Optional Gemini analysis
        ↓
        Ranking
    """

    cv_directory = Path(cv_directory)

    if not cv_directory.exists():
        raise FileNotFoundError(
            f"CV directory not found: {cv_directory}"
        )

    files = sorted(
        [
            path
            for path in cv_directory.iterdir()
            if (
                path.is_file()
                and path.suffix.lower()
                in SUPPORTED_EXTENSIONS
            )
        ]
    )

    if not files:
        raise FileNotFoundError(
            f"No supported CV files found in: "
            f"{cv_directory}"
        )

    results: list[dict[str, Any]] = []

    for cv_file in files:

        print(
            f"Processing: {cv_file.name}"
        )

        try:

            # ------------------------------------------------
            # 1. EXTRACT CV TEXT
            # ------------------------------------------------

            cv_text = extract_text_from_file(
                cv_file
            )

            cv_text = validate_extracted_text(
                cv_text,
                cv_file.name,
            )

            # ------------------------------------------------
            # 2. PARSE CV
            # ------------------------------------------------

            parsed_cv = parse_cv(
                cv_text,
                cv_file.name,
            )

            candidate_name = parsed_cv["name"]

            # ------------------------------------------------
            # 3. DETERMINISTIC SCORING
            #
            # This is NOT handled by Gemini.
            # ------------------------------------------------

            result = score_candidate(
                candidate_text=cv_text,
                candidate_name=candidate_name,
                job_requirements=job_requirements,
            )

            # ------------------------------------------------
            # 4. ADD CANDIDATE INFORMATION
            # ------------------------------------------------

            result["filename"] = cv_file.name
            result["email"] = parsed_cv["email"]
            result["phone"] = parsed_cv["phone"]
            result["skills"] = parsed_cv["skills"]
            result["cv_text"] = cv_text

            # ------------------------------------------------
            # 5. GENERATIVE AI ANALYSIS
            #
            # Gemini receives:
            #   - Job description
            #   - Candidate CV
            #   - Deterministic scoring evidence
            #
            # Gemini does NOT calculate the score.
            # ------------------------------------------------

            if generate_ai:

                result["ai_analysis"] = (
                    generate_candidate_analysis(
                        job_description=job_description,
                        candidate_cv=cv_text,
                        scoring_result=result,
                    )
                )

            else:

                result["ai_analysis"] = ""

            results.append(result)

        except Exception as error:

            print(
                f"ERROR processing "
                f"{cv_file.name}: {error}"
            )

    # --------------------------------------------------------
    # 6. RANK CANDIDATES
    # --------------------------------------------------------

    results.sort(
        key=lambda candidate: candidate["score"],
        reverse=True,
    )

    # --------------------------------------------------------
    # 7. ASSIGN RANK
    # --------------------------------------------------------

    for rank, candidate in enumerate(
        results,
        start=1,
    ):
        candidate["rank"] = rank

    return results