"""
Universal candidate-job scoring engine.

Scoring:
    Required skills       40
    Preferred skills      10
    Experience            20
    Responsibilities      20
    Education             10

Total                   100
"""

from __future__ import annotations

import re
from typing import Any


# ============================================================
# WEIGHTS
# ============================================================

REQUIRED_POINTS = 40.0
PREFERRED_POINTS = 10.0
EXPERIENCE_POINTS = 20.0
RESPONSIBILITY_POINTS = 20.0
EDUCATION_POINTS = 10.0


# ============================================================
# STOP WORDS
# ============================================================

STOP_WORDS = {
    "the",
    "and",
    "for",
    "with",
    "from",
    "into",
    "using",
    "use",
    "used",
    "this",
    "that",
    "these",
    "those",
    "their",
    "them",
    "they",
    "will",
    "shall",
    "should",
    "have",
    "has",
    "had",
    "are",
    "was",
    "were",
    "been",
    "being",
    "work",
    "working",
    "role",
    "roles",
    "responsible",
    "responsibilities",
    "support",
    "supports",
    "perform",
    "performing",
    "ensure",
    "including",
    "such",
    "other",
    "related",
    "required",
    "requirements",
    "ability",
    "candidate",
    "develop",
    "developing",
    "build",
    "building",
    "strong",
    "experience",
}


# ============================================================
# ALIASES
# ============================================================

ALIASES = {
    "python": {
        "python",
        "python programming",
    },
    "javascript": {
        "javascript",
        "js",
    },
    "typescript": {
        "typescript",
        "ts",
    },
    "machine learning": {
        "machine learning",
        "ml",
        "machine-learning",
    },
    "artificial intelligence": {
        "artificial intelligence",
        "ai",
    },
    "deep learning": {
        "deep learning",
        "dl",
    },
    "natural language processing": {
        "natural language processing",
        "nlp",
    },
    "microsoft excel": {
        "microsoft excel",
        "excel",
        "ms excel",
    },
    "power bi": {
        "power bi",
        "powerbi",
    },
    "amazon web services": {
        "amazon web services",
        "aws",
    },
    "google cloud platform": {
        "google cloud platform",
        "gcp",
    },
    "microsoft azure": {
        "microsoft azure",
        "azure",
    },
    "postgresql": {
        "postgresql",
        "postgres",
    },
    "scikit learn": {
        "scikit learn",
        "sklearn",
    },
    "object oriented programming": {
        "object oriented programming",
        "oop",
    },
    "rest api": {
        "rest api",
        "restful api",
        "rest apis",
    },
    "sql": {
        "sql",
        "structured query language",
    },
    "nosql": {
        "nosql",
        "no sql",
    },
    "c plus plus": {
        "c++",
        "cpp",
        "c plus plus",
    },
    "c sharp": {
        "c#",
        "c sharp",
    },
}


# ============================================================
# NORMALIZATION
# ============================================================

def normalize(text: str) -> str:

    if not text:
        return ""

    text = str(text).lower()

    replacements = {
        "–": "-",
        "—": "-",
        "_": " ",
        "/": " ",
        "\\": " ",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = text.replace("-", " ")

    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


def words(text: str) -> set[str]:

    normalized = normalize(text)

    return {
        word
        for word in re.findall(
            r"\b[a-zA-Z0-9+#.]{2,}\b",
            normalized,
        )
        if word not in STOP_WORDS
    }


# ============================================================
# ALIAS MATCHING
# ============================================================

def aliases_for(
    requirement: str,
) -> set[str]:

    normalized = normalize(requirement)

    result = {normalized}

    for canonical, aliases in ALIASES.items():

        normalized_aliases = {
            normalize(x)
            for x in aliases
        }

        canonical_normalized = normalize(
            canonical
        )

        if normalized == canonical_normalized:

            result.update(
                normalized_aliases
            )

        elif normalized in normalized_aliases:

            result.add(
                canonical_normalized
            )

            result.update(
                normalized_aliases
            )

    return result


def phrase_match(
    candidate_text: str,
    requirement: str,
) -> bool:

    candidate = normalize(
        candidate_text
    )

    for alias in aliases_for(requirement):

        if not alias:
            continue

        if " " in alias:

            if alias in candidate:
                return True

        else:

            if re.search(
                rf"\b{re.escape(alias)}\b",
                candidate,
            ):
                return True

    return False


# ============================================================
# SIMILARITY
# ============================================================

def similarity(
    candidate_text: str,
    requirement: str,
) -> float:

    candidate_words = words(
        candidate_text
    )

    requirement_words = words(
        requirement
    )

    if not requirement_words:
        return 0.0

    overlap = (
        candidate_words
        & requirement_words
    )

    return len(overlap) / len(
        requirement_words
    )


def evidence_score(
    candidate_text: str,
    requirement: str,
) -> float:

    if phrase_match(
        candidate_text,
        requirement,
    ):
        return 1.0

    similarity_score = similarity(
        candidate_text,
        requirement,
    )

    if similarity_score >= 0.75:
        return 0.9

    if similarity_score >= 0.50:
        return 0.75

    if similarity_score >= 0.35:
        return 0.5

    return 0.0


# ============================================================
# LIST SCORING
# ============================================================

def score_requirements(
    candidate_text: str,
    requirements: list[str],
    max_points: float,
) -> dict[str, Any]:

    cleaned = []

    seen = set()

    for requirement in requirements:

        if not requirement:
            continue

        key = normalize(requirement)

        if key in seen:
            continue

        seen.add(key)
        cleaned.append(requirement)

    if not cleaned:

        return {
            "score": max_points,
            "max_score": max_points,
            "matched": [],
            "partial": [],
            "missing": [],
            "total": 0,
        }

    points_per_item = (
        max_points / len(cleaned)
    )

    score = 0.0

    matched = []
    partial = []
    missing = []

    for requirement in cleaned:

        evidence = evidence_score(
            candidate_text,
            requirement,
        )

        points = (
            points_per_item
            * evidence
        )

        score += points

        if evidence >= 0.9:

            matched.append(requirement)

        elif evidence > 0:

            partial.append(
                {
                    "requirement": requirement,
                    "evidence": round(
                        evidence,
                        2,
                    ),
                }
            )

        else:

            missing.append(requirement)

    return {
        "score": round(score, 2),
        "max_score": max_points,
        "matched": matched,
        "partial": partial,
        "missing": missing,
        "total": len(cleaned),
    }


# ============================================================
# EXPERIENCE
# ============================================================

def extract_experience_years(
    text: str,
) -> float | None:

    normalized = normalize(text)

    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+of\s+(?:professional\s+)?experience",
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+(?:of\s+)?experience",
        r"experience\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*\+?\s*years?",
        r"(\d+(?:\.\d+)?)\s*\+?\s*yrs?\s+(?:of\s+)?experience",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            normalized,
        )

        if match:

            return float(
                match.group(1)
            )

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*years?",
        normalized,
    )

    if match:

        try:

            value = float(
                match.group(1)
            )

            if value <= 50:
                return value

        except ValueError:
            pass

    return None


def score_experience(
    candidate_text: str,
    requirement: dict[str, Any],
) -> dict[str, Any]:

    minimum = requirement.get("min")
    maximum = requirement.get("max")

    candidate_years = extract_experience_years(
        candidate_text
    )

    if (
        minimum is None
        and maximum is None
    ):

        return {
            "score": EXPERIENCE_POINTS,
            "max_score": EXPERIENCE_POINTS,
            "years": candidate_years,
            "status": "No requirement",
        }

    if candidate_years is None:

        return {
            "score": 0.0,
            "max_score": EXPERIENCE_POINTS,
            "years": None,
            "status": "Experience not detected",
        }

    if minimum is not None:

        if candidate_years >= minimum:

            return {
                "score": EXPERIENCE_POINTS,
                "max_score": EXPERIENCE_POINTS,
                "years": candidate_years,
                "status": "Meets minimum",
            }

        ratio = (
            candidate_years / minimum
            if minimum > 0
            else 0
        )

        return {
            "score": round(
                EXPERIENCE_POINTS
                * min(
                    1,
                    max(
                        0,
                        ratio,
                    ),
                ),
                2,
            ),
            "max_score": EXPERIENCE_POINTS,
            "years": candidate_years,
            "status": "Below minimum",
        }

    if maximum is not None:

        return {
            "score": EXPERIENCE_POINTS,
            "max_score": EXPERIENCE_POINTS,
            "years": candidate_years,
            "status": (
                "Within maximum"
                if candidate_years <= maximum
                else "Above maximum"
            ),
        }

    return {
        "score": 0,
        "max_score": EXPERIENCE_POINTS,
        "years": candidate_years,
        "status": "Unknown",
    }


# ============================================================
# EDUCATION
# ============================================================

def score_education(
    candidate_text: str,
    requirement: dict[str, Any],
) -> dict[str, Any]:

    required = requirement.get(
        "required",
        False,
    )

    required_text = normalize(
        requirement.get(
            "text",
            "",
        )
    )

    if not required or not required_text:

        return {
            "score": EDUCATION_POINTS,
            "max_score": EDUCATION_POINTS,
            "status": "No education requirement",
            "evidence": [],
        }

    candidate = normalize(
        candidate_text
    )

    degree_terms = [
        "bachelor",
        "master",
        "phd",
        "doctorate",
        "bsc",
        "msc",
        "b.s",
        "m.s",
        "associate",
    ]

    has_degree = any(
        re.search(
            rf"\b{re.escape(term)}\b",
            candidate,
        )
        for term in degree_terms
    )

    if not has_degree:

        return {
            "score": 0.0,
            "max_score": EDUCATION_POINTS,
            "status": "Degree not detected",
            "evidence": [],
        }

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
        "finance",
        "accounting",
        "economics",
        "marketing",
        "business",
        "physics",
        "chemistry",
        "biology",
    ]

    evidence = []

    for field in fields:

        if (
            field in required_text
            and field in candidate
        ):
            evidence.append(field)

    if evidence:

        return {
            "score": EDUCATION_POINTS,
            "max_score": EDUCATION_POINTS,
            "status": "Relevant education detected",
            "evidence": evidence,
        }

    return {
        "score": 7.0,
        "max_score": EDUCATION_POINTS,
        "status": "Degree detected; field uncertain",
        "evidence": [],
    }


# ============================================================
# SOFT SKILLS
# ============================================================

def score_soft_skills(
    candidate_text: str,
    skills: list[str],
) -> dict[str, Any]:

    matched = []
    missing = []

    for skill in skills:

        if phrase_match(
            candidate_text,
            skill,
        ):
            matched.append(skill)
        else:
            missing.append(skill)

    return {
        "matched": matched,
        "missing": missing,
        "total": len(skills),
    }


# ============================================================
# CLASSIFICATION
# ============================================================

def classify(
    score: float,
) -> str:

    if score >= 85:
        return "Strong"

    if score >= 70:
        return "Good"

    if score >= 50:
        return "Moderate"

    return "Weak"


# ============================================================
# MAIN
# ============================================================

def score_candidate(
    candidate_text: str,
    candidate_name: str,
    job_requirements: dict[str, Any],
) -> dict[str, Any]:

    if not candidate_text.strip():
        raise ValueError(
            "Candidate text is empty."
        )

    if not job_requirements:
        raise ValueError(
            "Job requirements are empty."
        )

    required = score_requirements(
        candidate_text,
        job_requirements.get(
            "required_skills",
            [],
        ),
        REQUIRED_POINTS,
    )

    preferred = score_requirements(
        candidate_text,
        job_requirements.get(
            "preferred_skills",
            [],
        ),
        PREFERRED_POINTS,
    )

    experience = score_experience(
        candidate_text,
        job_requirements.get(
            "experience",
            {},
        ),
    )

    responsibilities = score_requirements(
        candidate_text,
        job_requirements.get(
            "responsibilities",
            [],
        ),
        RESPONSIBILITY_POINTS,
    )

    education = score_education(
        candidate_text,
        job_requirements.get(
            "education",
            {},
        ),
    )

    soft_skills = score_soft_skills(
        candidate_text,
        job_requirements.get(
            "soft_skills",
            [],
        ),
    )

    total = (
        required["score"]
        + preferred["score"]
        + experience["score"]
        + responsibilities["score"]
        + education["score"]
    )

    total = round(
        max(
            0,
            min(
                100,
                total,
            ),
        ),
        2,
    )

    return {
        "candidate": candidate_name,
        "score": total,
        "fit": classify(total),
        "required_skills": required,
        "preferred_skills": preferred,
        "experience": experience,
        "responsibilities": responsibilities,
        "education": education,
        "soft_skills": soft_skills,
    }