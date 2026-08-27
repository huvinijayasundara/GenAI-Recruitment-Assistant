"""
Main entry point for the GenAI Recruitment Assistant.

Usage:
    python -m src.main

Pipeline:
    1. Load job description
    2. Parse job requirements dynamically
    3. Find candidate CVs
    4. Extract CV text
    5. Score candidates against parsed requirements
    6. Rank candidates
    7. Display ranking
    8. Display top candidates
    9. Recommend candidates for interview

IMPORTANT:
    Job-specific requirements are NOT hardcoded here.

    They are obtained from:
        src.job_parser.parse_job_description()

    Numerical scoring is handled by:
        src.scoring.score_candidate()
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from src.pdf_reader import extract_text_from_pdf
from src.job_parser import (
    load_job_description,
    parse_job_description,
)
from src.scoring import score_candidate


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CV_DIR = BASE_DIR / "data" / "cvs"

JOB_DESCRIPTION = (
    BASE_DIR
    / "data"
    / "job_descriptions"
    / "data_analyst.txt"
)


# ============================================================
# CONFIGURATION
# ============================================================

# Number of candidates to show in the detailed section.
TOP_CANDIDATES_COUNT = 5

# Candidates with these fit classifications are recommended.
RECOMMENDED_FITS = {
    "Strong",
    "Good",
}


# ============================================================
# DISPLAY HELPERS
# ============================================================

def print_header() -> None:
    """Print the application header."""

    print("=" * 80)
    print("                 GENAI RECRUITMENT ASSISTANT")
    print("=" * 80)
    print()


def print_job_information(
    requirements: Dict[str, Any],
) -> None:
    """
    Display basic information about the parsed job.
    """

    job_title = requirements.get(
        "job_title",
        "Unknown",
    )

    company = requirements.get(
        "company",
        "Unknown",
    )

    print(
        f"Job Title: {job_title}"
    )

    print(
        f"Company: {company}"
    )

    print(
        f"Job Description: {JOB_DESCRIPTION.name}"
    )

    print()


def print_job_requirements(
    requirements: Dict[str, Any],
) -> None:
    """
    Display the requirements extracted by job_parser.py.
    """

    print("=" * 80)
    print("                         JOB REQUIREMENTS")
    print("=" * 80)
    print()

    # --------------------------------------------------------
    # Required skills
    # --------------------------------------------------------

    print("Required Skills")

    required_skills = requirements.get(
        "required_skills",
        [],
    )

    if required_skills:

        for skill in required_skills:
            print(f"  ✓ {skill}")

    else:
        print("  None detected")

    print()

    # --------------------------------------------------------
    # Preferred skills
    # --------------------------------------------------------

    print("Preferred Skills")

    preferred_skills = requirements.get(
        "preferred_skills",
        [],
    )

    if preferred_skills:

        for skill in preferred_skills:
            print(f"  + {skill}")

    else:
        print("  None detected")

    print()

    # --------------------------------------------------------
    # Experience
    # --------------------------------------------------------

    print("Experience")

    experience = requirements.get(
        "experience",
        {},
    )

    minimum = experience.get("min")
    maximum = experience.get("max")

    if minimum is not None:

        print(
            f"  Minimum: {format_number(minimum)} years"
        )

    else:

        print(
            "  Minimum: Not specified"
        )

    if maximum is not None:

        print(
            f"  Maximum: {format_number(maximum)} years"
        )

    else:

        print(
            "  Maximum: Not specified"
        )

    print()

    # --------------------------------------------------------
    # Responsibilities
    # --------------------------------------------------------

    print("Responsibilities")

    responsibilities = requirements.get(
        "responsibilities",
        [],
    )

    if responsibilities:

        for responsibility in responsibilities:
            print(
                f"  ✓ {responsibility}"
            )

    else:

        print(
            "  None detected"
        )

    print()

    # --------------------------------------------------------
    # Education
    # --------------------------------------------------------

    print("Education")

    education = requirements.get(
        "education",
        {},
    )

    education_text = education.get(
        "text",
        "",
    )

    if education_text:

        print(
            f"  {education_text}"
        )

    else:

        print(
            "  Not specified"
        )

    print()

    # --------------------------------------------------------
    # Soft skills
    # --------------------------------------------------------

    print("Soft Skills")

    soft_skills = requirements.get(
        "soft_skills",
        [],
    )

    if soft_skills:

        for skill in soft_skills:
            print(
                f"  + {skill}"
            )

    else:

        print(
            "  None detected"
        )

    print()


def format_number(
    value: Any,
) -> str:
    """
    Format numeric values cleanly.

    Examples:
        1.0 -> "1"
        2.5 -> "2.5"
    """

    try:

        number = float(value)

        if number.is_integer():
            return str(int(number))

        return str(number)

    except (
        TypeError,
        ValueError,
    ):

        return str(value)


# ============================================================
# REQUIREMENT VALIDATION
# ============================================================

def validate_requirements(
    requirements: Dict[str, Any],
) -> List[str]:
    """
    Validate the structure returned by job_parser.py.

    Returns:
        List of validation errors.

    An empty list means the requirements are valid.
    """

    errors: List[str] = []

    if not isinstance(
        requirements,
        dict,
    ):

        return [
            "Parsed job requirements must be a dictionary."
        ]

    # --------------------------------------------------------
    # Job title
    # --------------------------------------------------------

    if not requirements.get(
        "job_title"
    ):

        errors.append(
            "Missing job_title."
        )

    # --------------------------------------------------------
    # Required skills
    # --------------------------------------------------------

    required_skills = requirements.get(
        "required_skills"
    )

    if required_skills is None:

        errors.append(
            "Missing required_skills."
        )

    elif not isinstance(
        required_skills,
        list,
    ):

        errors.append(
            "required_skills must be a list."
        )

    # --------------------------------------------------------
    # Preferred skills
    # --------------------------------------------------------

    preferred_skills = requirements.get(
        "preferred_skills"
    )

    if preferred_skills is None:

        errors.append(
            "Missing preferred_skills."
        )

    elif not isinstance(
        preferred_skills,
        list,
    ):

        errors.append(
            "preferred_skills must be a list."
        )

    # --------------------------------------------------------
    # Experience
    # --------------------------------------------------------

    experience = requirements.get(
        "experience"
    )

    if experience is None:

        errors.append(
            "Missing experience requirements."
        )

    elif not isinstance(
        experience,
        dict,
    ):

        errors.append(
            "experience must be a dictionary."
        )

    # --------------------------------------------------------
    # Responsibilities
    # --------------------------------------------------------

    responsibilities = requirements.get(
        "responsibilities"
    )

    if responsibilities is None:

        errors.append(
            "Missing responsibilities."
        )

    elif not isinstance(
        responsibilities,
        list,
    ):

        errors.append(
            "responsibilities must be a list."
        )

    # --------------------------------------------------------
    # Education
    # --------------------------------------------------------

    education = requirements.get(
        "education"
    )

    if education is None:

        errors.append(
            "Missing education requirements."
        )

    elif not isinstance(
        education,
        dict,
    ):

        errors.append(
            "education must be a dictionary."
        )

    # --------------------------------------------------------
    # Soft skills
    # --------------------------------------------------------

    soft_skills = requirements.get(
        "soft_skills"
    )

    if soft_skills is None:

        errors.append(
            "Missing soft_skills."
        )

    elif not isinstance(
        soft_skills,
        list,
    ):

        errors.append(
            "soft_skills must be a list."
        )

    return errors


# ============================================================
# FILE DISCOVERY
# ============================================================

def get_candidate_files() -> List[Path]:
    """
    Find all candidate PDF files.

    Returns:
        Sorted list of candidate PDF paths.

    Raises:
        FileNotFoundError:
            If the CV directory does not exist.

        NotADirectoryError:
            If the CV path is not a directory.
    """

    if not CV_DIR.exists():

        raise FileNotFoundError(
            f"CV directory not found: {CV_DIR}"
        )

    if not CV_DIR.is_dir():

        raise NotADirectoryError(
            f"CV path is not a directory: {CV_DIR}"
        )

    candidates = list(
        CV_DIR.glob("candidate_*.pdf")
    )

    # Deterministic ordering.
    candidates.sort(
        key=lambda path: path.name.lower()
    )

    return candidates


# ============================================================
# CANDIDATE PROCESSING
# ============================================================

def process_candidate(
    cv_path: Path,
    requirements: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """
    Extract text from one CV and calculate its score.

    Args:
        cv_path:
            Candidate PDF path.

        requirements:
            Parsed job requirements.

    Returns:
        Scoring result or None if processing fails.
    """

    print(
        f"Processing: {cv_path.name}"
    )

    try:

        # ----------------------------------------------------
        # Extract text
        # ----------------------------------------------------

        cv_text = extract_text_from_pdf(
            str(cv_path)
        )

        if not cv_text:

            print(
                f"  WARNING: No text extracted "
                f"from {cv_path.name}"
            )

            return None

        cv_text = cv_text.strip()

        if not cv_text:

            print(
                f"  WARNING: CV is empty: "
                f"{cv_path.name}"
            )

            return None

        # ----------------------------------------------------
        # Score candidate
        # ----------------------------------------------------

        result = score_candidate(
            candidate_text=cv_text,
            candidate_name=cv_path.name,
            job_requirements=requirements,
        )

        print(
            f"  Score: {result['score']}/100"
        )

        print(
            f"  Fit: {result['fit']}"
        )

        print()

        return result

    except Exception as error:

        print(
            f"  ERROR processing "
            f"{cv_path.name}: {error}"
        )

        print()

        return None


def process_candidates(
    candidates: List[Path],
    requirements: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """
    Process every candidate CV.

    Returns:
        Successfully scored candidates.
    """

    results: List[Dict[str, Any]] = []

    for cv_path in candidates:

        result = process_candidate(
            cv_path=cv_path,
            requirements=requirements,
        )

        if result is not None:

            results.append(
                result
            )

    return results


# ============================================================
# RANKING
# ============================================================

def rank_candidates(
    results: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Rank candidates from highest score to lowest score.

    Tie-breakers:
        1. Overall score descending
        2. Required skill score descending
        3. Experience score descending
        4. Candidate filename ascending
    """

    return sorted(
        results,
        key=lambda result: (
            -float(
                result.get(
                    "score",
                    0.0,
                )
            ),
            -float(
                result.get(
                    "required_skills",
                    {},
                ).get(
                    "score",
                    0.0,
                )
            ),
            -float(
                result.get(
                    "experience",
                    {},
                ).get(
                    "score",
                    0.0,
                )
            ),
            str(
                result.get(
                    "candidate",
                    "",
                )
            ).lower(),
        ),
    )


# ============================================================
# RANKING DISPLAY
# ============================================================

def print_ranking(
    results: List[Dict[str, Any]],
) -> None:
    """
    Display the complete candidate ranking.
    """

    print()
    print("=" * 80)
    print("                         CANDIDATE RANKING")
    print("=" * 80)

    print(
        f"{'Rank':<8}"
        f"{'Candidate':<30}"
        f"{'Score':<12}"
        f"{'Fit':<12}"
    )

    print("-" * 80)

    for rank, result in enumerate(
        results,
        start=1,
    ):

        candidate = str(
            result.get(
                "candidate",
                "Unknown",
            )
        )

        # Prevent extremely long filenames
        # from breaking the display.
        if len(candidate) > 28:

            candidate = (
                candidate[:25]
                + "..."
            )

        score = result.get(
            "score",
            0.0,
        )

        fit = result.get(
            "fit",
            "Unknown",
        )

        print(
            f"{rank:<8}"
            f"{candidate:<30}"
            f"{score:<12.2f}"
            f"{fit:<12}"
        )

    print()


# ============================================================
# TOP CANDIDATES
# ============================================================

def print_top_candidates(
    results: List[Dict[str, Any]],
    count: int = TOP_CANDIDATES_COUNT,
) -> None:
    """
    Display detailed information about the top candidates.
    """

    if count <= 0:
        return

    top_results = results[:count]

    if not top_results:
        return

    print("=" * 80)

    title = (
        f"TOP {len(top_results)} CANDIDATES"
    )

    print(
        f"{title:^80}"
    )

    print("=" * 80)
    print()

    for rank, result in enumerate(
        top_results,
        start=1,
    ):

        required = result.get(
            "required_skills",
            {},
        )

        preferred = result.get(
            "preferred_skills",
            {},
        )

        experience = result.get(
            "experience",
            {},
        )

        responsibilities = result.get(
            "responsibilities",
            {},
        )

        education = result.get(
            "education",
            {},
        )

        soft_skills = result.get(
            "soft_skills",
            {},
        )

        # ----------------------------------------------------
        # Candidate
        # ----------------------------------------------------

        print(
            f"#{rank} "
            f"{result.get('candidate', 'Unknown')}"
        )

        print(
            f"Overall Score: "
            f"{result.get('score', 0.0):.2f}/100"
        )

        print(
            f"Fit: "
            f"{result.get('fit', 'Unknown')}"
        )

        print()

        # ----------------------------------------------------
        # Score breakdown
        # ----------------------------------------------------

        print("Score Breakdown")

        print(
            f"  Required Skills: "
            f"{required.get('score', 0.0):.2f}/"
            f"{required.get('max_score', 0.0):.2f}"
        )

        print(
            f"  Preferred Skills: "
            f"{preferred.get('score', 0.0):.2f}/"
            f"{preferred.get('max_score', 0.0):.2f}"
        )

        print(
            f"  Experience: "
            f"{experience.get('score', 0.0):.2f}/"
            f"{experience.get('max_score', 0.0):.2f}"
        )

        print(
            f"  Responsibilities: "
            f"{responsibilities.get('score', 0.0):.2f}/"
            f"{responsibilities.get('max_score', 0.0):.2f}"
        )

        print(
            f"  Education: "
            f"{education.get('score', 0.0):.2f}/"
            f"{education.get('max_score', 0.0):.2f}"
        )

        print()

        # ----------------------------------------------------
        # Experience
        # ----------------------------------------------------

        years = experience.get(
            "years"
        )

        if years is None:

            print(
                "Experience: Unknown"
            )

        else:

            print(
                f"Experience: "
                f"{format_number(years)} years"
            )

        print(
            f"Experience Status: "
            f"{experience.get('status', 'Unknown')}"
        )

        print()

        # ----------------------------------------------------
        # Required skills
        # ----------------------------------------------------

        matched_required = required.get(
            "matched",
            [],
        )

        missing_required = required.get(
            "missing",
            [],
        )

        required_total = (
            len(matched_required)
            + len(missing_required)
        )

        print(
            f"Required Skills: "
            f"{len(matched_required)}/"
            f"{required_total} matched"
        )

        if matched_required:

            print("Matched:")

            for skill in matched_required:

                print(
                    f"  ✓ {skill}"
                )

        if missing_required:

            print("Missing:")

            for skill in missing_required:

                print(
                    f"  ✗ {skill}"
                )

        print()

        # ----------------------------------------------------
        # Preferred skills
        # ----------------------------------------------------

        matched_preferred = preferred.get(
            "matched",
            [],
        )

        missing_preferred = preferred.get(
            "missing",
            [],
        )

        preferred_total = (
            len(matched_preferred)
            + len(missing_preferred)
        )

        print(
            f"Preferred Skills: "
            f"{len(matched_preferred)}/"
            f"{preferred_total} matched"
        )

        if matched_preferred:

            print("Matched:")

            for skill in matched_preferred:

                print(
                    f"  ✓ {skill}"
                )

        if missing_preferred:

            print("Missing:")

            for skill in missing_preferred:

                print(
                    f"  - {skill}"
                )

        print()

        # ----------------------------------------------------
        # Responsibilities
        # ----------------------------------------------------

        matched_responsibilities = (
            responsibilities.get(
                "matched",
                [],
            )
        )

        missing_responsibilities = (
            responsibilities.get(
                "missing",
                [],
            )
        )

        print(
            "Responsibilities"
        )

        print(
            f"  Matched: "
            f"{len(matched_responsibilities)}"
        )

        print(
            f"  Missing: "
            f"{len(missing_responsibilities)}"
        )

        print()

        # ----------------------------------------------------
        # Education
        # ----------------------------------------------------

        print(
            "Education"
        )

        print(
            f"  Status: "
            f"{education.get('status', 'Unknown')}"
        )

        evidence = education.get(
            "evidence",
            [],
        )

        if evidence:

            print("  Evidence:")

            for item in evidence:

                print(
                    f"    ✓ {item}"
                )

        print()

        # ----------------------------------------------------
        # Soft skills
        # ----------------------------------------------------

        matched_soft = soft_skills.get(
            "matched",
            [],
        )

        missing_soft = soft_skills.get(
            "missing",
            [],
        )

        print(
            "Soft Skills"
        )

        print(
            f"  Matched: "
            f"{len(matched_soft)}"
        )

        if matched_soft:

            for skill in matched_soft:

                print(
                    f"    ✓ {skill}"
                )

        if missing_soft:

            print(
                f"  Missing: "
                f"{len(missing_soft)}"
            )

        print()
        print("-" * 80)
        print()


# ============================================================
# INTERVIEW RECOMMENDATIONS
# ============================================================

def print_recommendations(
    results: List[Dict[str, Any]],
) -> None:
    """
    Display candidates recommended for interview.

    Candidates classified as Strong or Good are recommended.
    """

    print("=" * 80)
    print("                    RECOMMENDED FOR INTERVIEW")
    print("=" * 80)
    print()

    recommended = [
        result
        for result in results
        if result.get(
            "fit"
        ) in RECOMMENDED_FITS
    ]

    if not recommended:

        print(
            "No candidates currently meet "
            "the recommendation threshold."
        )

        print()

        return

    for rank, result in enumerate(
        recommended,
        start=1,
    ):

        print(
            f"{rank}. "
            f"{result.get('candidate', 'Unknown')} "
            f"- "
            f"{result.get('score', 0.0):.2f}/100 "
            f"({result.get('fit', 'Unknown')})"
        )

    print()


# ============================================================
# SUMMARY
# ============================================================

def print_summary(
    results: List[Dict[str, Any]],
) -> None:
    """
    Print a final processing summary.
    """

    if not results:
        return

    strong_count = sum(
        1
        for result in results
        if result.get("fit") == "Strong"
    )

    good_count = sum(
        1
        for result in results
        if result.get("fit") == "Good"
    )

    moderate_count = sum(
        1
        for result in results
        if result.get("fit") == "Moderate"
    )

    weak_count = sum(
        1
        for result in results
        if result.get("fit") == "Weak"
    )

    print("=" * 80)
    print("                         SUMMARY")
    print("=" * 80)
    print()

    print(
        f"Candidates successfully scored: "
        f"{len(results)}"
    )

    print(
        f"Strong: {strong_count}"
    )

    print(
        f"Good: {good_count}"
    )

    print(
        f"Moderate: {moderate_count}"
    )

    print(
        f"Weak: {weak_count}"
    )

    print()


# ============================================================
# MAIN APPLICATION
# ============================================================

def main() -> None:
    """
    Run the complete recruitment assistant pipeline.
    """

    # ========================================================
    # HEADER
    # ========================================================

    print_header()

    # ========================================================
    # LOAD JOB DESCRIPTION
    # ========================================================

    print(
        "Loading job description..."
    )

    try:

        job_description = load_job_description(
            JOB_DESCRIPTION
        )

    except (
        FileNotFoundError,
        ValueError,
        OSError,
    ) as error:

        print(
            f"ERROR loading job description: "
            f"{error}"
        )

        return

    print(
        "Job description loaded successfully."
    )

    print()

    # ========================================================
    # PARSE JOB DESCRIPTION
    # ========================================================

    print(
        "Parsing job requirements..."
    )

    try:

        requirements = parse_job_description(
            job_description
        )

    except Exception as error:

        print(
            f"ERROR parsing job description: "
            f"{error}"
        )

        return

    # ========================================================
    # VALIDATE PARSED REQUIREMENTS
    # ========================================================

    validation_errors = validate_requirements(
        requirements
    )

    if validation_errors:

        print()
        print(
            "ERROR: Invalid parsed job requirements:"
        )

        for error in validation_errors:

            print(
                f"  ✗ {error}"
            )

        return

    print(
        "Job requirements parsed successfully."
    )

    print()

    # ========================================================
    # DISPLAY JOB
    # ========================================================

    print_job_information(
        requirements
    )

    print_job_requirements(
        requirements
    )

    # ========================================================
    # FIND CANDIDATE CVS
    # ========================================================

    print(
        "Searching for candidate CVs..."
    )

    try:

        candidates = get_candidate_files()

    except (
        FileNotFoundError,
        NotADirectoryError,
    ) as error:

        print(
            f"ERROR finding candidates: "
            f"{error}"
        )

        return

    print(
        f"Candidates Found: "
        f"{len(candidates)}"
    )

    print()

    if not candidates:

        print(
            "No candidate PDFs found."
        )

        print(
            f"Expected directory: {CV_DIR}"
        )

        return

    # ========================================================
    # PROCESS CANDIDATES
    # ========================================================

    print("=" * 80)
    print("                    PROCESSING CANDIDATES")
    print("=" * 80)
    print()

    results = process_candidates(
        candidates=candidates,
        requirements=requirements,
    )

    # ========================================================
    # CHECK RESULTS
    # ========================================================

    if not results:

        print(
            "No candidates could be scored."
        )

        return

    # ========================================================
    # RANK
    # ========================================================

    results = rank_candidates(
        results
    )

    # ========================================================
    # COMPLETE RANKING
    # ========================================================

    print_ranking(
        results
    )

    # ========================================================
    # TOP CANDIDATES
    # ========================================================

    print_top_candidates(
        results,
        count=TOP_CANDIDATES_COUNT,
    )

    # ========================================================
    # RECOMMENDATIONS
    # ========================================================

    print_recommendations(
        results
    )

    # ========================================================
    # SUMMARY
    # ========================================================

    print_summary(
        results
    )

    # ========================================================
    # COMPLETE
    # ========================================================

    print("=" * 80)
    print("                         COMPLETE")
    print("=" * 80)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
