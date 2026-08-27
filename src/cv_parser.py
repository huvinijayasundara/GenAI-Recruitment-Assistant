"""
Universal CV / Resume parser.

Extracts:
    - candidate name
    - candidate number
    - email
    - phone
    - skills
    - education
    - experience
    - projects
    - certifications
    - complete text
"""

from __future__ import annotations

import re
from typing import Any


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_text(text: str) -> str:
    text = text or ""

    text = text.lower()

    text = text.replace("–", "-")
    text = text.replace("—", "-")

    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


# ============================================================
# EMAIL
# ============================================================

def extract_email(text: str) -> str:

    match = re.search(
        r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
        text,
        re.IGNORECASE,
    )

    if match:
        return match.group(0).strip()

    return ""


# ============================================================
# PHONE
# ============================================================

def extract_phone(text: str) -> str:

    patterns = [
        r"\+?\d[\d\s().-]{8,}\d",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
        )

        if match:

            value = match.group(0).strip()

            digits = re.sub(
                r"\D",
                "",
                value,
            )

            if 8 <= len(digits) <= 15:
                return value

    return ""


# ============================================================
# PERSON NAME VALIDATION
# ============================================================

def looks_like_person_name(value: str) -> bool:

    value = value.strip()

    if not value:
        return False

    if len(value) > 60:
        return False

    if any(
        character.isdigit()
        for character in value
    ):
        return False

    words = value.split()

    if not 2 <= len(words) <= 4:
        return False

    blocked = {
        "resume",
        "curriculum",
        "vitae",
        "profile",
        "summary",
        "objective",
        "experience",
        "education",
        "skills",
        "projects",
        "certifications",
        "developer",
        "engineer",
        "analyst",
        "university",
        "college",
        "software",
        "programming",
        "business",
        "email",
        "phone",
        "linkedin",
        "github",
        "candidate",
        "professional",
        "technical",
        "data",
    }

    lowered = value.lower()

    for word in words:

        cleaned_word = re.sub(
            r"[^A-Za-z'-]",
            "",
            word,
        ).lower()

        if cleaned_word in blocked:
            return False

    for word in words:

        cleaned = re.sub(
            r"[^A-Za-z'-]",
            "",
            word,
        )

        if not cleaned:
            return False

    return True


# ============================================================
# CANDIDATE NUMBER
# ============================================================

def extract_candidate_number(text: str) -> str:

    patterns = [

        # CANDIDATE 01
        r"^\s*CANDIDATE\s*[-:#]?\s*0*(\d+)\s*$",

        # Candidate 01
        r"^\s*Candidate\s*[-:#]?\s*0*(\d+)\s*$",

        # CANDIDATE NO 01
        r"^\s*CANDIDATE\s*(?:NO|NUMBER)\s*[-:#]?\s*0*(\d+)\s*$",

    ]

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        for pattern in patterns:

            match = re.match(
                pattern,
                line,
                re.IGNORECASE,
            )

            if match:

                return str(
                    int(match.group(1))
                )

    return ""


# ============================================================
# NAME
# ============================================================

def extract_name(
    text: str,
) -> str:

    raw_lines = text.splitlines()

    lines = []

    for line in raw_lines:

        cleaned = line.strip()

        if cleaned:
            lines.append(cleaned)

    if not lines:
        return "Unknown Candidate"

    email = extract_email(text)

    phone = extract_phone(text)

    # --------------------------------------------------------
    # Explicit name labels
    # --------------------------------------------------------

    name_patterns = [

        r"^\s*(?:candidate\s+name|full\s+name|name)\s*:\s*(.+?)\s*$",

        r"^\s*candidate\s*[-#]?\s*name\s*:\s*(.+?)\s*$",

    ]

    for line in lines[:20]:

        for pattern in name_patterns:

            match = re.match(
                pattern,
                line,
                re.IGNORECASE,
            )

            if match:

                candidate = match.group(1).strip()

                if looks_like_person_name(candidate):
                    return candidate

    # --------------------------------------------------------
    # Candidate-number format
    #
    # Example:
    #
    # CANDIDATE 01
    # DATA ANALYST
    #
    # This is NOT a real person name.
    #
    # The application will later display:
    #
    # Candidate 1
    # --------------------------------------------------------

    candidate_number = extract_candidate_number(
        text
    )

    if candidate_number:

        return f"Candidate {candidate_number}"

    # --------------------------------------------------------
    # Examine first lines for an actual name
    # --------------------------------------------------------

    for line in lines[:10]:

        if email and email in line:
            continue

        if phone and phone in line:
            continue

        lowered = line.lower()

        if any(
            token in lowered
            for token in [
                "linkedin",
                "github",
                "http://",
                "https://",
                "@",
            ]
        ):
            continue

        if ":" in line:
            continue

        if looks_like_person_name(line):

            if line.endswith("."):
                continue

            return line

    # --------------------------------------------------------
    # Same-line contact information
    # --------------------------------------------------------

    if lines:

        first_line = lines[0]

        first_line = re.sub(
            r"\S+@\S+",
            "",
            first_line,
        )

        first_line = re.sub(
            r"\+?\d[\d\s().-]{8,}\d",
            "",
            first_line,
        )

        first_line = re.sub(
            r"\s+",
            " ",
            first_line,
        ).strip(" -|,")

        if looks_like_person_name(
            first_line
        ):
            return first_line

    return "Unknown Candidate"


# ============================================================
# GENERIC CV SECTIONS
# ============================================================

SECTION_NAMES = [

    "skills",
    "technical skills",
    "technical skills",
    "core skills",
    "competencies",
    "technical competencies",
    "soft skills",

    "education",

    "experience",
    "work experience",
    "professional experience",
    "professional experience",
    "employment",

    "projects",

    "certifications",
    "certificates",

    "summary",
    "professional summary",
    "profile",
    "objective",

    "achievements",
]


def is_section_heading(
    line: str,
) -> bool:

    normalized = normalize_text(
        line
    ).rstrip(":")

    if normalized in SECTION_NAMES:
        return True

    if (
        line.isupper()
        and len(line.split()) <= 5
    ):
        return True

    return False


def extract_sections(
    text: str,
) -> dict[str, str]:

    sections: dict[
        str,
        list[str],
    ] = {}

    current = "general"

    sections[current] = []

    for line in text.splitlines():

        stripped = line.strip()

        if not stripped:
            continue

        if is_section_heading(
            stripped
        ):

            current = normalize_text(
                stripped
            ).rstrip(":")

            sections.setdefault(
                current,
                [],
            )

            continue

        sections.setdefault(
            current,
            [],
        ).append(stripped)

    return {
        key: "\n".join(value)
        for key, value in sections.items()
    }


# ============================================================
# SKILLS
# ============================================================

def extract_skills(
    text: str,
) -> list[str]:

    sections = extract_sections(
        text
    )

    skill_text = []

    for key, value in sections.items():

        if any(
            keyword in key
            for keyword in [
                "skill",
                "competenc",
                "technology",
                "technical",
                "tools",
            ]
        ):

            skill_text.append(
                value
            )

    combined = "\n".join(
        skill_text
    )

    if not combined:
        return []

    skills = []

    for line in combined.splitlines():

        line = line.strip()

        if not line:
            continue

        pieces = re.split(
            r"[,|;]",
            line,
        )

        for piece in pieces:

            piece = re.sub(
                r"^[\-\u2022•*]+\s*",
                "",
                piece,
            ).strip()

            if (
                piece
                and len(piece) <= 80
            ):
                skills.append(
                    piece
                )

    result = []

    seen = set()

    for skill in skills:

        key = normalize_text(
            skill
        )

        if (
            key
            and key not in seen
        ):

            seen.add(key)

            result.append(
                skill
            )

    return result


# ============================================================
# MAIN CV PARSER
# ============================================================

def parse_cv(
    cv_text: str,
    filename: str = "",
) -> dict[str, Any]:

    if not cv_text.strip():

        raise ValueError(
            "CV text cannot be empty."
        )

    candidate_number = (
        extract_candidate_number(
            cv_text
        )
    )

    name = extract_name(
        cv_text
    )

    return {

        "filename": filename,

        "name": name,

        "candidate_number": candidate_number,

        "email": extract_email(
            cv_text
        ),

        "phone": extract_phone(
            cv_text
        ),

        "skills": extract_skills(
            cv_text
        ),

        "sections": extract_sections(
            cv_text
        ),

        "text": cv_text,
    }