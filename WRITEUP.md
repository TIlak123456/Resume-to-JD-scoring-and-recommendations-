# Resume Optimizer Agent - Project Writeup

## Project Overview

An AI-powered interactive agent that analyzes resumes against job descriptions, provides fitment scores, suggests optimizations, and generates tailored resumes. Built using NVIDIA NIM API with Llama 3.3 70B model and Streamlit for the user interface.

**GitHub Repository**: https://github.com/TIlak123456/Resume-to-JD-scoring-and-recommendations-

---

## Problem Statement

Job seekers often struggle to:
1. Understand how well their resume matches a specific job posting
2. Identify which skills and keywords are missing
3. Optimize their resume for ATS (Applicant Tracking Systems)
4. Know what topics to study to bridge skill gaps

This agent solves all these problems in an interactive, conversational manner.

---

## Features

| Feature | Description |
|---------|-------------|
| **Multi-format Resume Upload** | Supports PDF, DOCX, and DOC files |
| **Flexible JD Input** | Paste URL (LinkedIn, career sites) or raw text |
| **Fitment Scoring** | Detailed 0-100 score with category breakdown |
| **Smart Recommendations** | Prioritized, actionable optimization suggestions |
| **Learning Resources** | Curated study topics with platform links |
| **Interactive Chat** | Follow-up questions and iterative refinements |
| **Resume Generation** | Download optimized resume as PDF or DOCX |
| **Connection Testing** | Pre-flight API connectivity check |

---

## Technical Architecture

### Tech Stack

| Component | Technology |
|-----------|------------|
| **Frontend** | Streamlit |
| **LLM Provider** | NVIDIA NIM API |
| **Model** | meta/llama-3.3-70b-instruct |
| **Resume Parsing** | pdfplumber, python-docx |
| **Web Scraping** | BeautifulSoup4, requests |
| **PDF Generation** | ReportLab |
| **HTTP Client** | httpx (with SSL handling) |

### Project Structure

```
resume-optimizer/
├── app.py                    # Main Streamlit application (640 lines)
├── requirements.txt          # Python dependencies
├── .env.example             # Environment template
├── .env                     # Actual config (gitignored)
├── .gitignore               # Comprehensive ignore rules
├── README.md                # User documentation
├── WRITEUP.md               # This file
└── utils/
    ├── __init__.py          # Package exports
    ├── resume_parser.py     # PDF/DOCX/DOC parsing
    ├── jd_extractor.py      # URL scraping & JD processing
    ├── llm_client.py        # NVIDIA NIM API client
    └── resume_generator.py  # PDF/DOCX output generation
```

### Data Flow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Resume    │────▶│   Parser    │────▶│             │
│  (PDF/DOCX) │     │   Module    │     │             │
└─────────────┘     └─────────────┘     │             │
                                        │    LLM      │
┌─────────────┐     ┌─────────────┐     │   Client    │────▶ Analysis
│     JD      │────▶│  Extractor  │────▶│  (NVIDIA)   │────▶ Scoring
│ (URL/Text)  │     │   Module    │     │             │────▶ Recommendations
└─────────────┘     └─────────────┘     │             │
                                        └─────────────┘
                                              │
                                              ▼
                                        ┌─────────────┐
                                        │  Generator  │────▶ Optimized Resume
                                        │   Module    │      (PDF/DOCX)
                                        └─────────────┘
```

---

## Development Steps

### Step 1: Requirements Gathering (Interactive)

Used interactive questioning to determine:
- **LLM Provider**: NVIDIA NIM (user had API key)
- **UI**: Streamlit Web App
- **JD Input**: URL scraping with manual paste fallback
- **Optimizations**: ATS keywords + Skills gap + Content rewriting
- **Learning Resources**: LLM-generated suggestions
- **Output**: Suggestions first, then downloadable PDF/DOCX
- **Memory**: Full chat history for iterative refinements

### Step 2: Project Structure Setup

Created modular architecture with separate utility modules:
- `resume_parser.py` - Handles PDF, DOCX, DOC parsing
- `jd_extractor.py` - URL scraping and text processing
- `llm_client.py` - NVIDIA NIM API integration
- `resume_generator.py` - PDF/DOCX generation

### Step 3: Resume Parser Implementation

```python
# Key functions:
- parse_pdf(file_content) → Uses pdfplumber
- parse_docx(file_content) → Uses python-docx
- parse_doc(file_content) → Basic binary extraction
- extract_sections(resume_text) → Heuristic section detection
```

### Step 4: JD Extractor Implementation

```python
# Key functions:
- extract_jd_from_url(url) → Web scraping with BeautifulSoup
- detect_url_type(url) → Identifies LinkedIn, Indeed, etc.
- process_jd_input(input_text) → Routes URL vs raw text
- extract_jd_requirements(jd_text) → Structured extraction
```

### Step 5: LLM Client Implementation

```python
# LLMClient class with methods:
- test_connection() → Pre-flight connectivity check
- chat() → General conversation with history
- analyze_resume() → Structured resume analysis
- analyze_jd() → JD requirements extraction
- calculate_fitment_score() → Detailed scoring
- get_optimization_recommendations() → Actionable suggestions
- get_learning_recommendations() → Study resources
- generate_optimized_content() → Section rewriting
```

### Step 6: Streamlit UI Development

Built 5-step wizard interface:
1. **Upload Resume** - File uploader with preview
2. **Add Job Description** - URL or paste options
3. **Analysis & Scoring** - Fitment score display
4. **Review Recommendations** - Tabbed view with chat
5. **Generate Optimized Resume** - Edit and download

### Step 7: Bug Fixes

#### Issue 1: OpenAI Client Proxies Error
```
Error: Client.init() got an unexpected keyword argument 'proxies'
```
**Fix**: Upgraded openai package from 1.12.0 to 2.28.0

#### Issue 2: SSL Certificate Verification Failed
```
Error: [SSL: CERTIFICATE_VERIFY_FAILED] self-signed certificate in certificate chain
```
**Fix**: Configured httpx client with `verify=False` to bypass corporate proxy SSL inspection

#### Issue 3: Connection Error on Analysis
**Fix**: Added pre-flight connection test with detailed error messages

### Step 8: Security Setup

- Created comprehensive `.gitignore`
- Removed `.env` from tracking
- Created `.env.example` as template
- Added security notes to README

### Step 9: Git & GitHub

```bash
git init
git branch -m main
git add .
git commit -m "Initial commit: Resume Optimizer Agent"
git remote add origin https://github.com/TIlak123456/Resume-to-JD-scoring-and-recommendations-.git
git push -u origin main
```

---

## Environment Configuration

### .env File Format

```env
# NVIDIA NIM API Configuration
# Get your API key from: https://build.nvidia.com/
NVIDIA_API_KEY=nvapi-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_MODEL=meta/llama-3.3-70b-instruct
```

### Setup Commands

```bash
# Clone repository
git clone https://github.com/TIlak123456/Resume-to-JD-scoring-and-recommendations-.git
cd Resume-to-JD-scoring-and-recommendations-

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your NVIDIA API key

# Run application
streamlit run app.py
```

---

## Key Code Snippets

### NVIDIA NIM API Integration

```python
from openai import OpenAI
import httpx

http_client = httpx.Client(
    timeout=httpx.Timeout(60.0, connect=10.0),
    follow_redirects=True,
    verify=False  # For corporate proxy environments
)

client = OpenAI(
    api_key=api_key,
    base_url="https://integrate.api.nvidia.com/v1",
    http_client=http_client
)

response = client.chat.completions.create(
    model="meta/llama-3.3-70b-instruct",
    messages=[{"role": "user", "content": prompt}],
    temperature=0.7,
    top_p=0.7,
    max_tokens=4096
)
```

### Fitment Scoring Prompt

```python
prompt = f"""Compare the following resume against the job description and provide:

1. **Overall Fitment Score**: X/100
2. **Category Scores**:
   - Skills Match: X/100
   - Experience Match: X/100
   - Education Match: X/100
   - Keywords/ATS Compatibility: X/100

3. **Matching Strengths**: What aligns well
4. **Critical Gaps**: What's missing that's required
5. **Minor Gaps**: Nice-to-haves that are missing

Resume:
---
{resume_text}
---

Job Description:
---
{jd_text}
---
"""
```

---

## Challenges & Solutions

| Challenge | Solution |
|-----------|----------|
| SSL certificate errors in corporate environment | Disabled SSL verification with `verify=False` |
| OpenAI client version incompatibility | Upgraded to openai>=1.40.0 |
| Connection failures without clear errors | Added pre-flight connection test |
| API key security | `.gitignore` + `.env.example` pattern |
| Large resume/JD text handling | Chunking and token management |

---

## Future Enhancements

1. **Multiple Resume Versions** - Save and compare different optimizations
2. **Job Application Tracker** - Track applications and outcomes
3. **Interview Prep** - Generate interview questions based on JD
4. **Cover Letter Generator** - Auto-generate matching cover letters
5. **LinkedIn Profile Optimizer** - Extend to LinkedIn profiles
6. **Batch Processing** - Optimize for multiple jobs at once
7. **Analytics Dashboard** - Track improvement over time

---

## Dependencies

```
streamlit>=1.31.0
openai>=1.40.0
python-docx>=1.1.0
pypdf2>=3.0.1
pdfplumber>=0.10.3
beautifulsoup4>=4.12.3
requests>=2.31.0
python-dotenv>=1.0.1
reportlab>=4.1.0
lxml>=5.1.0
httpx>=0.27.0
```

---

## Author

**Tilak**  
GitHub: [@TIlak123456](https://github.com/TIlak123456)

---

## License

MIT License - Feel free to use, modify, and distribute.
