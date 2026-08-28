"""
GenAI Recruitment Assistant.

Run:
    streamlit run app.py

Generative AI:
    Google Gemini

Deterministic scoring:
    Local scoring engine

The application provides recruiter-support analysis.
It does not make final hiring or rejection decisions.
"""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from src.document_parser import (
    extract_text_from_bytes,
    validate_extracted_text,
)
from src.job_parser import (
    parse_job_description,
)
from src.cv_parser import (
    parse_cv,
)
from src.scoring import (
    score_candidate,
)
from src.llm import (
    generate_candidate_analysis,
)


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


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="GenAI Recruitment Assistant",
    page_icon="🤖",
    layout="wide",
)


# ============================================================
# USER-FRIENDLY PARSER STYLING
# ============================================================

st.markdown(
    """
    <style>

        .parser-section-gap {
            height: 0.8rem;
        }

        .parser-large-gap {
            height: 1.2rem;
        }

        .parser-item {
            margin-bottom: 0.18rem;
            line-height: 1.4;
        }

        .parser-responsibility {
            margin-bottom: 0.5rem;
            line-height: 1.45;
        }

        .parser-label {
            font-weight: 600;
            margin-bottom: 0.3rem;
        }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HEADER
# ============================================================

st.title(
    "🤖 GenAI Recruitment Assistant"
)

st.caption(
    "AI-assisted candidate analysis for human recruiters"
)

st.info(
    "This application supports human recruiters. "
    "It does not make final hiring or rejection decisions."
)


# ============================================================
# SESSION STATE
# ============================================================

if "results" not in st.session_state:
    st.session_state.results = []


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def safe_list(value) -> list:
    """
    Return a list only when the supplied value is actually
    a list. Otherwise return an empty list.
    """

    if isinstance(value, list):
        return value

    return []


def get_experience_text(requirements: dict) -> str:
    """
    Convert parsed experience information into
    recruiter-friendly text.
    """

    experience = requirements.get(
        "experience",
        {},
    )

    if not isinstance(
        experience,
        dict,
    ):
        experience = {}

    minimum = experience.get(
        "min"
    )

    maximum = experience.get(
        "max"
    )

    if (
        minimum is not None
        and maximum is not None
    ):
        return f"{minimum}–{maximum} years"

    if minimum is not None:
        return f"{minimum}+ years"

    if maximum is not None:
        return f"Up to {maximum} years"

    return "Not specified"


def get_education_text(requirements: dict) -> str:
    """
    Convert parsed education information into
    recruiter-friendly text.
    """

    education = requirements.get(
        "education",
        {},
    )

    if not isinstance(
        education,
        dict,
    ):
        education = {}

    education_text = education.get(
        "text"
    )

    education_required = education.get(
        "required",
        False,
    )

    if education_text:
        return str(
            education_text
        )

    if education_required:
        return "Required"

    return "Not specified"


def clean_ai_response(
    response,
) -> str:
    """
    Clean Gemini's Markdown response for recruiter display.

    Gemini is instructed to return Markdown rather than JSON.
    This function only removes accidental Markdown code fences.
    """

    if response is None:
        return ""

    response = str(
        response
    ).strip()

    # --------------------------------------------------------
    # Remove accidental Markdown code fences
    # --------------------------------------------------------

    if response.startswith(
        "```"
    ):

        lines = response.splitlines()

        if lines:
            lines = lines[1:]

        if (
            lines
            and lines[-1].strip() == "```"
        ):
            lines = lines[:-1]

        response = "\n".join(
            lines
        ).strip()

    return response


# ============================================================
# USER-FRIENDLY PARSED JOB REQUIREMENTS
# ============================================================

def display_parsed_job_requirements(
    requirements: dict,
) -> None:
    """
    Display parsed job requirements in a clear,
    recruiter-friendly format.

    This only changes the visual presentation of
    parsed requirements. It does not change the
    underlying parser or scoring logic.
    """

    if not isinstance(
        requirements,
        dict,
    ):

        st.warning(
            "Parsed job requirements are not available."
        )

        return

    # ========================================================
    # BASIC INFORMATION
    # ========================================================

    job_title = requirements.get(
        "job_title",
        "Job Title Not Specified",
    )

    company = requirements.get(
        "company",
        "Company Not Specified",
    )

    experience_text = get_experience_text(
        requirements
    )

    # ========================================================
    # REQUIREMENT LISTS
    # ========================================================

    required_skills = safe_list(
        requirements.get(
            "required_skills",
            [],
        )
    )

    preferred_skills = safe_list(
        requirements.get(
            "preferred_skills",
            [],
        )
    )

    soft_skills = safe_list(
        requirements.get(
            "soft_skills",
            [],
        )
    )

    responsibilities = safe_list(
        requirements.get(
            "responsibilities",
            [],
        )
    )

    # ========================================================
    # JOB SUMMARY
    # ========================================================

    st.markdown(
        f"### {job_title}"
    )

    st.caption(
        f"🏢 {company}  •  "
        f"💼 Experience: {experience_text}"
    )

    st.markdown(
        '<div class="parser-section-gap"></div>',
        unsafe_allow_html=True,
    )

    # ========================================================
    # REQUIRED + PREFERRED SKILLS
    # ========================================================

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            "**🔴 Required Skills**"
        )

        if required_skills:

            for skill in required_skills:

                st.markdown(
                    f'<div class="parser-item">• {skill}</div>',
                    unsafe_allow_html=True,
                )

        else:

            st.caption(
                "None specified."
            )

    with col2:

        st.markdown(
            "**🟡 Preferred Skills**"
        )

        if preferred_skills:

            for skill in preferred_skills:

                st.markdown(
                    f'<div class="parser-item">• {skill}</div>',
                    unsafe_allow_html=True,
                )

        else:

            st.caption(
                "None specified."
            )

    # ========================================================
    # GAP BETWEEN PREFERRED SKILLS AND EDUCATION
    # ========================================================

    st.markdown(
        '<div class="parser-section-gap"></div>',
        unsafe_allow_html=True,
    )

    # ========================================================
    # SOFT SKILLS + EDUCATION
    # ========================================================

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            "**🤝 Soft Skills**"
        )

        if soft_skills:

            for skill in soft_skills:

                st.markdown(
                    f'<div class="parser-item">• {skill}</div>',
                    unsafe_allow_html=True,
                )

        else:

            st.caption(
                "None specified."
            )

    with col2:

        st.markdown(
            "**🎓 Education**"
        )

        education_text = get_education_text(
            requirements
        )

        if education_text != "Not specified":

            st.write(
                education_text
            )

        else:

            st.caption(
                "Not specified."
            )

    # ========================================================
    # GAP BETWEEN SOFT SKILLS AND RESPONSIBILITIES
    # ========================================================

    st.markdown(
        '<div class="parser-large-gap"></div>',
        unsafe_allow_html=True,
    )

    # ========================================================
    # RESPONSIBILITIES
    # ========================================================

    st.markdown(
        "**📝 Key Responsibilities**"
    )

    if responsibilities:

        for index, responsibility in enumerate(
            responsibilities,
            start=1,
        ):

            if isinstance(
                responsibility,
                dict,
            ):

                text = responsibility.get(
                    "requirement",
                    responsibility.get(
                        "text",
                        str(responsibility),
                    ),
                )

            else:

                text = str(
                    responsibility
                )

            st.markdown(
                f'<div class="parser-responsibility">'
                f'{index}. {text}'
                f'</div>',
                unsafe_allow_html=True,
            )

    else:

        st.caption(
            "None specified."
        )

    # ========================================================
    # ADDITIONAL PARSED FIELDS
    # ========================================================

    known_fields = {
        "job_title",
        "company",
        "experience",
        "required_skills",
        "preferred_skills",
        "soft_skills",
        "education",
        "responsibilities",
    }

    additional_fields = {
        key: value
        for key, value in requirements.items()
        if key not in known_fields
    }

    if additional_fields:

        st.markdown(
            '<div class="parser-section-gap"></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            "**📌 Additional Requirements**"
        )

        for key, value in additional_fields.items():

            display_name = (
                str(key)
                .replace(
                    "_",
                    " ",
                )
                .title()
            )

            if isinstance(
                value,
                list,
            ):

                st.write(
                    f"**{display_name}:**"
                )

                for item in value:

                    st.markdown(
                        f'<div class="parser-item">• {item}</div>',
                        unsafe_allow_html=True,
                    )

            elif isinstance(
                value,
                dict,
            ):

                st.write(
                    f"**{display_name}:**"
                )

                for sub_key, sub_value in value.items():

                    sub_name = (
                        str(sub_key)
                        .replace(
                            "_",
                            " ",
                        )
                        .title()
                    )

                    st.write(
                        f"• {sub_name}: {sub_value}"
                    )

            else:

                st.write(
                    f"**{display_name}:** {value}"
                )


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header(
        "Configuration"
    )

    st.write(
        "LLM Provider"
    )

    st.code(
        "Google Gemini"
    )

    st.write(
        "LLM Model"
    )

    st.code(
        MODEL_NAME
    )

    st.divider()

    st.write(
        "Supported CV formats:"
    )

    st.write(
        "PDF • DOCX • TXT • MD"
    )

    st.divider()

    st.caption(
        "The numerical candidate score is calculated "
        "by the deterministic scoring engine."
    )

    st.caption(
        "Gemini provides qualitative recruitment analysis "
        "using the CV, job description, and matching evidence."
    )


# ============================================================
# 1. JOB DESCRIPTION
# ============================================================

st.header(
    "1. Job Description"
)

job_file = st.file_uploader(
    "Upload Job Description",
    type=[
        "txt",
        "md",
        "pdf",
        "docx",
    ],
    key="job_file",
)

job_text_input = st.text_area(
    "Or paste the Job Description",
    height=220,
    placeholder=(
        "Paste the job description here..."
    ),
)

job_description = ""


# ============================================================
# READ JOB DESCRIPTION
# ============================================================

if job_file is not None:

    try:

        job_data = job_file.read()

        job_description = extract_text_from_bytes(
            job_data,
            job_file.name,
        )

        job_description = validate_extracted_text(
            job_description,
            job_file.name,
        )

    except Exception as exc:

        st.error(
            f"Unable to read job description: {exc}"
        )

elif job_text_input.strip():

    job_description = (
        job_text_input.strip()
    )


# ============================================================
# DISPLAY JOB DESCRIPTION
# ============================================================

if job_description:

    st.success(
        "Job description loaded."
    )

    with st.expander(
        "View Job Description"
    ):

        st.text(
            job_description
        )


# ============================================================
# PARSE JOB DESCRIPTION
# ============================================================

job_requirements = None

if job_description:

    try:

        job_requirements = parse_job_description(
            job_description
        )

    except Exception as exc:

        st.error(
            f"Unable to parse job description: {exc}"
        )


# ============================================================
# DISPLAY PARSED REQUIREMENTS
# ============================================================

if job_requirements:

    st.subheader(
        "Detected Job Requirements"
    )

    # ========================================================
    # SUMMARY VALUES
    # ========================================================

    experience = job_requirements.get(
        "experience",
        {},
    )

    if not isinstance(
        experience,
        dict,
    ):
        experience = {}

    required_skills = safe_list(
        job_requirements.get(
            "required_skills",
            [],
        )
    )

    preferred_skills = safe_list(
        job_requirements.get(
            "preferred_skills",
            [],
        )
    )

    responsibilities = safe_list(
        job_requirements.get(
            "responsibilities",
            [],
        )
    )

    # ========================================================
    # SUMMARY METRICS
    # ========================================================

    summary_col1, summary_col2, summary_col3, summary_col4 = (
        st.columns(4)
    )

    with summary_col1:

        st.metric(
            "Required Skills",
            len(required_skills),
        )

    with summary_col2:

        st.metric(
            "Preferred Skills",
            len(preferred_skills),
        )

    with summary_col3:

        st.metric(
            "Responsibilities",
            len(responsibilities),
        )

    with summary_col4:

        minimum = experience.get(
            "min"
        )

        if minimum is not None:

            st.metric(
                "Min. Experience",
                f"{minimum} yrs",
            )

        else:

            st.metric(
                "Min. Experience",
                "Not specified",
            )

    # ========================================================
    # USER-FRIENDLY PARSED REQUIREMENTS
    # ========================================================

    with st.expander(
        "View Parsed Requirements"
    ):

        display_parsed_job_requirements(
            job_requirements
        )


# ============================================================
# 2. UPLOAD CANDIDATE CVS
# ============================================================

st.header(
    "2. Upload Candidate CVs"
)

cv_files = st.file_uploader(
    "Upload one or more CVs",
    type=[
        "pdf",
        "docx",
        "txt",
        "md",
    ],
    accept_multiple_files=True,
)


# ============================================================
# ANALYZE BUTTON
# ============================================================

analyze_button = st.button(
    "🚀 Analyze Candidates with GenAI",
    type="primary",
    use_container_width=True,
)


# ============================================================
# ANALYSIS
# ============================================================

if analyze_button:

    # ========================================================
    # VALIDATE JOB DESCRIPTION
    # ========================================================

    if not job_description:

        st.error(
            "Please provide a job description."
        )

        st.stop()

    # ========================================================
    # VALIDATE JOB REQUIREMENTS
    # ========================================================

    if not job_requirements:

        st.error(
            "Job requirements could not be parsed."
        )

        st.stop()

    # ========================================================
    # VALIDATE CV FILES
    # ========================================================

    if not cv_files:

        st.error(
            "Please upload at least one CV."
        )

        st.stop()

    # ========================================================
    # RESET RESULTS
    # ========================================================

    results = []

    progress = st.progress(
        0
    )

    status = st.empty()

    total_files = len(
        cv_files
    )

    # ========================================================
    # PROCESS EACH CV
    # ========================================================

    for index, cv_file in enumerate(
        cv_files
    ):

        status.write(
            f"Processing {cv_file.name}..."
        )

        try:

            # =================================================
            # 1. EXTRACT CV TEXT
            # =================================================

            data = cv_file.read()

            cv_text = extract_text_from_bytes(
                data,
                cv_file.name,
            )

            cv_text = validate_extracted_text(
                cv_text,
                cv_file.name,
            )

            # =================================================
            # 2. PARSE CV
            # =================================================

            parsed_cv = parse_cv(
                cv_text,
                cv_file.name,
            )

            candidate_name = parsed_cv.get(
                "name",
                "Unknown Candidate",
            )

            # -------------------------------------------------
            # Fallback when no real name is found
            # -------------------------------------------------

            if (
                not candidate_name
                or candidate_name.strip().lower()
                == "unknown candidate"
            ):

                candidate_name = (
                    f"Candidate {index + 1:02d}"
                )

            # =================================================
            # 3. DETERMINISTIC SCORE
            # =================================================

            score = score_candidate(
                candidate_text=cv_text,
                candidate_name=candidate_name,
                job_requirements=job_requirements,
            )

            # -------------------------------------------------
            # Validate scoring result
            # -------------------------------------------------

            if not isinstance(
                score,
                dict,
            ):

                raise ValueError(
                    "Scoring engine did not return a dictionary."
                )

            if "score" not in score:

                raise ValueError(
                    "Scoring engine result does not contain 'score'."
                )

            # =================================================
            # 4. ADD CV INFORMATION
            # =================================================

            score["filename"] = (
                cv_file.name
            )

            score["candidate"] = (
                candidate_name
            )

            score["email"] = (
                parsed_cv.get(
                    "email",
                    "",
                )
            )

            score["phone"] = (
                parsed_cv.get(
                    "phone",
                    "",
                )
            )

            score["skills"] = (
                parsed_cv.get(
                    "skills",
                    [],
                )
            )

            score["cv_text"] = (
                cv_text
            )

            # =================================================
            # 5. GEMINI ANALYSIS
            # =================================================

            with st.spinner(
                f"Analyzing {candidate_name}..."
            ):

                try:

                    ai_analysis = (
                        generate_candidate_analysis(
                            job_description=job_description,
                            candidate_cv=cv_text,
                            scoring_result=score,
                        )
                    )

                    ai_analysis = (
                        clean_ai_response(
                            ai_analysis
                        )
                    )

                except Exception as ai_exc:

                    ai_analysis = (
                        "AI analysis could not be generated.\n\n"
                        f"Reason: {ai_exc}"
                    )

            score["ai_analysis"] = (
                ai_analysis
            )

            # =================================================
            # ADD RESULT
            # =================================================

            results.append(
                score
            )

        except Exception as exc:

            st.error(
                f"Error processing {cv_file.name}: {exc}"
            )

        # =====================================================
        # UPDATE PROGRESS
        # =====================================================

        progress.progress(
            (index + 1) / total_files
        )

    # ========================================================
    # SORT RESULTS BY SCORE
    # ========================================================

    results.sort(
        key=lambda x: float(
            x.get(
                "score",
                0,
            )
        ),
        reverse=True,
    )

    # ========================================================
    # ASSIGN RANK
    # ========================================================

    for rank, result in enumerate(
        results,
        start=1,
    ):

        result["rank"] = rank

    # ========================================================
    # SAVE RESULTS
    # ========================================================

    st.session_state.results = (
        results
    )

    if results:

        status.success(
            "Candidate analysis completed."
        )

    else:

        status.error(
            "No candidates could be processed."
        )


# ============================================================
# RESULTS
# ============================================================

results = (
    st.session_state.results
)


if results:

    # ========================================================
    # 3. CANDIDATE RANKING
    # ========================================================

    st.header(
        "3. Candidate Ranking"
    )

    # ========================================================
    # SUMMARY METRICS
    # ========================================================

    top_score = max(
        float(
            result.get(
                "score",
                0,
            )
        )
        for result in results
    )

    average_score = (
        sum(
            float(
                result.get(
                    "score",
                    0,
                )
            )
            for result in results
        )
        / len(results)
    )

    strong_count = sum(
        1
        for result in results
        if result.get(
            "fit",
            "",
        )
        in {
            "Strong",
            "Good",
        }
    )

    col1, col2, col3, col4 = (
        st.columns(4)
    )

    # --------------------------------------------------------
    # TOP SCORE
    # --------------------------------------------------------

    with col1:

        st.metric(
            "Top Score",
            f"{top_score:.1f}/100",
        )

    # --------------------------------------------------------
    # CANDIDATES
    # --------------------------------------------------------

    with col2:

        st.metric(
            "Candidates",
            len(results),
        )

    # --------------------------------------------------------
    # AVERAGE SCORE
    # --------------------------------------------------------

    with col3:

        st.metric(
            "Average Score",
            f"{average_score:.1f}/100",
        )

    # --------------------------------------------------------
    # STRONG MATCHES
    # --------------------------------------------------------

    with col4:

        st.metric(
            "Strong Matches",
            strong_count,
        )

    st.divider()

    # ========================================================
    # CANDIDATE OVERVIEW TABLE
    # ========================================================

    st.subheader(
        "Candidate Overview"
    )

    ranking_data = []

    for result in results:

        # ----------------------------------------------------
        # REQUIRED SKILLS
        # ----------------------------------------------------

        required = result.get(
            "required_skills",
            {},
        )

        if not isinstance(
            required,
            dict,
        ):
            required = {}

        matched = required.get(
            "matched",
            [],
        )

        missing = required.get(
            "missing",
            [],
        )

        total = required.get(
            "total",
            len(matched) + len(missing),
        )

        # ----------------------------------------------------
        # EXPERIENCE
        # ----------------------------------------------------

        experience = result.get(
            "experience",
            {},
        )

        if not isinstance(
            experience,
            dict,
        ):
            experience = {}

        experience_status = experience.get(
            "status",
            "Not specified",
        )

        # ----------------------------------------------------
        # TABLE ROW
        # ----------------------------------------------------

        ranking_data.append(
            {
                "Rank": result.get(
                    "rank",
                    "",
                ),

                "Candidate": result.get(
                    "candidate",
                    "Unknown Candidate",
                ),

                "Match Score": (
                    f"{float(result.get('score', 0)):.1f}/100"
                ),

                "Match": result.get(
                    "fit",
                    "",
                ),

                "Required Skills": (
                    f"{len(matched)}/{total}"
                ),

                "Experience": (
                    experience_status
                ),
            }
        )

    ranking_df = pd.DataFrame(
        ranking_data
    )

    st.dataframe(
        ranking_df,
        use_container_width=True,
        hide_index=True,
    )

    # ========================================================
    # CSV DOWNLOAD
    # ========================================================

    csv_data = ranking_df.to_csv(
        index=False
    ).encode(
        "utf-8"
    )

    st.download_button(
        label="⬇️ Download Candidate Ranking CSV",
        data=csv_data,
        file_name="candidate_ranking.csv",
        mime="text/csv",
    )

    st.caption(
        "The CSV contains the candidate overview shown above. "
        "It does not contain full CV text or AI analysis."
    )

    st.divider()

    # ========================================================
    # 4. CANDIDATE DETAILS
    # ========================================================

    st.header(
        "4. Candidate Details"
    )

    for result in results:

        candidate_name = result.get(
            "candidate",
            "Unknown Candidate",
        )

        candidate_score = float(
            result.get(
                "score",
                0,
            )
        )

        candidate_fit = result.get(
            "fit",
            "Not specified",
        )

        candidate_rank = result.get(
            "rank",
            "",
        )

        # ====================================================
        # CANDIDATE EXPANDER
        # ====================================================

        with st.expander(
            f"#{candidate_rank}  •  "
            f"{candidate_name}  •  "
            f"{candidate_score:.1f}/100  •  "
            f"{candidate_fit}",
            expanded=(
                candidate_rank == 1
            ),
        ):

            # =================================================
            # CANDIDATE INFORMATION
            # =================================================

            col1, col2, col3 = (
                st.columns(3)
            )

            # -------------------------------------------------
            # CANDIDATE
            # -------------------------------------------------

            with col1:

                st.caption(
                    "CANDIDATE"
                )

                st.markdown(
                    f"### {candidate_name}"
                )

                if result.get(
                    "email"
                ):

                    st.write(
                        f"📧 {result['email']}"
                    )

                if result.get(
                    "phone"
                ):

                    st.write(
                        f"📞 {result['phone']}"
                    )

            # -------------------------------------------------
            # MATCH SCORE
            # -------------------------------------------------

            with col2:

                st.caption(
                    "MATCH SCORE"
                )

                st.metric(
                    "Score",
                    f"{candidate_score:.1f}/100",
                )

                st.write(
                    f"**Match:** {candidate_fit}"
                )

            # -------------------------------------------------
            # EXPERIENCE
            # -------------------------------------------------

            with col3:

                st.caption(
                    "EXPERIENCE"
                )

                experience = result.get(
                    "experience",
                    {},
                )

                if isinstance(
                    experience,
                    dict,
                ):

                    st.write(
                        experience.get(
                            "status",
                            "Not specified",
                        )
                    )

                else:

                    st.write(
                        str(experience)
                    )

            st.divider()

            # =================================================
            # REQUIREMENT MATCH
            # =================================================

            st.subheader(
                "Requirement Match"
            )

            st.caption(
                "Skills and experience identified from the CV "
                "and compared with the job requirements."
            )

            required = result.get(
                "required_skills",
                {},
            )

            preferred = result.get(
                "preferred_skills",
                {},
            )

            if not isinstance(
                required,
                dict,
            ):
                required = {}

            if not isinstance(
                preferred,
                dict,
            ):
                preferred = {}

            col1, col2 = (
                st.columns(2)
            )

            # =================================================
            # REQUIRED SKILLS
            # =================================================

            with col1:

                st.write(
                    "**Required Skills**"
                )

                required_matched = (
                    required.get(
                        "matched",
                        [],
                    )
                )

                required_missing = (
                    required.get(
                        "missing",
                        [],
                    )
                )

                required_total = (
                    required.get(
                        "total",
                        len(required_matched)
                        + len(required_missing),
                    )
                )

                st.write(
                    f"Matched: "
                    f"{len(required_matched)}/"
                    f"{required_total}"
                )

                # ---------------------------------------------
                # MATCHED
                # ---------------------------------------------

                for skill in required_matched:

                    st.success(
                        f"✓ {skill}"
                    )

                # ---------------------------------------------
                # MISSING
                # ---------------------------------------------

                for skill in required_missing:

                    st.error(
                        f"✗ {skill}"
                    )

            # =================================================
            # PREFERRED SKILLS
            # =================================================

            with col2:

                st.write(
                    "**Preferred Skills**"
                )

                preferred_matched = (
                    preferred.get(
                        "matched",
                        [],
                    )
                )

                preferred_missing = (
                    preferred.get(
                        "missing",
                        [],
                    )
                )

                preferred_total = (
                    preferred.get(
                        "total",
                        len(preferred_matched)
                        + len(preferred_missing),
                    )
                )

                st.write(
                    f"Matched: "
                    f"{len(preferred_matched)}/"
                    f"{preferred_total}"
                )

                # ---------------------------------------------
                # MATCHED
                # ---------------------------------------------

                for skill in preferred_matched:

                    st.success(
                        f"✓ {skill}"
                    )

                # ---------------------------------------------
                # MISSING
                # ---------------------------------------------

                for skill in preferred_missing:

                    st.warning(
                        f"• {skill}"
                    )

            # =================================================
            # GEMINI ANALYSIS
            # =================================================

            st.divider()

            st.subheader(
                "Recruiter Analysis"
            )

            st.caption(
                "AI-assisted analysis based on the job requirements, "
                "candidate CV, and requirement matching evidence."
            )

            ai_text = result.get(
                "ai_analysis",
                "",
            )

            if ai_text:

                st.markdown(
                    ai_text
                )

            else:

                st.warning(
                    "No AI analysis was returned."
                )

            # =================================================
            # ORIGINAL CV
            # =================================================

            with st.expander(
                "View Original CV Text"
            ):

                st.text(
                    result.get(
                        "cv_text",
                        "",
                    )
                )

else:

    # ========================================================
    # EMPTY STATE
    # ========================================================

    st.info(
        "Upload a job description and candidate CVs, "
        "then click 'Analyze Candidates with GenAI'."
    )