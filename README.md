# AI Career Assistant — Resume Analyzer & Job Match Platform

A full-stack, AI-powered web application that helps job seekers understand how well their resume
matches a target job — with structured, honest, actionable feedback instead of vague guesses.

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Solution](#solution)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Application Workflow](#application-workflow)
- [Technology Stack](#technology-stack)
- [Prompt Engineering Approach](#prompt-engineering-approach)
- [Structured JSON Schema](#structured-json-schema)
- [API Integration](#api-integration)
- [Installation](#installation)
- [Environment Variables](#environment-variables)
- [Obtaining an API Key](#obtaining-an-api-key)
- [Running the Application](#running-the-application)
- [Screenshots](#screenshots)
- [Testing](#testing)
- [Example Input / Output](#example-input--output)
- [Privacy & Security](#privacy--security)
- [Responsible AI Limitations](#responsible-ai-limitations)
- [Future Improvements](#future-improvements)
- [Repository](#repository)

---

## Overview

**AI Career Assistant** lets a user upload a resume (PDF), specify a target job title, and paste a
job description. The backend extracts the resume text, builds a carefully constrained prompt, sends
it to an LLM (Groq or Google Gemini), validates the AI's structured JSON response with both JSON
Schema and Pydantic, and renders the result as an interactive dashboard, comparison view, and
downloadable report.

## Problem Statement

Job seekers often don't know:
- Whether their resume matches a target job.
- Which skills are relevant.
- Which important skills or keywords are missing.
- Whether their resume is ATS-friendly.
- Which parts of their resume should be improved.
- How to better describe their experience.

## Solution

The app evaluates the resume **strictly against the uploaded content and the provided job
description** — it does not invent experience, and it does not promise employment or interview
outcomes. It surfaces matched/missing skills, ATS keyword alignment, strengths, weaknesses,
concrete recommendations, a suggested professional summary, project-improvement suggestions,
relevant interview questions, and a balanced final assessment.

## Key Features

- Drag-and-drop PDF upload with client + server-side validation
- AI-generated, schema-validated structured analysis (Pydantic + JSON Schema)
- Interactive results dashboard with animated score rings (Chart.js), skill tags, and collapsible sections
- Side-by-side "Current vs. AI-Recommended" comparison view
- Printable report page with JSON download, copy, and share
- Local SQLite analysis history with search, filter, view, and delete
- Five built-in, runnable test scenarios with live pass/fail status for JSON parsing and schema validation
- Light/dark theme with `localStorage` persistence
- CSRF protection, rate limiting, secure filenames, MIME/magic-byte validation, and temp-file cleanup
- A labeled **Demo Mode** so the app is fully explorable without a live API key

## System Architecture

```
ai-career-assistant/
├── app.py                  # Application factory & entry point
├── config.py                # Environment-driven configuration
├── extensions.py             # Shared Flask extensions (CSRF, rate limiter)
│
├── services/                 # Business logic (never in app.py)
│   ├── pdf_service.py         # PyPDF text extraction
│   ├── prompt_service.py      # System + user prompt construction
│   ├── llm_service.py         # Groq / Gemini API calls, retries, timeouts
│   ├── analysis_service.py    # Orchestrates the full pipeline + demo mode
│   ├── validation_service.py  # Pydantic + JSON Schema validation, input checks
│   └── report_service.py      # JSON export / report context building
│
├── models/
│   ├── analysis_schema.py     # Pydantic model + JSON Schema for AI output
│   └── database_models.py     # SQLAlchemy models (analysis history)
│
├── utils/
│   ├── json_parser.py         # Safe JSON extraction from LLM text
│   ├── file_validator.py      # Upload validation, safe filenames, path-traversal defense
│   ├── logger.py               # Structured logging (never logs full resume text)
│   └── helpers.py              # Small shared helpers
│
├── routes/
│   ├── main_routes.py          # Landing, analyzer entry, testing page
│   ├── analysis_routes.py      # /analyze pipeline, results, comparison, testing runner
│   ├── report_routes.py        # Report page + JSON download
│   └── history_routes.py       # History list, search/filter, delete, clear
│
├── templates/                  # Jinja2 templates (Bootstrap 5 + Chart.js)
├── static/{css,js,images}/     # Design system, theme, and client-side logic
├── tests/                      # Pytest suite
├── uploads/                    # Temporary upload staging (files deleted after processing)
└── instance/                   # SQLite database file
```

## Application Workflow

```
User uploads a resume PDF
        ↓
User enters a target job title
        ↓
User pastes a job description
        ↓
Flask validates the inputs
        ↓
PyPDF extracts text from the resume
        ↓
The backend creates a detailed AI prompt
        ↓
The LLM API analyzes the resume and job description
        ↓
The AI returns structured JSON
        ↓
Pydantic and JSON Schema validate the output
        ↓
The Flask application displays an interactive analysis dashboard
        ↓
The user can download the report and JSON results
```

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12+, Flask, Flask-SQLAlchemy, Flask-WTF, Flask-Limiter |
| AI / LLM | Groq API or Google Gemini API |
| PDF handling | PyPDF |
| Validation | Pydantic v2, `jsonschema` |
| Database | SQLite (local development) |
| Frontend | HTML5, CSS3, Bootstrap 5, Bootstrap Icons, Jinja2, Chart.js, vanilla JS |
| Security | CSRF tokens, rate limiting, secure filenames, MIME/magic-byte checks |

## Prompt Engineering Approach

The prompt is split into a fixed **system prompt** (role, responsibilities, and hard rules — no
invented experience, no guarantees, no discriminatory evaluation, JSON-only output) and a **dynamic
user prompt** that injects `target_job_title`, `job_description`, and `resume_text`. The system
prompt explicitly repeats the required JSON schema to reduce drift, and `llm_service.py` requests
JSON-mode output where the provider supports it (Groq's `response_format: json_object`).
`utils/json_parser.py` additionally strips Markdown code fences and stray text as a defensive second
layer in case a model doesn't perfectly follow instructions.

## Structured JSON Schema

```json
{
  "overall_resume_score": 0,
  "job_match_score": 0,
  "candidate_summary": "string",
  "matched_skills": ["string"],
  "missing_skills": ["string"],
  "strengths": ["string"],
  "weaknesses": ["string"],
  "improvement_recommendations": ["string"],
  "ats_keywords_found": ["string"],
  "ats_keywords_missing": ["string"],
  "suggested_professional_summary": "string",
  "suggested_project_improvements": ["string"],
  "suggested_interview_questions": ["string"],
  "final_assessment": "string"
}
```

Validated twice: first against a raw JSON Schema (`models/analysis_schema.py`), then parsed into a
`Pydantic` model (`ResumeAnalysis`) which enforces score ranges (0–100) and field types.

## API Integration

Set `LLM_PROVIDER` to `groq` or `gemini` in `.env`. Only the corresponding API key needs to be set.
`services/llm_service.py` handles request timeouts and safe exponential-backoff retries for
transient failures (timeouts, connection errors, `429`/`5xx` responses).

If no API key is configured, the app runs in **Demo Mode** (enabled by default) and returns a
clearly labeled sample result instead of a real AI evaluation — useful for exploring the UI without
credentials. Set `DEMO_MODE=False` to disable this behavior in production.

## Installation

### 1. Clone or download the project

```bash
git clone <your-repo-url> ai-career-assistant
cd ai-career-assistant
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Variables

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

| Variable | Description | Default |
|---|---|---|
| `SECRET_KEY` | Flask session/CSRF secret | dev key — **change in production** |
| `FLASK_DEBUG` | Enable debug mode | `False` |
| `MAX_UPLOAD_SIZE_MB` | Max resume upload size | `5` |
| `DATABASE_URL` | SQLAlchemy database URI | local SQLite file |
| `LLM_PROVIDER` | `groq` or `gemini` | `groq` |
| `GROQ_API_KEY` / `GROQ_MODEL` | Groq credentials/model | — |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | Gemini credentials/model | — |
| `LLM_REQUEST_TIMEOUT` | Seconds before timing out | `60` |
| `LLM_MAX_RETRIES` | Retry attempts on transient failure | `2` |
| `RATE_LIMIT_DEFAULT` / `RATE_LIMIT_ANALYZE` | Flask-Limiter rules | `20 per hour` / `10 per hour` |
| `DEMO_MODE` | Allow labeled demo output with no API key | `True` |
| `LOG_LEVEL` | Logging verbosity | `INFO` |

## Obtaining an API Key

**Groq** (recommended — fast, generous free tier):
1. Go to <https://console.groq.com/keys>
2. Sign in and create a new API key
3. Set `LLM_PROVIDER=groq` and `GROQ_API_KEY=...` in `.env`

**Google Gemini**:
1. Go to <https://aistudio.google.com/app/apikey>
2. Create an API key
3. Set `LLM_PROVIDER=gemini` and `GEMINI_API_KEY=...` in `.env`

## Running the Application

```bash
python app.py
```

The app runs at `http://127.0.0.1:5000` by default. On first run it automatically creates the SQLite
database and required folders.

## Screenshots

> Run the app locally and visit each page to capture screenshots for your portfolio:
> `/` (landing), `/analyzer`, results dashboard, `/comparison/<id>`, `/report/<id>`, `/history`, `/testing`.

## Testing

Run the automated test suite:

```bash
pytest tests/ -v
```

Covers:
- PDF text extraction (valid, missing, corrupted files)
- Safe JSON parsing (code fences, stray text, invalid JSON)
- Pydantic + JSON Schema validation (valid payloads, out-of-range scores, missing fields, wrong types)
- The end-to-end analysis pipeline, including the demo-mode fallback
- Core Flask routes (landing, analyzer, history, 404s, `/analyze` input validation)

The in-app **Testing** page (`/testing`) also lets you run 5 realistic scenarios (Machine Learning
Engineer, Python Developer, Data Analyst, Frontend Web Developer, Software Engineer) live through the
real pipeline and see JSON-parsing status, schema-validation status, and result status for each.

## Example Input / Output

**Input** — Target Job Title: `Machine Learning Engineer`
**Job Description:** "We are looking for a Machine Learning Engineer with experience in Python,
TensorFlow, deep learning, computer vision, REST APIs, cloud deployment, Docker, and MLOps."

**Output (abridged):**
```json
{
  "overall_resume_score": 74,
  "job_match_score": 68,
  "matched_skills": ["Python", "TensorFlow", "REST APIs", "Docker"],
  "missing_skills": ["MLOps", "Kubernetes"],
  "final_assessment": "Solid technical foundation with strong overlap in core ML tooling; adding MLOps and cloud-deployment experience would strengthen alignment with this role."
}
```

## Privacy & Security

- API keys are stored server-side only (`.env`), never exposed to the frontend.
- Uploads are restricted to PDF, validated by extension, declared MIME type, and file "magic bytes".
- Filenames are sanitized with `secure_filename` plus a UUID prefix; paths are validated to prevent traversal.
- Uploaded files are deleted immediately after processing, in a `finally` block.
- Full resume text is **never** written to logs or permanently stored — only AI-derived results and metadata are kept in history.
- CSRF protection is enabled on all state-changing routes.
- Rate limiting is applied globally and more strictly on `/analyze`.
- LLM requests use timeouts and bounded, safe retry logic.
- A maximum upload size is enforced (`MAX_CONTENT_LENGTH`), returning a friendly `413` response.

## Responsible AI Limitations

- Scores are AI-generated **estimates**, not objective hiring decisions.
- The tool **never** guarantees employment, interviews, or ATS success.
- The AI is instructed not to invent skills, experience, education, or achievements not present in the resume.
- The AI does not evaluate age, gender, race, religion, nationality, disability, marital status, or other protected characteristics.
- Results depend entirely on what the LLM provider returns; always apply your own judgment.

## Future Improvements

- Multiple resume formats (DOCX support)
- A real, trained ATS scoring model
- Job listing API integration
- Resume rewriting with explicit user approval
- Cover letter generator
- Interview preparation chatbot
- Multi-agent resume review
- Retrieval-augmented generation (RAG) using career guides
- Cloud deployment (Docker + managed hosting)
- User authentication and multi-user accounts

## Repository

Suggested structure for a public GitHub portfolio submission: include this `README.md`, a
`LICENSE` of your choice, screenshots in a `docs/` or `screenshots/` folder, and a link to a live
demo deployment if available. Remove or rotate any API keys before making the repository public.

---

*Built as an AI engineering capstone project. Not affiliated with Groq, Google, or any job board.*
# Neuro-five-Week-6-task1-Capstone-Build-a-Full-AI-Powered-Mini-App
