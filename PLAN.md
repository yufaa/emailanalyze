# Implementation Plan: AI-Powered Construction Lead Analyzer

## Overview

A two-phase project to build an automated system that ingests Polish-language construction emails, extracts structured lead data via LLM, applies routing/priority logic, and integrates with CRMs.

---

## Architecture Decisions

| Layer | MVP | V1.0 |
|-------|-----|------|
| **Backend** | Python + FastAPI | Same + worker queue (Celery/Redis) |
| **Database** | PostgreSQL | Same + full-text search indexes |
| **LLM** | DeepSeek (`deepseek-chat`) via OpenAI-compatible API | Same + prompt versioning + fallback model |
| **Email** | M365 Graph API / Gmail API | Same + IMAP fallback + multiple inboxes |
| **OCR** | None (text PDFs only) | AWS Textract |
| **Geocoding** | None (exact city match) | Google Maps / OSM Nominatim |
| **Frontend** | Minimal CLI logs + JSON output | React dashboard + rule manager |
| **Infra** | Docker Compose | Docker Compose + reverse proxy |

**Rationale for FastAPI + Python:** Native async IO for email polling, rich AI/LLM ecosystem, strong PDF parsing libraries, and straightforward PostgreSQL integration via SQLAlchemy/asyncpg.

---

## Phase 1 — MVP

### Step 1: Project Scaffold & Database Schema
- Initialize FastAPI project with `poetry` or `uv`
- Set up PostgreSQL with SQLAlchemy async models
- Define schema: `processed_emails` (source, subject, body, received_at), `extracted_leads` (investor, city, voivodeship, region, investment_type, contact_name, contact_phone, contact_email, raw_json, confidence, status, created_at)
- Alembic for migrations
- Docker Compose: `app`, `db`, `redis` (for task queue in v1.0, seed now)

### Step 2: Email Retrieval Module
- Implement M365 Graph API connector (OAuth2 device flow / app registration)
- Implement Gmail API connector
- Polling service: fetch unread messages every 10 min
- Extract: subject, body text, sender, received timestamp
- PDF attachment support (text extraction via `PyMuPDF` / `pdfplumber`)
- Mark emails as read after processing

### Step 3: LLM Content Analysis Pipeline
- Build prompt templates for Polish-language construction emails
  - System prompt: entity extraction for investment type, location, investor, contacts
  - Output format: structured JSON schema
- Integration with DeepSeek API via OpenAI-compatible SDK (`deepseek-chat` model)
  - Base URL: `https://api.deepseek.com`
  - Cheaper alternative: ~1/10th the cost of GPT-4o with comparable Polish-language quality
- Response parsing + validation (Pydantic models)
- Retry logic with exponential backoff for rate limits / timeouts
- Polish language prompt engineering & few-shot examples

### Step 4: Priority & Routing Engine
- Rule-based scoring:
  - Investment type weight map (Industrial → HIGH, Residential → MEDIUM, etc.)
  - Threshold → priority label (HIGH / MEDIUM / LOW)
- Voivodeship → Sales Region hardcoded mapping (16 voivodeships → 3–5 regions)
- Attach `priority` and `assigned_region` to each extracted lead

### Step 5: Duplicate Prevention
- Before inserting new lead, query DB: same `investor` + `city` within last 90 days
- If duplicate found: skip insert, log match info, update `last_seen_at`
- Status field: `new`, `duplicate`, `review_required`

### Step 6: Output & Logging
- Store final JSON result in `extracted_leads.raw_json`
- End-to-end audit log: email_id → analysis_id → output
- CLI or simple stdout logs for monitoring during MVP

### Step 7: End-to-End Integration Test
- Process a known set of sample Polish construction emails
- Validate JSON output structure
- Verify duplicate detection
- Measure end-to-end time (< 60s goal)

---

## Phase 2 — V1.0

### Step 8: OCR Integration
- AWS Textract for scanned PDFs and image attachments
- DOCX parsing via `python-docx`
- Fallback chain: extractable text → OCR → flag for manual review

### Step 9: Enhanced AI Analysis
- Expand extraction fields: `square_meters`, `budget`, `number_of_units`, `investment_stage` (Planning / Permitting / Construction)
- Role identification: `architect`, `general_contractor`, `investor` within contact info
- Per-field confidence scoring from LLM
- Low-confidence fields → `review_required` flag on the lead record

### Step 10: Dynamic Rule Manager
- Store priority/routing rules in DB (instead of hardcoded)
- Simple React UI: CRUD for keyword + weight pairs, voivodeship → region mapping
- Rules versioned with effective dates

### Step 11: Advanced Geocoding
- Google Maps Geocoding API or OSM Nominatim
- Resolve ambiguous locations ("near Krakow", "okolice Warszawy")
- Store lat/lng + resolved address alongside original text
- Override voivodeship assignment based on resolved coordinates

### Step 12: Advanced Duplicate Detection
- Fuzzy matching via `pg_trgm` or a dedicated lib (`rapidfuzz` / `textdistance`)
- Match on: investor name similarity (>85%), city, date range (90 days)
- Configurable threshold via rule manager

### Step 13: Webhook & CRM Integration
- Webhook system: on successful lead extraction, POST JSON payload to configured URL
- Retry with exponential backoff (3 attempts)
- Configurable headers & auth (Bearer token, basic auth)
- Salesforce / HubSpot integration templates

### Step 14: Dashboard & Monitoring
- React dashboard with:
  - Processing volume chart (leads/day)
  - Success / error rates
  - Lead distribution by region & priority
  - Recent activity feed
- API endpoints for dashboard data (aggregated queries)

### Step 15: Security & Compliance (GDPR / RODO)
- Data encryption at rest (PostgreSQL `pgcrypto` or column-level encryption)
- Audit trail: full log of email → analysis → output with timestamps
- Data retention policy configurable (auto-purge after N days)
- PII masking in logs
- Environment-based config for secrets (no hardcoded credentials)

### Step 16: Production Hardening
- Background worker with Celery + Redis for async email processing
- Rate limiting & throttling for DeepSeek API (token budgeting, RPM limits)
- Health check endpoints (`/health`, `/readiness`)
- Prometheus metrics + Grafana dashboards (optional)
- Horizontal scaling via multiple worker containers

### Step 17: Testing & QA
- Unit tests for each module (pytest)
- Integration tests with test email accounts
- Load testing (1000+ emails/day simulation)
- Polish language test corpus with known expected outputs
- Manual QA audit script for accuracy measurement

---

## Timeline Estimate

| Phase | Steps | Estimated Effort |
|-------|-------|-----------------|
| MVP | 1–7 | 3–4 weeks |
| V1.0 | 8–17 | 6–8 weeks |
| **Total** | **1–17** | **9–12 weeks** |

---

## File / Module Structure (planned)

```
email-analyzer/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── config.py                # Settings / env vars
│   │   ├── db/
│   │   │   ├── models.py            # SQLAlchemy models
│   │   │   ├── session.py           # async session factory
│   │   │   └── migrations/          # Alembic
│   │   ├── email/
│   │   │   ├── base.py              # Abstract email connector
│   │   │   ├── m365.py              # Microsoft Graph connector
│   │   │   ├── gmail.py             # Gmail API connector
│   │   │   └── imap.py              # IMAP connector (v1.0)
│   │   ├── analysis/
│   │   │   ├── llm_client.py        # OpenAI SDK wrapper
│   │   │   ├── prompts.py           # Prompt templates (PL)
│   │   │   └── parser.py            # Response → Pydantic model
│   │   ├── engine/
│   │   │   ├── priority.py          # Scoring / weighting logic
│   │   │   ├── routing.py           # Voivodeship → Region mapping
│   │   │   └── duplicates.py        # Dedup check
│   │   ├── ocr/                     # (v1.0)
│   │   │   └── textract.py
│   │   ├── geo/                     # (v1.0)
│   │   │   └── geocoder.py
│   │   ├── webhooks/                # (v1.0)
│   │   │   ├── models.py
│   │   │   └── dispatcher.py
│   │   ├── dashboard/               # (v1.0)
│   │   │   └── routes.py
│   │   └── api/
│   │       └── routes.py            # REST endpoints
│   ├── worker/
│   │   └── tasks.py                 # Celery tasks (v1.0)
│   ├── tests/
│   └── Dockerfile
├── frontend/                        # (v1.0)
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── api/
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Key Dependencies

### MVP
- `fastapi`, `uvicorn`, `pydantic`, `pydantic-settings`
- `sqlalchemy[asyncio]`, `asyncpg`, `alembic`
- `openai` (OpenAI-compatible SDK — works with DeepSeek API by setting `base_url`)
- `msal`, `google-api-python-client`, `google-auth-oauthlib`
- `PyMuPDF` (or `pdfplumber`)
- `httpx`

### V1.0 additions
- `celery`, `redis`, `flower`
- `boto3` (AWS Textract)
- `googlemaps` or `httpx` + OSM Nominatim
- `rapidfuzz` or `textdistance`
- `react`, `vite`, `recharts`, `tailwindcss`
- `prometheus-client`
