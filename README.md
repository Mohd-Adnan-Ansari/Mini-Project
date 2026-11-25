# ATS Resume Checker

**A professional, AI-powered Applicant Tracking System (ATS) evaluation platform built with Flask, NLP, and Machine Learning.**

---

### Project Overview
- **Project Type:** B.Tech Mini Project
- **Branch:** Computer Science & Engineering (AI & ML)
- **Team:** Team 33
- **Institute:** Goel Institute of Technology & Management, Lucknow
- **Project Guide:** Mr. Aman Mishra
- **Session:** 2026 Academic Cycle

---

## Key Features

- **Document Parsing:** Real-time text and metadata extraction from PDF (PyMuPDF / pdfplumber) and DOCX (python-docx) files.
- **Section Detection:** Automated extraction of core resume sections (Contact Info, Summary, Education, Skills, Experience, Projects, Certifications).
- **Skill & Keyword Extraction:** NLP & regex-based technical skill matching (Python, Java, C++, Flask, React, SQL, Pandas, ML/AI, etc.).
- **Job Description Matching:** Scikit-Learn TF-IDF vectorization and Cosine Similarity calculation for role alignment.
- **100-Point ATS Scoring Engine:**
  - Formatting & Structure: 20 pts
  - Keyword Matching: 25 pts
  - Skills Matching: 25 pts
  - Section Completeness: 15 pts
  - Contact Information: 5 pts
  - Readability & Flow: 10 pts
- **Downloadable PDF Reports:** Formatted PDF reports generated with ReportLab.
- **Modern Minimal UI:** SaaS-style Charcoal + Teal + White responsive interface with Chart.js analytics.
- **No Sign-Up Barrier:** Completely accessible local evaluation workflow.

---

## Tech Stack

- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5, Chart.js, FontAwesome
- **Backend:** Python 3, Flask, Flask-SQLAlchemy, Flask-CORS
- **Database:** SQLite
- **Machine Learning & NLP:** Scikit-learn (TF-IDF, Cosine Similarity), spaCy / Regex
- **Document Processing:** PyMuPDF (fitz), pdfplumber, python-docx
- **Report Generation:** ReportLab

---

## Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/Mohd-Adnan-Ansari/Mini-Project.git
cd Mini-Project
```

### 2. Create and Activate Virtual Environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```
Open your browser and navigate to:
**`http://localhost:5000`**

---

## Project Structure
```text
ats_resume_checker/
├── app.py                     # Application entry point & factory
├── config.py                  # Environment and application settings
├── requirements.txt           # Python dependencies
├── models/
│   └── models.py              # Database models (ResumeAnalysis, ContactMessage)
├── routes/
│   ├── main.py                # Landing page & navigation
│   ├── resume.py              # Resume upload, parse, and analysis logic
│   ├── dashboard.py           # Dashboard and historical analytics
│   └── contact.py             # Feedback and contact submission
├── services/
│   ├── parser.py              # PDF/DOCX text & section parser
│   ├── ats_scorer.py          # 100-pt rule-based ATS evaluation engine
│   ├── matcher.py             # TF-IDF & Cosine Similarity matching
│   └── pdf_report.py          # ReportLab PDF report generator
├── static/
│   ├── css/style.css          # Charcoal + Teal theme design system
│   └── js/main.js             # Upload handlers & Chart.js visualizations
└── templates/
    ├── base.html              # Base layout with Charcoal navbar and footer
    ├── index.html             # Landing page
    ├── analyze.html           # Resume upload interface
    ├── results.html           # Detailed scoring & recommendations
    ├── dashboard.html         # Analytics dashboard
    ├── history.html           # Analysis scan records
    ├── about.html             # Project & academic credentials
    └── contact.html           # Contact form
```

---

## License
Developed for academic submission — B.Tech CSE (AI & ML), Team 33.
