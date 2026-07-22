# AI Resume Screening System

This is a Python and Streamlit-based resume screening project for ranking candidates against a job description.

## Features

- Upload multiple PDF, DOCX, or TXT resumes
- Extract resume text and parse candidate name, email, phone, education, experience, and skills
- Accept a job description and extract job-specific skills
- Compute semantic similarity using Sentence-BERT
- Rank resumes by match percentage
- Display missing skills, AI-generated feedback, charts, and progress bars
- Generate a downloadable PDF report
- Store uploaded resumes and screening results in SQLite

## Installation

1. Create a Python environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

## Project Structure

- `app.py` - Streamlit dashboard and application logic
- `pdf_reader.py` - Resume text extraction from PDF, DOCX, and TXT
- `resume_parser.py` - Resume parsing and field extraction
- `preprocess.py` - Text normalization and job skill extraction
- `skills.py` - Skill matching and standard skill definitions
- `similarity.py` - Semantic similarity scoring with Sentence-BERT
- `report.py` - PDF report generation
- `database.py` - SQLite storage for resumes and screening results

## Notes

- The app stores uploaded files in `uploaded_resumes/` and generated reports in `reports/`.
- If packages are missing, install from `requirements.txt` and restart Streamlit.
