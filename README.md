# Resume-JD Match Analyzer

A Streamlit application that compares a resume against a job description and generates a structured, evidence-based match report.

## Features

- Upload resume as PDF or TXT
- Paste job description
- Requirement-by-requirement analysis
- Evidence extraction from resume
- Status classification:
  - Met
  - Partial
  - Gap
- Confidence indicators
- Strengths beyond job description
- Structured JSON export
- Ethical guardrails:
  - No hireability score
  - No candidate ranking
  - No hiring recommendation
  - Protected attributes ignored

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
