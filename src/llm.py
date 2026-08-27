"""
Generative AI candidate analysis.

Uses Google Gemini API.

The prompt is stored externally in:

    prompts/candidate_analysis.txt
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai


# ============================================================
# ENVIRONMENT
# ============================================================

load_dotenv()


# ============================================================
# CONFIGURATION
# ============================================================

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.6-flash",
)

PROMPT_FILE = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "candidate_analysis.txt"
)


# ============================================================
# CLIENT
# ============================================================

def get_gemini_client() -> genai.Client:
    """
    Create and return the Gemini API client.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not configured. "
            "Create a .env file and add:\n\n"
            "GEMINI_API_KEY=your_api_key_here"
        )

    return genai.Client(
        api_key=api_key
    )


# ============================================================
# PROMPT
# ============================================================

def load_prompt() -> str:
    """
    Load the recruitment analysis prompt.
    """

    if not PROMPT_FILE.exists():

        raise FileNotFoundError(
            f"Prompt file not found: {PROMPT_FILE}"
        )

    return PROMPT_FILE.read_text(
        encoding="utf-8"
    )


# ============================================================
# PROMPT BUILDING
# ============================================================

def build_analysis_prompt(
    job_description: str,
    candidate_cv: str,
    scoring_result: dict[str, Any],
) -> str:
    """
    Build the final Gemini prompt.
    """

    prompt_template = load_prompt()

    required_skills = scoring_result.get(
        "required_skills",
        {},
    )

    preferred_skills = scoring_result.get(
        "preferred_skills",
        {},
    )

    prompt = prompt_template.format(

        job_description=job_description,

        candidate_cv=candidate_cv,

        score=scoring_result.get(
            "score",
            0,
        ),

        fit=scoring_result.get(
            "fit",
            "Unknown",
        ),

        required_matched=", ".join(
            required_skills.get(
                "matched",
                [],
            )
        ) or "None",

        required_missing=", ".join(
            required_skills.get(
                "missing",
                [],
            )
        ) or "None",

        preferred_matched=", ".join(
            preferred_skills.get(
                "matched",
                [],
            )
        ) or "None",

        preferred_missing=", ".join(
            preferred_skills.get(
                "missing",
                [],
            )
        ) or "None",

        experience=str(
            scoring_result.get(
                "experience",
                {},
            )
        ),

        education=str(
            scoring_result.get(
                "education",
                {},
            )
        ),

        responsibilities=str(
            scoring_result.get(
                "responsibilities",
                {},
            )
        ),
    )

    return prompt


# ============================================================
# GEMINI ANALYSIS
# ============================================================

def generate_candidate_analysis(
    job_description: str,
    candidate_cv: str,
    scoring_result: dict[str, Any],
) -> str:
    """
    Generate candidate analysis using Gemini.

    The deterministic scoring engine remains
    responsible for the numerical score.

    Gemini is responsible for:
        - explanation
        - strengths
        - weaknesses
        - recommendation
        - qualitative analysis
    """

    prompt = build_analysis_prompt(
        job_description=job_description,
        candidate_cv=candidate_cv,
        scoring_result=scoring_result,
    )

    try:

        client = get_gemini_client()

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

    except Exception as exc:

        raise RuntimeError(
            "Unable to connect to Gemini API. "
            "Check GEMINI_API_KEY, internet connection, "
            "API availability, and model name."
        ) from exc

    text = getattr(
        response,
        "text",
        None,
    )

    if not text:
        raise RuntimeError(
            "Gemini returned an empty response."
        )

    return text.strip()