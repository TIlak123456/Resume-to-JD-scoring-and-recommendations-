# Resume Optimizer Agent 📄

An interactive AI-powered resume optimization tool that helps you tailor your resume for specific job applications.

## Features

- **Multi-format Resume Support**: Upload PDF, DOCX, or DOC files
- **Flexible JD Input**: Paste URLs (LinkedIn, career sites) or raw text
- **Fitment Scoring**: Get a detailed score on how well your resume matches the job
- **Smart Recommendations**: Receive prioritized, actionable optimization suggestions
- **Learning Resources**: Get curated learning paths for skill gaps
- **Interactive Chat**: Ask follow-up questions and refine recommendations
- **Resume Generation**: Download optimized resume as PDF or DOCX

## Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/resume-optimizer.git
cd resume-optimizer
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

⚠️ **IMPORTANT: Never commit your API key to version control!**

Create a `.env` file from the template:

```bash
cp .env.example .env
```

Edit `.env` and add your NVIDIA NIM API key:

```
NVIDIA_API_KEY=nvapi-your_actual_api_key_here
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_MODEL=meta/llama-3.3-70b-instruct
```

Get your API key from: https://build.nvidia.com/

Alternatively, you can enter the API key directly in the app's sidebar (it won't be saved).

### 5. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage Flow

1. **Upload Resume**: Upload your current resume (PDF, DOCX, or DOC)
2. **Add Job Description**: Paste a job posting URL or the JD text directly
3. **View Analysis**: See your fitment score and detailed analysis
4. **Review Recommendations**: Get specific suggestions for improvement
5. **Generate Optimized Resume**: Download your tailored resume

## Supported NVIDIA NIM Models

- `meta/llama-3.3-70b-instruct` (default)
- `meta/llama-3.1-405b-instruct`
- `mistralai/mixtral-8x22b-instruct-v0.1`
- `google/gemma-2-27b-it`

## Project Structure

```
resume-optimizer/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template (safe to commit)
├── .env                  # Your actual config (DO NOT COMMIT)
├── .gitignore            # Git ignore rules
├── README.md             # This file
└── utils/
    ├── __init__.py       # Package exports
    ├── resume_parser.py  # PDF/DOCX/DOC parsing
    ├── jd_extractor.py   # URL scraping & JD processing
    ├── llm_client.py     # NVIDIA NIM API client
    └── resume_generator.py # PDF/DOCX generation
```

## Security Notes

- The `.env` file containing your API key is excluded from version control via `.gitignore`
- Never share your API key publicly
- If you accidentally commit an API key, revoke it immediately and generate a new one

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT
