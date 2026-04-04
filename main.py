import logging
import os
from fastapi import FastAPI
from dotenv import load_dotenv
import inngest
import inngest.fast_api
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.core import Settings

load_dotenv()


if os.getenv("GOOGLE_API_KEY"):
    
    Settings.llm = GoogleGenAI(model="models/gemini-2.0-flash")
    Settings.embed_model = GoogleGenAIEmbedding(model_name="models/text-embedding-004")


inngest_client = inngest.Inngest(
    app_id="rag_app",
    logger=logging.getLogger("uvicorn"),
    is_production=False,
)

@inngest_client.create_function(
    fn_id="rag-ingest-pdf",
    trigger=inngest.TriggerEvent(event="rag/ingest-pdf")
)
async def rag_ingest_pdf(ctx: inngest.Context):
    
    return {"status": "received", "event": ctx.event.name}

app = FastAPI()

@app.get("/")
async def root():
    return {
        "message": "Production-Ready RAG AI Agent API",
        "status": "online",
        "engine": "Gemini 2.0 Flash (via Google GenAI)"
    }


 inngest.fast_api.serve(app, inngest_client, [rag_ingest_pdf])
