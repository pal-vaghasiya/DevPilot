# 🚀 DevPilot — RAG-Based AI Software Engineering Assistant

An AI-powered assistant that ingests entire GitHub repositories and answers engineering questions using **Retrieval-Augmented Generation (RAG)**.

Ask questions like:
- *"Where is authentication handled?"*
- *"Why is this API returning 500?"*
- *"Add pagination to the users endpoint."*
- *"Generate tests for the user service."*

## Architecture

```
GitHub Repository
       ↓
  Code Parser (walks files, filters binaries)
       ↓
  Chunker (200-line overlapping chunks)
       ↓
  Embeddings (OpenAI text-embedding-3-small)
       ↓
  Vector DB (FAISS — in-process, persisted to disk)
       ↓
  Retriever (top-k similarity search)
       ↓
  LLM (OpenAI gpt-4o-mini with context-aware prompting)
       ↓
  Answer + Source References
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + Vite |
| Backend | FastAPI (Python 3.11) |
| Database | PostgreSQL 15 |
| Vector Store | FAISS |
| AI | OpenAI API (embeddings + chat) |
| Containerization | Docker Compose |

## Features

- ✅ Repository ingestion via GitHub URL
- ✅ Code parsing (30+ file types supported)
- ✅ Intelligent chunking with overlap
- ✅ OpenAI embeddings + FAISS vector search
- ✅ RAG pipeline with context-aware prompting
- ✅ 5 interaction modes: General, Explain, Debug, Document, Test
- ✅ Source file references in answers
- ✅ Markdown + syntax highlighted responses
- ✅ Background ingestion with live status updates
- ✅ Dark glassmorphism UI

## Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & Docker Compose
- An [OpenAI API Key](https://platform.openai.com/api-keys)

### 1. Clone & Configure

```bash
git clone https://github.com/your-username/DevPilot.git
cd DevPilot

# Create your environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

### 2. Run with Docker

```bash
docker-compose up --build
```

This starts:
- **Frontend** → http://localhost:3000
- **Backend API** → http://localhost:8000
- **PostgreSQL** → localhost:5432

### 3. Use DevPilot

1. Open http://localhost:3000
2. Click **"Add Repository"**
3. Paste a GitHub URL (e.g., `https://github.com/tiangolo/fastapi`)
4. Wait for ingestion to complete (status: cloning → parsing → embedding → ready)
5. Start asking questions!

## Local Development (without Docker)

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL=postgresql://devpilot:devpilot123@localhost:5432/devpilot
export OPENAI_API_KEY=sk-your-key

# Run
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run (proxies API to localhost:8000)
npm run dev
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check |
| `POST` | `/api/repos` | Add repository |
| `GET` | `/api/repos` | List repositories |
| `GET` | `/api/repos/{id}` | Get repository details |
| `DELETE` | `/api/repos/{id}` | Delete repository |
| `POST` | `/api/chat` | Send question (RAG) |

### Chat Request Example

```json
{
  "question": "Where is authentication handled?",
  "repo_id": 1,
  "mode": "general"
}
```

**Modes**: `general`, `explain`, `debug`, `document`, `test`

## Project Structure

```
DevPilot/
├── docker-compose.yml
├── .env.example
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py              # FastAPI app
│       ├── config.py            # Settings
│       ├── database.py          # SQLAlchemy
│       ├── models.py            # DB models
│       ├── schemas.py           # Pydantic schemas
│       ├── routers/
│       │   ├── health.py        # Health check
│       │   ├── repos.py         # Repository CRUD
│       │   └── chat.py          # RAG chat
│       └── services/
│           ├── github_service.py    # Git clone
│           ├── parser_service.py    # File parsing
│           ├── chunker_service.py   # Code chunking
│           ├── embedding_service.py # OpenAI embeddings
│           ├── vector_store.py      # FAISS index
│           ├── llm_service.py       # OpenAI chat
│           └── rag_service.py       # RAG pipeline
│
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    ├── package.json
    └── src/
        ├── App.jsx
        ├── index.css
        ├── api/client.js
        └── components/
            ├── Sidebar.jsx
            ├── ChatPanel.jsx
            ├── RepoManager.jsx
            └── MessageBubble.jsx
```

## License

MIT
