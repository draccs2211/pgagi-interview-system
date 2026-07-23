# PGAGI AI Interview System

An intelligent RAG-based technical interview system that dynamically generates personalized interview questions from candidate resumes and role-specific ML knowledge bases.

---

## Demo Video

> [Watch Demo Video](#) <!-- Replace with your Loom link -->

---

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend                            │
│              React + Vite + Tailwind CSS                │
│   Landing → Setup → Interview Chat → Report             │
└────────────────────┬────────────────────────────────────┘
                     │ REST API
┌────────────────────▼────────────────────────────────────┐
│                     Backend                             │
│                FastAPI + Python 3.11                    │
│                                                         │
│  ┌──────────────┐ ┌───────────────┐ ┌────────────────┐  │
│  │Resume Parser │ │Session Manager│ │Report Generator│  │
│  └──────────────┘ └───────────────┘ └────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │                 RAG Pipeline                     │    │
│  │   OpenAI Embeddings → ChromaDB → GPT-4o-mini    │    │
│  └─────────────────────────────────────────────────┘    │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                    Data Layer                           │
│      SQLite (Sessions, Q&A)    ChromaDB (Vectors)       │
└─────────────────────────────────────────────────────────┘
```

---

## Key Features

- **Resume-Aware Questions** — Parses candidate resume with pdfplumber, extracts skills, technologies, and domains via GPT-4o-mini, uses them to personalize every question
- **RAG Pipeline** — 4500+ chunks from ML textbooks stored in ChromaDB, retrieved via OpenAI embeddings for grounded question generation
- **Experience Level System** — Intern (4Q), Junior (5Q), Senior (6Q) with different question types and difficulty levels
- **Voice Input (ASR)** — Web Speech API with auto-restart, supports Indian English accent
- **Session Persistence** — Full Q&A transcript stored in SQLite with question type and source topics
- **Structured Report** — Strengths, areas to improve, and overall assessment evaluated against the selected experience level standard
- **Duplicate Report Guard** — Report cached after first generation, no redundant LLM calls

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, Vite, Tailwind CSS, Zustand |
| Backend | FastAPI, Python 3.11, SQLAlchemy (async) |
| LLM | GPT-4o-mini (OpenAI) |
| Embeddings | text-embedding-3-small (OpenAI) |
| Vector DB | ChromaDB (persistent) |
| Database | SQLite via aiosqlite |
| RAG Framework | LangChain |
| PDF Parsing | pdfplumber |

---

## Project Structure

```
pgagi-interview-system/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── sessions.py          # Session creation, resume upload
│   │   │   ├── interview.py         # Question generation, answer submission
│   │   │   ├── reports.py           # Report generation
│   │   │   └── health.py            # Health check, KB ingestion trigger
│   │   ├── core/
│   │   │   ├── config.py            # Environment config (pydantic-settings)
│   │   │   └── database.py          # Async SQLAlchemy setup
│   │   ├── models/
│   │   │   ├── session.py           # SQLAlchemy ORM models
│   │   │   └── schemas.py           # Pydantic request/response schemas
│   │   ├── services/
│   │   │   ├── resume_service.py    # PDF parsing + skill extraction
│   │   │   ├── rag_service.py       # ChromaDB + embeddings + retrieval
│   │   │   ├── question_service.py  # Question generation pipeline
│   │   │   └── report_service.py    # Interview report generation
│   │   └── main.py
│   ├── scripts/
│   │   └── ingest_knowledge_base.py # One-time KB ingestion script
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   └── src/
│       ├── pages/
│       │   ├── LandingPage.jsx
│       │   ├── SetupPage.jsx
│       │   ├── InterviewPage.jsx
│       │   └── ReportPage.jsx
│       ├── services/
│       │   └── api.js               # Axios API client
│       ├── store/
│       │   └── interviewStore.js    # Zustand global state
│       └── hooks/
│           └── useSpeechRecognition.js  # ASR voice input hook
├── knowledge_base/                  # ML PDF books (gitignored after setup)
├── docker-compose.yml
└── README.md
```

---

## Setup Instructions

### Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API key

---

### 1. Clone the Repository

```bash
git clone https://github.com/draccs2211/pgagi-interview-system.git
cd pgagi-interview-system
```

---

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (Mac/Linux)
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Open .env and add your OPENAI_API_KEY
```

---

### 3. Knowledge Base Setup

Download the following PDFs and place them inside the `knowledge_base/` folder with these exact filenames:

| Filename | Book |
|----------|------|
| `MachineLearningTomMitchell.pdf` | Machine Learning — Tom Mitchell |
| `Machine Learning For Absolute Beginners.pdf` | ML for Absolute Beginners |
| `Artificial Intelligence, Machine Learning, and Deep Learning.pdf` | AI, ML & Deep Learning |
| `Introduction to Machine Learning with Python ( PDFDrive.com )-min.pdf` | Intro to ML with Python |
| `Master Machine Learning Algorithms - Discover how they work and Implement Them From Scratch by Jason Brownlee (z-lib.org) (1).pdf` | Master ML Algorithms — Brownlee |

Then run the ingestion script once:

```bash
cd backend
python scripts/ingest_knowledge_base.py
```

This will chunk all PDFs, generate embeddings, and store 4500+ vectors in ChromaDB. Takes 5-10 minutes depending on system speed.

---

### 4. Start Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

API docs available at: http://localhost:8000/docs

Health check: http://localhost:8000/api/v1/health

---

### 5. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend available at: http://localhost:5173

---

## Environment Variables

Create a `.env` file inside the `backend/` folder:

```env
# Required
OPENAI_API_KEY=sk-your-openai-key-here

# Database
DATABASE_URL=sqlite+aiosqlite:///./pgagi_interview.db

# ChromaDB
CHROMA_PERSIST_DIR=./chroma_db
CHROMA_COLLECTION_NAME=interview_knowledge

# LLM
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small

# RAG Settings
CHUNK_SIZE=800
CHUNK_OVERLAP=100
TOP_K_RETRIEVAL=5

# CORS
ALLOWED_ORIGINS=["http://localhost:5173","http://localhost:3000"]

# Debug
DEBUG=false
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/health` | Health check + knowledge base status |
| `POST` | `/api/v1/sessions/create` | Create session, upload resume |
| `GET` | `/api/v1/interview/{id}/next-question` | Get or generate next question |
| `POST` | `/api/v1/interview/submit-answer` | Submit answer to current question |
| `GET` | `/api/v1/interview/{id}/state` | Get session state and progress |
| `POST` | `/api/v1/reports/{id}/generate` | Generate structured interview report |

---

## Interview Flow

```
1. Candidate uploads resume PDF + selects role + selects experience level
                        ↓
2. Backend parses PDF → GPT-4o-mini extracts skills, technologies, domains
                        ↓
3. Build retrieval queries from candidate skills + role-specific topics
                        ↓
4. Query ChromaDB → retrieve top-5 relevant chunks from ML knowledge base
                        ↓
5. GPT-4o-mini generates contextual question grounded in retrieved context
                        ↓
6. Candidate answers via text input or voice (ASR)
                        ↓
7. Answer stored → repeat until all questions answered
                        ↓
8. GPT-4o-mini analyzes full transcript → generates level-aware report
```

---

## Key Design Decisions

### RAG Pipeline Design
- **Chunking Strategy**: `RecursiveCharacterTextSplitter` with 800-token chunks and 100-token overlap. This preserves sentence and paragraph boundaries while keeping chunks small enough for precise semantic retrieval.
- **Embedding Model**: `text-embedding-3-small` chosen for best cost-to-quality ratio for semantic search over ML textbooks.
- **Retrieval**: Top-5 chunks per question retrieved via cosine similarity. Multiple query angles built from candidate skills and role topics to maximize context diversity.
- **Traceability**: Every generated question stores its retrieved context and source topics in the database for full pipeline traceability.

### Experience Level System
- **Intern**: 4 questions, conceptual focus, foundational difficulty
- **Junior**: 5 questions, mix of conceptual and applied, intermediate difficulty
- **Senior**: 6 questions, system-design and tradeoffs focus, advanced difficulty
- Report evaluation is level-aware — a senior candidate giving basic answers is rated poorly against senior standards

### Resume Utilization
- Skills, technologies, and domains extracted via GPT-4o-mini with structured JSON output
- Retrieval queries built directly from candidate's actual tech stack
- Question generation prompt explicitly references candidate background for personalization
- User-selected experience level overrides LLM inference to ensure accuracy

### Session & Data Management
- All state persisted in SQLite — sessions, questions, answers, reports
- Report cached after first generation — prevents duplicate LLM calls on page refresh
- Full Q&A transcript stored with question type and source topics per question

---

## Notes

- Voice input (ASR) works in **Chrome only** — uses Web Speech API
- ChromaDB telemetry warnings in terminal are harmless and can be ignored
- Knowledge base ingestion only needs to be run once after initial setup
- SQLite DB and ChromaDB directory are gitignored — run ingestion script after cloning
