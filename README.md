# AI Customer Email Assistant

The assistant analyzes customer emails and drafts replies for human review. Support teams can use it from a terminal or through a REST API. It never sends email.

**[View the complete source code on the `develop` branch](https://github.com/Hemang71006/AI-Customer-Email-Assistant/tree/develop).** The `main` branch contains only this README.

## Objectives

Help reviewers prioritize urgent requests, find important details quickly and prepare consistent replies that follow company guidelines. Reviewers retain control over the final wording and any commitments to customers.

## Five implemented features

1. **Email analysis** identifies the category, sentiment and urgency, summarizes the request and extracts details such as order numbers.
2. **Reply generation** uses the original email, analysis and company guidelines to draft a subject and body and recommend human review when needed.
3. **Chain composition and error handling** combines both validated results and retries a failed chain once with corrective feedback if its output is invalid.
4. **CLI and human review** lets users select a sample or enter a custom email, then approve, edit or reject the draft locally.
5. **FastAPI integration** exposes email processing and a health check through two HTTP endpoints.

## Architecture and technology

The CLI and API share the same Python `process_email()` workflow. LangChain LCEL connects two Gemini prompts to Pydantic schemas. The second chain receives both the original email and the validated analysis.

```text
CLI or REST API → process_email()
  1. Analyze email → EmailAnalysis
  2. Draft reply   → ReplyDraft
  3. Combine both  → EmailResponse
```

The project uses Python 3.12, Gemini 3.5 Flash-Lite, LangChain, Pydantic and python-dotenv. Uvicorn serves the FastAPI application.

## Setup

With Git and Python 3.12 installed, run these commands in PowerShell to clone the source branch and install dependencies.

```powershell
git clone --branch develop https://github.com/Hemang71006/AI-Customer-Email-Assistant.git
Set-Location AI-Customer-Email-Assistant
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Get an API key from [Google AI Studio](https://aistudio.google.com/apikey) and set these values in your local `.env` file. Keep the key private.

```dotenv
GOOGLE_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

## Run the CLI

```powershell
python -m app.cli
```

Choose a sample or enter a custom email. Type `END` on a separate line to finish a multiline body. Review decisions last only for the current session.

## Run the API

```powershell
uvicorn app.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to try both endpoints.

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Check that the server is running without calling Gemini. |
| `POST /api/v1/emails/process` | Submit nonblank `sender_name`, `subject` and `body` strings to receive the analysis, draft and review recommendation. |

Gemini receives the submitted email content. Use synthetic examples or data you have permission to share. Check each draft for accuracy before using it.
