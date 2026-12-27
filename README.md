## 🚀 Live Demo

**Try TechAssist AI:** https://techassist-ai-jqyb.onrender.com










# TechAssist AI – Intelligent Technical Support Agent

Flask dashboard for uploading application logs, classifying severity, producing rule-based troubleshooting guidance, and requesting a Gemini analysis.

## Features

- Upload `.log` and `.txt` files (maximum 5 MB)
- Rule-based Information, Warning, Error, Critical, Debug and Unknown classification
- Per-upload statistics for total entries, Information, Warning, Error and Critical
- Gemini response cards for Problem, Root Cause, Suggested Solution and Prevention
- Incident history with search and severity filters; repeated log/severity pairs are stored once
- Downloadable text report with log entries, rule-based findings and Gemini analysis
- Dark navy and purple responsive dashboard

## Setup (Windows)

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GEMINI_API_KEY` in `.env` to enable Gemini. You can also set `FLASK_SECRET_KEY` to a long random value and `FLASK_DEBUG=1` for local debugging. The application does not require Gemini to render the dashboard; without a key, it shows a clear unavailable message.

Start the app:

```powershell
python app.py
```

Open `http://127.0.0.1:5000`. Upload `logs/sample.log` to try the dashboard.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The route tests mock Gemini so they do not need network access or an API key. To test live Gemini integration, configure `GEMINI_API_KEY` and run the existing `test_ai.py` manually.

## Project structure

- `analyzer/`: log parsing, severity rules, troubleshooting rules and Gemini integration
- `database/`: SQLite incident storage and history search
- `templates/`, `static/`: dashboard markup, styles and browser assets
- `tests/`: parser, classification, database and Flask route tests
- `uploads/.reports/`: generated report data used by download links

Do not upload logs containing passwords, tokens, API keys or personal data. Rule-based causes and Gemini recommendations are hypotheses and should be checked against system evidence.
