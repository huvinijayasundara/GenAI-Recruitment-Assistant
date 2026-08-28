# 🤖 GenAI Recruitment Assistant

An AI-assisted recruitment application that helps human recruiters analyze and compare candidate CVs against a selected job description.

The application combines **deterministic candidate scoring** with **Generative AI analysis using Google Gemini**. The deterministic scoring engine calculates the candidate match score, while Gemini provides a concise qualitative analysis of the candidate's strengths, skill gaps, experience, and overall match.

> **Important:** This application is a recruiter-support tool. It does not make final hiring or rejection decisions. Final decisions remain with a human recruiter.

---

## 🚀 Features

- Upload a job description in PDF, DOCX, TXT, or Markdown format.

- Paste a job description directly into the application.

- Automatically parse job requirements.

- Detect required skills, preferred skills, soft skills, education, experience, and responsibilities.

- Upload multiple candidate CVs.

- Support PDF, DOCX, TXT, and Markdown CV files.

- Extract candidate information from CVs.

- Deterministically score candidates against job requirements.

- Rank candidates based on their deterministic match score.

- Generate recruiter-support analysis using Google Gemini.

- Display matched and missing required skills.

- Display matched and missing preferred skills.

- Show candidate experience assessment.

- View the original extracted CV text.

- Download the candidate ranking as a CSV file.

- Provide a recruiter-friendly Streamlit interface.

---

## 🧠 System Architecture

The application follows this processing pipeline:

```plaintext
Job Description
       │
       ▼
Job Description Parser
       │
       ▼
Structured Job Requirements
       │
       │
Candidate CVs ──► Document Parser
                       │
                       ▼
                  CV Parser
                       │
                       ▼
               Candidate Information
                       │
                       ▼
              Deterministic Scoring
                       │
                       ▼
                Match Score
                       │
                       ▼
               Candidate Ranking
                       │
                       ▼
              Gemini AI Analysis
                       │
                       ▼
             Recruiter-Support View
```

The numerical candidate score is calculated independently by the deterministic scoring engine.

Gemini receives the job description, candidate CV, and deterministic matching evidence and generates the qualitative recruiter analysis.

---

## 📁 Project Structure

The project currently contains the following structure:

```plaintext
GenAI-Recruitment-Assistant/
│
├── data/
│
├── prompts/
│   └── candidate_analysis.txt
│
├── report/
│
├── screenshots/
│
├── src/
│   ├── __pycache__/
│   ├── __init__.py
│   ├── create_cvs.py
│   ├── cv_parser.py
│   ├── document_parser.py
│   ├── job_parser.py
│   ├── llm.py
│   ├── main.py
│   ├── pdf_reader.py
│   ├── ranker.py
│   └── scoring.py
│
├── venv/
│
├── .env
├── .gitignore
├── app.py
├── README.md
├── requirements.txt
└── test_gemini.py
```

### Main Components

#### `app.py`

The main Streamlit application.

It provides:

- Job description upload and input.

- Candidate CV upload.

- Job requirement display.

- Candidate ranking.

- Match score display.

- Requirement matching.

- Gemini recruiter analysis.

- Original CV text display.

- CSV ranking download.

#### `src/cv_parser.py`

Parses candidate CV text and extracts information such as:

- Candidate name.

- Candidate number.

- Email.

- Phone.

- Skills.

- CV sections.

- Complete CV text.

#### `src/document_parser.py`

Handles document text extraction and validation for supported CV and job-description file formats.

#### `src/job_parser.py`

Parses a job description into structured requirements such as:

- Job title.

- Company.

- Required skills.

- Preferred skills.

- Soft skills.

- Experience requirements.

- Education requirements.

- Responsibilities.

#### `src/scoring.py`

The deterministic scoring engine.

It evaluates candidates against the structured job requirements and produces matching evidence including:

- Overall score.

- Fit classification.

- Required skills matched.

- Required skills missing.

- Preferred skills matched.

- Preferred skills missing.

- Experience assessment.

- Education assessment.

- Responsibilities assessment.

The scoring engine is responsible for the numerical score and does not depend on Gemini to calculate it.

#### `src/llm.py`

Handles communication with the Google Gemini API.

It:

1.  Loads the recruitment analysis prompt.

2.  Combines the job description, candidate CV, and deterministic scoring evidence.

3.  Sends the prompt to Gemini.

4.  Returns the generated recruiter-support analysis.

#### `src/ranker.py`

Provides the candidate ranking pipeline.

The processing flow is:

```plaintext
CV
↓
Document Extraction
↓
CV Parsing
↓
Deterministic Scoring
↓
Optional Gemini Analysis
↓
Candidate Ranking
```

#### `src/main.py`

Contains the project's Python application/module functionality located under the `src` directory.

#### `src/pdf_reader.py`

Provides PDF-related functionality used by the project.

#### `src/create_cvs.py`

Provides functionality for creating or preparing CV-related files used by the project.

#### `src/__init__.py`

Marks `src` as a Python package.

#### `prompts/candidate_analysis.txt`

Contains the prompt used to instruct Gemini to generate the recruiter-support candidate analysis.

#### `data/`

Contains project data, including candidate CV data.

#### `report/`

Contains project report-related output.

#### `screenshots/`

Contains screenshots demonstrating the application.

#### `test_gemini.py`

Contains testing functionality related to the Gemini integration.

---

## 🛠️ Technologies Used

- **Python**

- **Streamlit**

- **Google Gemini API**

- **Pandas**

- **ReportLab**

- **python-dotenv**

- **PyPDF / PDF processing libraries**

- **python-docx / DOCX processing libraries**

The exact installed dependencies are defined in `requirements.txt`.

---

## ⚙️ Installation

### 1\. Clone or download the project

Open the project folder in Visual Studio Code.

### 2\. Create a virtual environment

Windows:

```bash
python -m venv venv
```

Activate it:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3\. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Gemini API Configuration

The application uses Google Gemini for the generative AI candidate analysis.

Create a `.env` file in the project root:

```plaintext
GEMINI_API_KEY=your_gemini_api_key
```

The application also supports configuring the Gemini model through:

```plaintext
GEMINI_MODEL=gemini-3.6-flash
```

If `GEMINI_MODEL` is not specified, the application uses the configured default model in `src/llm.py` and `app.py`.

> Do not commit your actual Gemini API key to GitHub or other public repositories.

---

## ▶️ Running the Application

From the project root, activate the virtual environment and run:

```bash
streamlit run app.py
```

Streamlit will start the application and provide a local web address.

Open the displayed address in your browser.

---

## 📋 How to Use the Application

### Step 1 — Provide the Job Description

Upload a job description or paste it into the text area.

Supported formats:

- PDF

- DOCX

- TXT

- MD

The application parses the job description and displays the detected:

- Required skills.

- Preferred skills.

- Soft skills.

- Education requirements.

- Experience requirements.

- Responsibilities.

### Step 2 — Upload Candidate CVs

Upload one or more candidate CVs.

Supported formats:

- PDF

- DOCX

- TXT

- MD

### Step 3 — Analyze Candidates

Click:

```plaintext
🚀 Analyze Candidates with GenAI
```

The application processes each candidate through document extraction, CV parsing, deterministic scoring, and Gemini analysis.

### Step 4 — Review Candidate Ranking

The ranking section displays:

- Candidate rank.

- Candidate name.

- Match score.

- Match classification.

- Required skills matched.

- Experience assessment.

The candidates are sorted by deterministic match score.

### Step 5 — Review Candidate Details

Each candidate has a detailed section containing:

- Candidate information.

- Match score.

- Match classification.

- Experience assessment.

- Required skill matching.

- Preferred skill matching.

- Gemini recruiter analysis.

- Original CV text.

### Step 6 — Download Ranking

The application provides:

```plaintext
⬇️ Download Candidate Ranking CSV
```

The CSV contains the candidate overview displayed in the ranking table.

It does not contain the full CV text or Gemini analysis.

---

## 📊 Deterministic Scoring

Candidate scores are calculated by the local deterministic scoring engine.

Gemini does **not** calculate the numerical candidate score.

The deterministic engine evaluates available evidence against the structured job requirements, including:

- Required skills.

- Preferred skills.

- Experience.

- Education.

- Responsibilities.

The resulting evidence is passed to Gemini so that the generated analysis remains grounded in the matching results.

---

## 🤖 Generative AI Analysis

Gemini is used for qualitative recruiter-support analysis.

The AI receives:

```plaintext
Job Description
+
Candidate CV
+
Deterministic Matching Evidence
```

The analysis is instructed to provide:

1.  Candidate Summary

2.  Relevant Technical Skills

3.  Relevant Experience

4.  Education

5.  Key Strengths

6.  Skill Gaps

7.  Relevant Evidence

8.  Overall Match Assessment

9.  Match Explanation

10. Human Review Recommendation

The AI is explicitly instructed not to make an automated hiring or rejection decision.

---

## 🔒 Responsible AI and Recruitment Use

This application is designed to support, not replace, human recruitment decisions.

The analysis is instructed to:

- Use only information present in the CV and job description.

- Use deterministic scoring evidence as supporting evidence.

- Avoid inventing candidate qualifications.

- Avoid assumptions about missing information.

- Distinguish CV evidence from reasonable observations.

- Avoid protected or sensitive personal characteristics.

- Avoid automated hiring decisions.

- Recommend human recruiter review.

If information is not available in the CV, the analysis should state:

```plaintext
Not specified in the CV.
```

The final recruitment decision must always be made by a qualified human recruiter.

---

## 🧪 Testing

The project includes `test_gemini.py` for testing the Gemini integration.

Before testing Gemini functionality, make sure that:

- The virtual environment is activated.

- Dependencies are installed.

- `.env` contains a valid `GEMINI_API_KEY`.

- Internet access is available.

- The configured Gemini model is available to the API account.

---

## 🐛 Troubleshooting

### Gemini API key error

If the application reports that `GEMINI_API_KEY` is not configured, check that the project root contains:

```plaintext
.env
```

with:

```plaintext
GEMINI_API_KEY=your_gemini_api_key
```

### CV cannot be processed

Check that the uploaded CV is one of the supported formats:

```plaintext
PDF
DOCX
TXT
MD
```

Also make sure the document contains extractable text.

### Job requirements cannot be parsed

Check that the supplied job description contains sufficient information about the position and its requirements.

### Gemini analysis cannot be generated

Check:

- API key configuration.

- Internet connection.

- Gemini model configuration.

- API availability.

- Installed Python dependencies.

The deterministic candidate score remains separate from the Gemini analysis.

---

## 📦 Supported File Formats

### Job Description

```plaintext
PDF
DOCX
TXT
MD
```

### Candidate CV

```plaintext
PDF
DOCX
TXT
MD
```

---

## 📄 Candidate Ranking CSV

The downloaded CSV contains the candidate overview shown in the application.

Example fields include:

```plaintext
Rank
Candidate
Match Score
Match
Required Skills
Experience
```

The CSV is intended for recruiter review and does not contain the full CV text or AI-generated analysis.

---

## 👤 Human Review

The application provides AI-assisted evidence to help recruiters review candidates more efficiently.

A high or low numerical score should not be treated as an automatic hiring or rejection decision.

Recruiters should review the candidate's CV, job requirements, deterministic matching evidence, and AI-generated analysis before making any employment decision.

---

## 📌 Project Purpose

The purpose of the GenAI Recruitment Assistant is to demonstrate how deterministic matching and Generative AI can be combined in a recruitment-support workflow.

The system separates:

**Deterministic layer**

```plaintext
Job Requirements
        +
Candidate CV
        ↓
Deterministic Scoring
        ↓
Match Score & Evidence
```

from the:

**Generative AI layer**

```plaintext
Job Description
        +
Candidate CV
        +
Deterministic Evidence
        ↓
Gemini
        ↓
Recruiter-Support Analysis
```

This separation keeps the numerical scoring process independent from the Generative AI explanation layer.
