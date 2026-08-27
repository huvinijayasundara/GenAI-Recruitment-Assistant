from pathlib import Path

from src.pdf_reader import extract_text_from_pdf
from src.llm import ask_llm


CV_DIR = Path("data/cvs")
JOB_FILE = Path("data/job_descriptions/data_analyst.txt")


def analyze_candidate(cv_path, job_description):
    cv_text = extract_text_from_pdf(cv_path)

    prompt = f"""
You are an AI recruitment assistant.

Analyze the candidate CV against the job description.

JOB DESCRIPTION:
{job_description}

CANDIDATE CV:
{cv_text}

Provide the following:

1. Candidate summary
2. Matching technical skills
3. Missing technical skills
4. Matching experience
5. Key strengths
6. Skill gaps
7. Overall job fit: Strong, Moderate, or Weak
8. Three recruiter interview questions

Keep the answer concise and evidence-based.
Do not invent information that is not present in the CV.
"""

    return ask_llm(prompt)


def main():
    job_description = JOB_FILE.read_text(encoding="utf-8")

    cv_files = sorted(CV_DIR.glob("*.pdf"))

    print("=" * 70)
    print("GENAI RECRUITMENT ASSISTANT - ALL CANDIDATES")
    print("=" * 70)

    print(f"Found {len(cv_files)} CVs.")

    for index, cv_path in enumerate(cv_files, start=1):
        print("\n" + "=" * 70)
        print(f"CANDIDATE {index}: {cv_path.name}")
        print("=" * 70)

        try:
            result = analyze_candidate(cv_path, job_description)
            print(result)

        except Exception as e:
            print(f"ERROR processing {cv_path.name}: {e}")


if __name__ == "__main__":
    main()
