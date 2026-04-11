# Production-Ready RAG AI Agent

A powerful, production-ready Retrieval-Augmented Generation (RAG) system built with Python. This agent enables intelligent document querying by combining local LLM capabilities with semantic search.

## Features

- **Multi-Format Document Support** - Process PDF, DOCX, and PPTX files
- **Local LLM Integration** - Run queries entirely offline using Ollama
- **Semantic Search** - Find relevant content using vector similarity matching
- **Streaming Responses** - Get real-time streamed answers from the LLM
- **Modern UI** - Interactive Streamlit interface for document management and chat
- **Background Processing** - Async document ingestion via Inngest
- **Persistent Vector Storage** - Qdrant-powered vector database for fast retrieval

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend API | FastAPI + Uvicorn |
| UI Framework | Streamlit |
| LLM Engine | Ollama (local) |
| Vector Database | Qdrant |
| Task Queue | Inngest |
| Document Framework | LlamaIndex |
| Package Manager | uv |

## Prerequisites

- Python 3.13+
- [Ollama](https://ollama.com/) installed
- Docker (for Qdrant)

## Quick Start

### 1. Install Dependencies

```bash
uv sync
```

### 2. Pull Models

```bash
ollama pull llama3.2:1b
ollama pull nomic-embed-text
```

### 3. Start Services

```bash
# Terminal 1: Ollama
ollama serve

# Terminal 2: Qdrant
docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

### 4. Run the Application

```bash
# Backend API
uv run uvicorn main:app --reload

# Frontend UI (separate terminal)
uv run streamlit run app.py
```

### 5. (Optional) Start Inngest Dev Server

```bash
npx inngest-cli@latest dev
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_LLM_MODEL` | `llama3.2:1b` | LLM model name |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | Text vectorization model |
| `QDRANT_URL` | `http://localhost:6333` | Qdrant server URL |
| `QDRANT_API_KEY` | - | Qdrant API key |
| `QDRANT_COLLECTION` | `rag_documents` | Collection name |

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/ingest` | POST | Ingest a document |
| `/query` | POST | Query documents |
| `/query/stream` | POST | Query with streaming response |

### Example: Ingest a Document

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"file_path": "/path/to/document.pdf"}'
```

### Example: Query Documents

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is this document about?", "top_k": 5}'
```

## Project Structure

```
├── app.py              # Streamlit UI
├── main.py             # FastAPI application
├── services/           # Core services
│   ├── document_loader.py
│   ├── text_chunker.py
│   ├── qdrant_store.py
│   └── ollama_client.py
├── .env                # Environment variables
└── pyproject.toml      # Project configuration
```

## System Requirements

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| RAM | 8 GB | 16 GB |
| Storage | 10 GB | 20 GB |
| OS | Linux/macOS | Linux/macOS/Windows |

## License

GNU General Public License v3.0 (GPL-3.0)
