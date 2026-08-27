"""
Universal Job Description Parser.

This parser is job-agnostic.

It extracts:
    - job title
    - company
    - required skills
    - preferred skills
    - experience
    - responsibilities
    - education
    - soft skills
"""

from __future__ import annotations

import re
from typing import Any


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_text(text: str) -> str:

    if not text:
        return ""

    text = str(text).lower()

    replacements = {
        "–": "-",
        "—": "-",
        "−": "-",
        "•": "-",
        "·": "-",
        "_": " ",
        "/": " ",
        "\\": " ",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def normalize_heading(text: str) -> str:

    text = normalize_text(text)

    text = re.sub(
        r"^[\s\-•*]+",
        "",
        text,
    )

    text = text.rstrip(" :.-")

    return text.strip()


# ============================================================
# SECTION HEADINGS
# ============================================================

REQUIRED_HEADINGS = [
    "required skills",
    "required technical skills",
    "technical skills",
    "required qualifications",
    "requirements",
    "minimum qualifications",
    "basic qualifications",
    "what you'll need",
    "what you will need",
    "what we're looking for",
    "qualifications",
    "skills and qualifications",
    "skills qualifications",
]

PREFERRED_HEADINGS = [
    "preferred skills",
    "preferred qualifications",
    "preferred requirements",
    "desired qualifications",
    "nice to have",
    "nice-to-have",
    "bonus skills",
    "bonus qualifications",
    "additional qualifications",
]

RESPONSIBILITY_HEADINGS = [
    "responsibilities",
    "key responsibilities",
    "primary responsibilities",
    "core responsibilities",
    "duties",
    "key duties",
    "what you'll do",
    "what you will do",
    "your responsibilities",
    "role responsibilities",
]

EDUCATION_HEADINGS = [
    "education",
    "educational qualifications",
    "education requirements",
    "academic qualifications",
    "degree requirements",
]

EXPERIENCE_HEADINGS = [
    "experience",
    "experience required",
    "professional experience",
    "work experience",
    "experience requirements",
    "years of experience",
]

SOFT_SKILL_HEADINGS = [
    "soft skills",
    "personal skills",
    "core competencies",
    "competencies",
    "interpersonal skills",
]

ALL_SECTION_HEADINGS = (
    REQUIRED_HEADINGS
    + PREFERRED_HEADINGS
    + RESPONSIBILITY_HEADINGS
    + EDUCATION_HEADINGS
    + EXPERIENCE_HEADINGS
    + SOFT_SKILL_HEADINGS
)


# ============================================================
# HEADING DETECTION
# ============================================================

def is_heading(line: str) -> bool:

    if not line:
        return False

    cleaned = normalize_heading(line)

    if not cleaned:
        return False

    known_headings = {
        normalize_heading(x)
        for x in ALL_SECTION_HEADINGS
    }

    if cleaned in known_headings:
        return True

    if line.strip().endswith(":"):
        if len(cleaned.split()) <= 8:
            return True

    if (
        line.strip().isupper()
        and len(cleaned.split()) <= 8
    ):
        return True

    return False


# ============================================================
# SECTION EXTRACTION
# ============================================================

def split_sections(
    text: str,
) -> dict[str, str]:

    lines = text.splitlines()

    sections: dict[str, list[str]] = {}

    current_section = "general"

    sections[current_section] = []

    for line in lines:

        stripped = line.strip()

        if is_heading(stripped):

            heading = normalize_heading(
                stripped
            )

            current_section = heading

            sections.setdefault(
                current_section,
                [],
            )

            continue

        sections.setdefault(
            current_section,
            [],
        ).append(line)

    return {
        key: "\n".join(value).strip()
        for key, value in sections.items()
    }


def find_section(
    sections: dict[str, str],
    possible_headings: list[str],
) -> str:

    normalized_mapping = {
        normalize_heading(k): v
        for k, v in sections.items()
    }

    for heading in possible_headings:

        normalized = normalize_heading(
            heading
        )

        if normalized in normalized_mapping:
            return normalized_mapping[normalized]

    for actual_heading, content in normalized_mapping.items():

        for heading in possible_headings:

            normalized = normalize_heading(
                heading
            )

            if (
                normalized in actual_heading
                or actual_heading in normalized
            ):
                return content

    return ""


# ============================================================
# LIST EXTRACTION
# ============================================================

def clean_item(item: str) -> str:

    item = item.strip()

    item = re.sub(
        r"^[\-\u2022•·*]+\s*",
        "",
        item,
    )

    item = re.sub(
        r"^\d+[\.\)]\s*",
        "",
        item,
    )

    item = re.sub(
        r"\s+",
        " ",
        item,
    )

    return item.strip(" \t.,;:")


def deduplicate(
    values: list[str],
) -> list[str]:

    result = []

    seen = set()

    for value in values:

        key = normalize_text(value)

        if not key:
            continue

        if key in seen:
            continue

        seen.add(key)
        result.append(value)

    return result


def extract_list_items(
    section: str,
) -> list[str]:

    if not section:
        return []

    items = []

    for line in section.splitlines():

        line = line.strip()

        if not line:
            continue

        cleaned = clean_item(line)

        if cleaned:
            items.append(cleaned)

    if len(items) == 1:

        sentences = re.split(
            r"(?<=[.!?])\s+",
            items[0],
        )

        if len(sentences) > 1:

            items = [
                clean_item(x)
                for x in sentences
                if clean_item(x)
            ]

    return deduplicate(items)


# ============================================================
# JOB TITLE
# ============================================================

def parse_job_title(
    text: str,
) -> str:

    patterns = [
        r"job\s+title\s*:\s*(.+)",
        r"position\s*:\s*(.+)",
        r"role\s*:\s*(.+)",
        r"title\s*:\s*(.+)",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE,
        )

        if match:
            return match.group(1).strip()

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    ignored = {
        "requirements",
        "qualifications",
        "responsibilities",
        "about the role",
        "about us",
        "preferred qualifications",
        "education",
        "experience",
    }

    for line in lines[:15]:

        normalized = normalize_heading(line)

        if normalized in ignored:
            continue

        if len(line.split()) <= 8:

            if (
                "company" not in normalized
                and "location" not in normalized
                and "email" not in normalized
            ):
                return line

    return "Unknown"


# ============================================================
# COMPANY
# ============================================================

def parse_company(
    text: str,
) -> str:

    patterns = [
        r"company\s*:\s*(.+)",
        r"organization\s*:\s*(.+)",
        r"employer\s*:\s*(.+)",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE,
        )

        if match:
            return match.group(1).strip()

    return "Unknown"


# ============================================================
# EXPERIENCE
# ============================================================

def parse_experience(
    text: str,
) -> dict[str, float | None]:

    normalized = normalize_text(text)

    patterns = [
        r"(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*years?",
        r"(\d+(?:\.\d+)?)\s*to\s*(\d+(?:\.\d+)?)\s*years?",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            normalized,
        )

        if match:

            return {
                "min": float(match.group(1)),
                "max": float(match.group(2)),
            }

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*\+\s*years?",
        normalized,
    )

    if match:

        return {
            "min": float(match.group(1)),
            "max": None,
        }

    patterns = [
        r"at least\s+(\d+(?:\.\d+)?)\s*years?",
        r"minimum\s+(?:of\s+)?(\d+(?:\.\d+)?)\s*years?",
        r"(\d+(?:\.\d+)?)\s*years?\s*(?:or more|minimum)",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            normalized,
        )

        if match:

            return {
                "min": float(match.group(1)),
                "max": None,
            }

    return {
        "min": None,
        "max": None,
    }


# ============================================================
# EDUCATION
# ============================================================

def parse_education(
    text: str,
) -> dict[str, Any]:

    sections = split_sections(text)

    section = find_section(
        sections,
        EDUCATION_HEADINGS,
    )

    if not section:

        match = re.search(
            r"((?:bachelor|master|phd|doctorate)[^.]{0,300})",
            text,
            re.IGNORECASE,
        )

        if not match:

            return {
                "required": False,
                "text": "",
                "degrees": [],
            }

        section = match.group(1)

    education_text = re.sub(
        r"\s+",
        " ",
        section,
    ).strip()

    normalized = normalize_text(
        education_text
    )

    degrees = []

    degree_terms = [
        "bachelor",
        "bachelor's",
        "master",
        "master's",
        "associate",
        "associate's",
        "phd",
        "doctorate",
        "bsc",
        "b.sc",
        "b.s",
        "msc",
        "m.sc",
        "m.s",
    ]

    fields = [
        "computer science",
        "data science",
        "information technology",
        "information systems",
        "artificial intelligence",
        "machine learning",
        "statistics",
        "mathematics",
        "business analytics",
        "data analytics",
        "software engineering",
        "computer engineering",
        "engineering",
    ]

    for term in degree_terms + fields:

        if normalize_text(term) in normalized:
            degrees.append(term)

    return {
        "required": True,
        "text": education_text,
        "degrees": deduplicate(degrees),
    }


# ============================================================
# SOFT SKILLS
# ============================================================

def parse_soft_skills(
    text: str,
) -> list[str]:

    section = find_section(
        split_sections(text),
        SOFT_SKILL_HEADINGS,
    )

    return extract_list_items(section)


# ============================================================
# MAIN PARSER
# ============================================================

def parse_job_description(
    job_description: str,
) -> dict[str, Any]:

    if not job_description.strip():
        raise ValueError(
            "Job description cannot be empty."
        )

    sections = split_sections(
        job_description
    )

    required_section = find_section(
        sections,
        REQUIRED_HEADINGS,
    )

    preferred_section = find_section(
        sections,
        PREFERRED_HEADINGS,
    )

    responsibility_section = find_section(
        sections,
        RESPONSIBILITY_HEADINGS,
    )

    experience_section = find_section(
        sections,
        EXPERIENCE_HEADINGS,
    )

    return {
        "job_title": parse_job_title(
            job_description
        ),
        "company": parse_company(
            job_description
        ),
        "required_skills": extract_list_items(
            required_section
        ),
        "preferred_skills": extract_list_items(
            preferred_section
        ),
        "experience": parse_experience(
            experience_section or job_description
        ),
        "responsibilities": extract_list_items(
            responsibility_section
        ),
        "education": parse_education(
            job_description
        ),
        "soft_skills": parse_soft_skills(
            job_description
        ),
    }