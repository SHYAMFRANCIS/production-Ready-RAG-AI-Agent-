import logging
import os
from typing import Optional

import inngest
import inngest.fast_api
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from services import (
    DocumentLoader,
    TextChunker,
    QdrantStore,
    get_qdrant_store,
    init_ollama,
    embed_texts,
    embed_single_text,
)

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

init_ollama()

inngest_client = inngest.Inngest(
    app_id="rag_app",
    logger=logging.getLogger("uvicorn"),
    is_production=False,
)


async def ingest_document(
    file_path: str,
    metadata: Optional[dict] = None,
) -> dict:
    from llama_index.core import Document
    from llama_index.core.schema import TextNode

    loader = DocumentLoader()
    chunker = TextChunker()

    docs = loader.load(file_path, metadata)
    nodes = chunker.chunk(docs)

    texts = [node.get_content() for node in nodes]
    embeddings = await embed_texts(texts)

    node_dicts = [
        {
            "id": str(node.id_) if hasattr(node, "id_") else str(i),
            "text": node.get_content(),
            "metadata": node.metadata or {},
        }
        for i, node in enumerate(nodes)
    ]

    store = get_qdrant_store()
    store.upsert_nodes(node_dicts, embeddings)

    return {"status": "success", "chunks": len(nodes), "file": file_path}


@inngest_client.create_function(
    fn_id="rag-ingest",
    trigger=inngest.TriggerEvent(event="rag/ingest"),
)
async def rag_ingest(ctx: inngest.Context):
    event_data = ctx.event.data
    file_path = event_data.get("file_path")
    metadata = event_data.get("metadata", {})

    if not file_path:
        return {"status": "error", "message": "file_path required"}

    try:
        result = await ingest_document(file_path, metadata)
        return result
    except Exception as e:
        logger.exception("Ingestion failed")
        return {"status": "error", "message": str(e)}


app = FastAPI()


@app.get("/")
async def root():
    from llama_index.core import Settings

    return {
        "message": "Production-Ready RAG AI Agent",
        "status": "online",
        "llm": Settings.llm.model if hasattr(Settings.llm, "model") else "ollama",
        "embeddings": "ollama (nomic-embed-text)",
    }


from pydantic import BaseModel


class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    conversation_id: Optional[str] = None


class IngestRequest(BaseModel):
    file_path: str
    metadata: Optional[dict] = None


@app.post("/ingest")
async def ingest_endpoint(request: IngestRequest):
    result = await ingest_document(request.file_path, request.metadata)
    return result


@app.post("/query")
async def query_endpoint(request: QueryRequest):
    from llama_index.core import Settings

    llm = Settings.llm
    store = get_qdrant_store()

    query_embedding = await embed_single_text(request.query)
    results = store.search(query_embedding, limit=request.top_k)

    if not results:
        return {"answer": "No relevant documents found.", "sources": []}

    context = "\n\n".join(
        [f"[Source {i + 1}]: {r['text']}" for i, r in enumerate(results)]
    )

    prompt = f"""Based on the following context, answer the question.

Context:
{context}

Question: {query}

Answer:"""

    response = llm.complete(prompt)

    return {
        "answer": str(response),
        "sources": [
            {
                "text": r["text"][:200] + "..." if len(r["text"]) > 200 else r["text"],
                "score": r["score"],
                "metadata": r["metadata"],
            }
            for r in results
        ],
    }


@app.post("/query/stream")
async def query_stream_endpoint(request: QueryRequest):
    from llama_index.core import Settings

    llm = Settings.llm
    store = get_qdrant_store()

    query_embedding = await embed_single_text(request.query)
    results = store.search(query_embedding, limit=request.top_k)

    if not results:
        return {"answer": "No relevant documents found.", "sources": []}

    context = "\n\n".join(
        [f"[Source {i + 1}]: {r['text']}" for i, r in enumerate(results)]
    )

    prompt = f"""Based on the following context, answer the question.

Context:
{context}

Question: {request.query}

Answer:"""

    def stream_response():
        for chunk in llm.stream_complete(prompt):
            yield chunk.delta

    return StreamingResponse(stream_response(), media_type="text/plain")


inngest.fast_api.serve(app, inngest_client, [rag_ingest])
