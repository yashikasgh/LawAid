<div align="center">

# ⚖️ LawAid

**AI-powered legal assistance platform for Citizens, Police, and Lawyers**

FIR guidance • BNS legal retrieval (RAG) • Legal document OCR & analysis

![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-000000?logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?logo=mongodb&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

</div>

---

## 📖 Table of Contents

- [About](#-about)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Environment Variables](#-environment-variables)
- [Lawyer Document OCR](#-lawyer-document-ocr)
- [Running with Docker](#-running-with-docker)
- [API Overview](#-api-overview)
- [Evaluation](#-evaluation)

---

## 🧾 About

**LawAid** makes the Indian legal process easier to understand and navigate. It uses a Retrieval-Augmented Generation (RAG) pipeline over the **Bharatiya Nyaya Sanhita (BNS)** to give grounded legal information, helps file and draft **FIRs**, and gives lawyers tools to parse, summarize, and analyze case documents.

> ⚠️ **Disclaimer:** LawAid provides legal *information*, not legal advice. Always consult a qualified lawyer.

---

## ✨ Features

### 👤 Citizen
- AI legal chat grounded in BNS sections
- "Understand" module to explain legal situations in plain language
- Guided complaint / FIR drafting

### 🚓 Police
- Create and manage new FIRs
- AI-assisted FIR drafting and section suggestions
- Exportable FIR PDFs

### 🧑‍⚖️ Lawyer
- Upload case documents (PDF / DOCX / scanned images)
- Multilingual OCR (English + Hindi) with page-by-page processing
- Case summary, timeline, and analysis views

### 🔎 Platform
- BNS search
- Role-based authentication (JWT in HTTP cookies)
- Multi-provider LLM support with fallbacks (Groq, OpenRouter, Gemini)
- Deterministic PII redaction on the main RAG path; some API paths require separate privacy review
- Police transcription accepts pasted text or `.txt`; audio-to-text is not implemented

---

## 🛠 Tech Stack

| Layer      | Technologies |
|------------|--------------|
| Frontend   | Next.js 16, React 19, TypeScript, Tailwind CSS 4, React Query, React Hook Form, Zod, Axios |
| Backend    | FastAPI, SQLAlchemy, Alembic, Pydantic, python-jose, passlib/bcrypt |
| AI / RAG   | ChromaDB, Ollama (`nomic-embed-text`), spaCy, Groq LLM, RapidOCR, Tesseract |
| Databases  | PostgreSQL (SQLite fallback), MongoDB / GridFS (optional); Redis is not used |
| DevOps     | Docker, Docker Compose |

---

## 📂 Project Structure

```
LawAid/
├── ai/                 # AI pipeline
│   ├── chat/           #   Conversational legal assistant
│   ├── fir_engine/     #   FIR generation logic
│   ├── rag/            #   BNS retrieval (RAG)
│   ├── security/       #   Safety / guardrails
├── backend/            # FastAPI service
│   ├── app/
│   │   ├── core/       #   Config, settings
│   │   ├── middleware/
│   │   ├── models/     #   SQLAlchemy models
│   │   ├── routers/    #   auth, chat, fir, police, lawyer_*, complaints
│   │   └── services/   #   Business logic (e.g. document parsing)
│   ├── alembic/        #   DB migrations
│   └── tests/
├── frontend/           # Next.js app
│   ├── app/            #   citizen/, police/, lawyer/, bns-search/, login/, register/
│   ├── components/
│   └── lib/            #   API client
├── evaluation/         # Evaluation scripts
├── shared/             # Shared Docker configs
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- Docker (for PostgreSQL and MongoDB)
- [Ollama](https://ollama.com) with the `nomic-embed-text` model
- (Optional) Tesseract OCR with `eng` and `hin` language packs

### 1. Clone the repository
```bash
git clone https://github.com/yashikasgh/LawAid.git
cd LawAid
```

### 2. Configure environment
```powershell
Copy-Item .env.example .env      # Windows
# cp .env.example .env           # macOS / Linux
```
Set non-placeholder secrets (see [Environment Variables](#-environment-variables)).

### 3. Start databases
```bash
docker compose -f shared/docker/docker-compose.yml up -d
```

### 4. Run the backend
```bash
python -m pip install -r backend/requirements.txt
cd backend
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

### 5. Run the frontend
```powershell
cd frontend
Copy-Item .env.local.example .env.local
npm install
npm run dev
```
App: http://localhost:3000

### 6. Set up the AI pipeline
```bash
python -m pip install -r ai/requirements.txt
python -m spacy download en_core_web_sm
ollama pull nomic-embed-text
```

The RAG pipeline uses deterministic query generation by default. If `en_core_web_sm` is unavailable, entity extraction falls back to deterministic offence/date patterns and evaluation artifacts record that fallback. For optional name redaction, set `LAWAID_PRIVACY_NER_MODE=auto` (the default) or `required`; install the configured model with `python -m spacy download en_core_web_sm`. `required` fails closed if the model cannot load. `LAWAID_PRIVACY_NER_MODEL` can select another installed spaCy NER model, including a multilingual model where available. Identifier regex scrubbing is deterministic; person-name detection is probabilistic and model-dependent.

### Evaluation

```powershell
python -m pip install -r ai/requirements.txt
python -m spacy download en_core_web_sm
python -c "import spacy; spacy.load('en_core_web_sm'); print('en_core_web_sm ready')"
python -m evaluation.dataset_tools
python -m evaluation.run_ablations --generation-mode offline
```

The ablation runner writes separate directories for hybrid, dense, lexical, and exact retrieval, each with RRF on and off. `offline` means the deterministic evaluation baseline and never invokes a live generation provider. Use `--generation-mode live` only when you intend to run the configured provider chain; its records are stored under distinct `*_live` directories. The runner can still execute without the spaCy model through the labeled deterministic entity-extraction fallback. Dense/hybrid retrieval additionally requires the configured local embedding service and indexed Chroma collection. Query and index embeddings must have the same dimension; if Chroma reports a dimension mismatch, do not interpret dense metrics and rebuild the collection with the same embedding model used for retrieval. The runner records failed/unavailable retrieval as N/A, not as a zero score.

Dataset splitting is blocked until each scored case has two annotators, an independent reviewer, approved status, and adjudication notes. The current 30-case pilot has no such tracking metadata, so `python -m evaluation.dataset_tools --split-output evaluation/splits` intentionally refuses to create scored splits.

---

## 🔐 Environment Variables

Key variables from [`.env.example`](.env.example):

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string (SQLite fallback locally) |
| `MONGO_URL` | MongoDB / GridFS for file storage |
| `REDIS_URL` | Reserved optional setting; the backend does not initialize a Redis client |
| `LAWAID_PRIVACY_NER_MODE` | `off`, `auto` (default), or `required`; controls optional spaCy person-name detection. `required` fails closed when the model is unavailable. |
| `LAWAID_PRIVACY_NER_MODEL` | Installed spaCy NER model name; defaults to `en_core_web_sm` (English-focused). |
| `LAWAID_EMBED_TIMEOUT_SECONDS` | Per-query timeout for the Ollama embedding request; defaults to 4 seconds. |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`, `SMTP_USE_TLS` | Optional SMTP configuration required for delivery of FIR approval codes |
| `JWT_SECRET` | Long random secret (32+ chars) |
| `JWT_EXPIRY_HOURS` | Token lifetime |
| `CORS_ORIGINS` | Allowed frontend origins |
| `GROQ_API_KEY` / `GROQ_MODEL` | Primary LLM provider |
| `OPENROUTER_API_KEY`, `GEMINI_API_KEY`, `CEREBRAS_API_KEY` | Optional fallback providers |
| `TESSERACT_LANGUAGES` | OCR languages, e.g. `eng+hin` |
| `DOCUMENT_OCR_DPI` | OCR render DPI (e.g. `300`) |

> 🔒 **Never commit your real `.env` file or API keys.**

---

## 📄 Lawyer Document OCR

- The Docker backend installs Tesseract with English and Hindi trained data.
- For host-based runs, install Tesseract plus the `eng` and `hin` packs, and verify with `tesseract --list-langs`.
- Configure `TESSERACT_LANGUAGES=eng+hin` and optionally `DOCUMENT_OCR_DPI=300` in `.env`.
- Scanned or mixed PDFs are processed page-by-page. If OCR is unavailable, the document is marked **failed** with an actionable error instead of a false "parsed" result.

---

## 🐳 Running with Docker

The root [`docker-compose.yml`](docker-compose.yml) runs the full stack (PostgreSQL, MongoDB, backend, frontend).

```bash
cp .env.example .env
docker compose up --build
```

| Service    | URL / Port               |
|------------|--------------------------|
| Frontend   | http://localhost:3002    |
| Backend    | http://localhost:8000    |
| PostgreSQL | `localhost:5433`         |
| MongoDB    | `localhost:27018`        |

> The backend container reaches **Ollama on your host** via `http://host.docker.internal:11434`, so keep Ollama running locally.

---

## 🔌 API Overview

Routes are available both directly and under the `/api` prefix.

| Router | Purpose |
|--------|---------|
| `auth` | Register, login, `/auth/me` |
| `chat` | AI legal chat |
| `complaints` | Citizen complaints |
| `fir`, `fir_drafts` | FIR creation and drafts |
| `police` | Police workflows |
| `lawyer_documents`, `lawyer_workflow` | Case documents and analysis |

Health checks: `/health`, `/health/db`, `/health/mongo`. Interactive docs at `/docs`.

---

## 📊 Evaluation

The [`evaluation/`](evaluation) folder contains evaluation scripts and exploratory
retrieval artifacts. The official benchmark remains **BLOCKED** pending human and
legal approval and adjudicated labels.

### Exploratory retrieval status

- E1–E3 completed exploratory retrieval runs.
- Step 4F E4 is superseded with invalid score provenance
  (`E4_SCORE_PROVENANCE_INVALID_SUPERSEDED`).
- Step 4H contains the source-aware correction. Live execution is pending local
  preflight and verification. See [Step 4H validation](research/STEP4H_CORRECTED_E4_SCORE_VALIDATION.md).
- These runs do not establish legal accuracy. Relevance metrics remain unavailable.

```bash
python evaluation/run_evaluation.py
python evaluation/evaluate_metrics.py
```

See [`evaluation_report.md`](evaluation/evaluation_report.md) for results.

---


