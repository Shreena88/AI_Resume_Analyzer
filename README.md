# AI Resume Analyzer

A Django web app that analyzes your resume against a job description using NLP and AI. It extracts skills, computes a TF-IDF similarity score, detects skill gaps, and generates improvement suggestions via the Groq API.

## Features

- Upload resume as PDF or DOCX (max 5MB)
- Paste any job description
- Get a match score (0–100%)
- See skills found in your resume vs. the job
- Identify missing skills
- AI-powered suggestions via Groq (llama-3.3-70b-versatile)

## Tech Stack

- **Backend**: Django 6, Python 3.12
- **NLP**: scikit-learn (TF-IDF), spaCy (optional NER)
- **Parsing**: pdfplumber, python-docx
- **AI**: Groq API
- **Database**: PostgreSQL (SQLite fallback for local dev)

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment

Edit `.env` in the project root:

```env
SECRET_KEY=your-secret-key
DEBUG=True

# Leave DB_PASSWORD empty to use SQLite (local dev)
DB_PASSWORD=

# Fill in for PostgreSQL
DB_NAME=resume_analyzer
DB_USER=postgres
DB_HOST=localhost
DB_PORT=5432

# Get a free key at console.groq.com
GROQ_API_KEY=your_groq_api_key
```

### 3. Run migrations

```bash
python manage.py migrate
```

### 4. Start the server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000` in your browser.

## Usage

1. Upload your resume (PDF or DOCX)
2. Enter the job title and paste the job description
3. Click **Analyze Resume**
4. View your match score, skill gap, and AI suggestions

## Running Tests

```bash
python -m pytest "AI Resume Analyzer/analyzer/tests/" -v
```

## Project Structure

```
AI Resume Analyzer/
├── analyzer/
│   ├── parser.py          # PDF/DOCX text extraction
│   ├── skill_extractor.py # Skill matching against vocabulary
│   ├── matcher.py         # TF-IDF cosine similarity
│   ├── skill_gap.py       # Skill gap detection
│   ├── groq_client.py     # Groq API integration
│   ├── views.py           # Upload and results views
│   ├── models.py          # Resume, JobDescription, AnalysisResult
│   └── tests/             # Property-based and unit tests
├── templates/
│   └── analyzer/
│       ├── upload.html    # Upload form
│       └── results.html   # Results page
├── resume_analyzer/
│   └── settings.py        # Django settings
├── .env                   # Environment variables
└── requirements.txt
```

## Notes

- SQLite is used automatically when `DB_PASSWORD` is not set in `.env`
- The Groq API call has a 30-second timeout; if it fails, the rest of the analysis (score, skill gap) still displays
- spaCy NER is optional — if `en_core_web_sm` is not installed, vocabulary matching still works
