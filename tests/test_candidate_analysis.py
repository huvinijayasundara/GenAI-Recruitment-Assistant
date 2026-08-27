from src.pdf_reader import extract_text_from_pdf
from src.llm import ask_llm


def main():

    # ---------------------------------------------------------
    # 1. Select candidate CV
    # ---------------------------------------------------------
    cv_path = "data/cvs/candidate_01.pdf"

    # ---------------------------------------------------------
    # 2. Select job description
    # ---------------------------------------------------------
    job_description_path = (
        "data/job_descriptions/data_analyst.txt"
    )

    # ---------------------------------------------------------
    # 3. Extract CV text
    # ---------------------------------------------------------
    cv_text = extract_text_from_pdf(cv_path)

    if not cv_text:
        print("ERROR: No text could be extracted from the CV.")
        return

    # ---------------------------------------------------------
    # 4. Read job description
    # ---------------------------------------------------------
    with open(
        job_description_path,
        "r",
        encoding="utf-8"
    ) as file:
        job_description = file.read()

    # ---------------------------------------------------------
    # 5. Build GenAI prompt
    # ---------------------------------------------------------
    prompt = f"""
You are an AI Recruitment Assistant.

Your task is to analyze a candidate CV against a job description.

IMPORTANT RULES:

1. Use ONLY information explicitly provided in the CV.
2. Do NOT invent skills, qualifications, experience, or education.
3. Do NOT make a final hiring or rejection decision.
4. Clearly distinguish between evidence from the CV and your interpretation.
5. Provide an explanation that can be reviewed by a human recruiter.
6. Do not consider personal characteristics such as age, gender,
   race, religion, nationality, marital status, or other protected
   characteristics.
7. Focus only on job-related qualifications.

JOB DESCRIPTION
================

{job_description}


CANDIDATE CV
============

{cv_text}


Analyze the candidate using the following structure:

CANDIDATE SUMMARY
Give a short summary of the candidate's relevant background.

EDUCATION
List relevant education mentioned in the CV.

RELEVANT EXPERIENCE
Summarize experience relevant to the job.

MATCHING TECHNICAL SKILLS
List technical skills from the CV that match the job description.

MISSING OR WEAK TECHNICAL SKILLS
List important job requirements that are not clearly demonstrated
in the CV.

MATCHING SOFT SKILLS
List relevant soft skills demonstrated in the CV.

KEY STRENGTHS
Give the candidate's strongest job-related qualifications.

SKILL GAPS
Identify areas where the candidate may need development.

OVERALL JOB FIT
Choose one:
Strong
Moderate
Limited

JOB FIT EXPLANATION
Explain why you selected the above category using evidence from
the CV and job description.

RECRUITER QUESTIONS
Provide 3 useful questions that a human recruiter could ask
during an interview.

Keep the response concise, factual, and evidence-based.
"""

    # ---------------------------------------------------------
    # 6. Display extraction information
    # ---------------------------------------------------------
    print("\n" + "=" * 70)
    print("GENAI RECRUITMENT ASSISTANT")
    print("=" * 70)

    print(f"\nCandidate: {cv_path}")
    print(f"Job: {job_description_path}")
    print(f"CV characters extracted: {len(cv_text)}")

    print("\nSending CV and job description to Qwen3...")
    print("Please wait. Local LLM inference may take some time.")

    # ---------------------------------------------------------
    # 7. Send prompt to Qwen3
    # ---------------------------------------------------------
    result = ask_llm(prompt)

    # ---------------------------------------------------------
    # 8. Display result
    # ---------------------------------------------------------
    print("\n" + "=" * 70)
    print("CANDIDATE ANALYSIS")
    print("=" * 70)

    print(result)

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
