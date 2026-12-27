# AI Customer Email Assistant

The assistant analyzes customer emails and drafts replies for human review. Support teams can use it from a terminal or through a REST API. It never sends email.

## Features

1. **Email analysis** identifies the category, sentiment and urgency, summarizes the request and extracts details such as order numbers.
2. **Reply generation** uses the original email, analysis and company guidelines to draft a subject and body and recommend human review when needed.
3. **Chain composition and error handling** combines both validated results and retries a failed chain once with corrective feedback if its output is invalid.
4. **CLI and human review** lets users select a sample or enter a custom email, then approve, edit or reject the draft locally.
5. **FastAPI integration** exposes email processing and a health check through two HTTP endpoints.
6. **Guardrails and token management** screen inputs and generated content and check the token budget before each generation attempt.

## Architecture and technology

The CLI and API share the same Python `process_email()` workflow. LangChain LCEL connects two Gemini prompts to Pydantic schemas. The second chain receives both the original email and the validated analysis.

```text
CLI or FastAPI
      ↓
process_email() → Validate and screen the email
      ↓
Budget check → Analysis chain → Validate EmailAnalysis
      ↓
Budget check → Reply chain → Validate ReplyDraft and review flag
      ↓
EmailResponse → CLI review or API caller
```

The project uses Python 3.12, Gemini 3.5 Flash-Lite, LangChain, Pydantic and python-dotenv. Uvicorn serves the FastAPI application.

## Project structure

```text
app/          CLI, FastAPI and configuration
data/         Sample emails and company guidelines
models/       Gemini client and Pydantic schemas
prompts/      Analysis and reply templates
utils/        Guardrails and token management
workflows/    Chains, corrective retries and orchestration
.env.example  Configuration template
requirements.txt
```

## Setup

With Git and Python 3.12 installed, run these commands in PowerShell.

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
CONTEXT_TOKEN_BUDGET=1048576
TOKEN_BUDGET_PERCENT=30
MAX_OUTPUT_TOKENS=1024
```

## Guardrails and token management

The workflow rejects blank fields, recognizable credentials and obvious attempts to override instructions or extract secrets. It checks generated content for leaks and drafts for blank fields and unsupported commitments. Refunds and high-urgency cases require a review flag. A second invalid output stops processing.

Each request, including a retry, can use up to **30%** of the configured context budget by default. The application caps the context at Gemini's reported input limit. With the defaults, `int(1048576 × 0.30)` allows **314,572 tokens** per request.

Gemini counts the rendered messages and serialized schema as text. The application adds a 64-token margin and reserves 1,024 output tokens. This is an estimate because Gemini formats structured requests separately. Counting uses a network request without generating a reply. Over-budget requests are rejected without truncating the email.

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

Example request for `POST /api/v1/emails/process`

```json
{
  "sender_name": "Hemang",
  "subject": "Duplicate payment",
  "body": "I was charged twice for order ORD-1234."
}
```

The API returns HTTP 422 for invalid or blocked input, 413 for a budget violation, 502 for repeated output failures, 503 for service or configuration errors and 504 for timeouts.

## Human review and limitations

Review every draft for accuracy and commitments, even when `needs_human_review` is false. Pattern checks can miss attacks or invented facts and may block legitimate text. API callers handle their own review.

Gemini receives email content for counting and generation. Use synthetic examples or data you have permission to share. The API has no authentication, so keep the development server local.
