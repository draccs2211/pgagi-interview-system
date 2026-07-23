# PGAGI — AI-Powered Candidate Screening System

An intelligent RAG-based technical interview system that generates dynamic, context-aware interview questions from candidate resumes and role-specific ML knowledge bases.

## System Architecture

```
Frontend (React + Vite)
    ↕  REST API
Backend (FastAPI + Python)
    ├── Resume Parser (pdfplumber + GPT-4o-mini)
    ├── RAG Pipeline (LangChain + ChromaDB + OpenAI Embeddings)
    ├── Question Generator (GPT-4o-mini)
    ├── Session Manager (SQLAlchemy + SQLite)
    └── Report Generator (GPT-4o-mini)
```

## Key Design Decisions

### RAG Pipeline
- **Chunking**: `RecursiveCharacterTextSplitter` with 800-token chunks and 100-token overlap — preserves sentence and paragraph context while keeping chunks retrievable.
- **Embeddings**: `text-embedding-3-small` (OpenAI) — best cost/quality ratio for semantic search over ML textbooks.
- **Vector DB**: ChromaDB with cosine similarity, persistent to disk. Role-filtered retrieval ensures questions stay domain-relevant.
- **Retrieval**: Top-5 chunks per query. Multiple queries per question (candidate skills × role topics) for richer context.

### Question Generation
- Questions are not templated — each is generated fresh from retrieved context + candidate profile.
- Question types rotate: `conceptual → applied → problem-solving → system-design → tradeoffs` based on experience level.
- Previous questions passed to LLM to prevent repetition.
- Source topics tracked per question for traceability.

### Session Management
- All state persisted to SQLite (easy to swap for PostgreSQL via `DATABASE_URL`).
- Full Q&A transcript stored with question type and retrieved context.
- Reports cached after first generation.

---

## Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 18+
- OpenAI API key
- ML books as PDFs (links in assignment)

### 1. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Copy and fill environment variables:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### 2. Knowledge Base Setup

Place PDF books in `knowledge_base/` directory:
```
knowledge_base/
├── ml_mitchell.pdf          # Machine Learning — Tom Mitchell
├── hundred_page_ml.pdf      # The Hundred-Page ML Book — Burkov
├── ml_beginners.pdf         # ML for Absolute Beginners
├── ml_with_python.pdf       # Introduction to ML with Python
└── ml_brownlee.pdf          # Master ML Algorithms — Brownlee
```

Ingest into ChromaDB (run once):
```bash
cd backend
python scripts/ingest_knowledge_base.py
```

### 3. Start Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

API docs available at: http://localhost:8000/docs

### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: http://localhost:5173

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/sessions/create` | Create session, upload resume |
| `GET`  | `/api/v1/interview/{id}/next-question` | Get/generate next question |
| `POST` | `/api/v1/interview/submit-answer` | Submit answer to question |
| `GET`  | `/api/v1/interview/{id}/state` | Get session state + progress |
| `POST` | `/api/v1/reports/{id}/generate` | Generate session report |
| `GET`  | `/api/v1/health` | Health check + KB status |

---

## Interview Flow

1. **Upload** resume PDF + select target role
2. **Parse** — extract text with `pdfplumber`, analyze skills with GPT-4o-mini
3. **Query** — build retrieval queries from candidate skills + role topics
4. **Retrieve** — fetch top-5 relevant chunks from ChromaDB
5. **Generate** — create contextual question via GPT-4o-mini with retrieved context
6. **Interview** — candidate answers in chat UI, repeat for 5 questions
7. **Report** — LLM analyzes full transcript → structured report

---

## Project Structure

```
pgagi-interview-system/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routers
│   │   ├── core/         # Config, database
│   │   ├── models/       # SQLAlchemy models + Pydantic schemas
│   │   └── services/     # Resume, RAG, Question, Report services
│   ├── scripts/          # Knowledge base ingestion
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── pages/        # LandingPage, SetupPage, InterviewPage, ReportPage
│       ├── services/     # Axios API client
│       └── store/        # Zustand state management
└── knowledge_base/       # Place ML PDFs here
```
