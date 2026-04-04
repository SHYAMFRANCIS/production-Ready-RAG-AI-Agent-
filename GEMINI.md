# Project: Production-Ready RAG AI Agent

## Overview
A production-ready Retrieval-Augmented Generation (RAG) agent built with Python, using `uv` for dependency management. The architecture is designed to handle document indexing and conversational AI with a modern stack.

### Technologies
- **Backend API:** [FastAPI](https://fastapi.tiangolo.com/) with [Uvicorn](https://www.uvicorn.org/)
- **Frontend UI:** [Streamlit](https://streamlit.io/)
- **RAG Framework:** [LlamaIndex](https://www.llamaindex.ai/)
- **Vector Database:** [Qdrant](https://qdrant.tech/)
- **Background Workflows:** [Inngest](https://www.inngest.com/)
- **LLM/Embeddings:** [Google Gemini AI](https://ai.google.dev/) via `llama-index-llms-gemini` and `llama-index-embeddings-gemini`
- **Dependency Management:** [uv](https://github.com/astral-sh/uv)

## Architecture
- **API Layer:** FastAPI serves the core logic and provides endpoints for the agent.
- **UI Layer:** Streamlit provides a simple interface for user interaction and debugging.
- **Workflow Layer:** Inngest handles asynchronous tasks such as document processing and indexing to ensure reliability and scalability.
- **Knowledge Base:** LlamaIndex manages the orchestration between data sources, embeddings, and Qdrant.

## Building and Running

### Prerequisites
- [uv](https://github.com/astral-sh/uv) installed.
- Valid API keys for Google Gemini (via AI Studio) and Qdrant (if using managed).

### Setup
```bash
# Install dependencies
uv sync

# Create .env file with necessary keys
# GOOGLE_API_KEY=your_gemini_key
# QDRANT_URL=your_qdrant_url
# QDRANT_API_KEY=your_qdrant_api_key
```

### Running the Project
- **Run Backend (FastAPI):**
  ```bash
  uv run uvicorn main:app --reload
  ```
- **Run Frontend (Streamlit):**
  ```bash
  uv run streamlit run app.py
  ```
- **Run Inngest Dev Server (for local workflows):**
  ```bash
  npx inngest-cli@latest dev
  ```

## Development Conventions
- **Coding Style:** Follow [PEP 8](https://peps.python.org/pep-0008/) and use type hints (MyPy/Pyright compatible).
- **Asynchronicity:** Prefer `async/await` for API endpoints and long-running I/O operations.
- **Environment:** Use a `.env` file for all secrets and configuration.
- **Modularity:** Keep RAG logic, API routes, and UI components in separate modules or directories (e.g., `src/rag`, `src/api`, `src/ui`).
- **Testing:** Use `pytest` for unit and integration tests. (TODO: Add testing directory)


To resume this session: gemini --resume 87b4b289-a2d5-4fc8-b39f-987f9d405c5d   
