# AI-Powered Construction Lead Analyzer

Automated system that ingests Polish-language construction emails, extracts structured lead data via DeepSeek AI, applies priority routing, and detects duplicates.

## Prerequisites

- Python 3.12+
- PostgreSQL (optional, SQLite used by default)
- Gmail or Microsoft 365 account
- DeepSeek API key ([get one here](https://platform.deepseek.com))
- Google Cloud project with Gmail API enabled (for Gmail)

## Setup

```bash
# 1. Clone & enter
cd email-analyzer

# 2. Backend setup
cd backend
python -m venv venv
venv\Scripts\pip install -r requirements.txt

# 3. Configure environment
copy .env.example .env
```

Edit `.env` and set at minimum:
- `DEEPSEEK_API_KEY` — your DeepSeek API key

For Gmail, also set:
- `EMAIL_PROVIDER=gmail`
- `GMAIL_CREDENTIALS_PATH=credentials.json`

Place your Google OAuth `credentials.json` in the `backend/` folder ([how to get it](https://console.cloud.google.com/apis/credentials)).

## Run

```bash
cd backend
venv\Scripts\uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/api/leads` | List extracted leads |
| GET | `/api/emails` | List processed emails |
| POST | `/api/test-analyze` | Test AI analysis with custom text |
| POST | `/api/poll` | Manually trigger email polling |

## Testing

```bash
cd backend
venv\Scripts\pytest tests/ -v
```

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Settings
│   ├── db/                  # Database models & migrations
│   ├── email/               # Gmail/M365 connectors & poller
│   ├── analysis/            # LLM prompts & parsing
│   ├── engine/              # Priority, routing, duplicate logic
│   └── api/                 # REST routes
├── tests/                   # Test suite (19 tests)
├── requirements.txt
└── Dockerfile
```
