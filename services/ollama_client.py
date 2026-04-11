import logging
import os
from typing import Optional

from llama_index.core import Settings
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding

logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_LLM_MODEL = os.getenv("OLLAMA_LLM_MODEL", "llama3.2:1b")
OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")


def init_ollama(
    llm_model: str = OLLAMA_LLM_MODEL,
    embed_model: str = OLLAMA_EMBED_MODEL,
):
    Settings.llm = Ollama(
        model=llm_model,
        base_url=OLLAMA_BASE_URL,
        request_timeout=120,
    )
    Settings.embed_model = OllamaEmbedding(
        model_name=embed_model,
        base_url=OLLAMA_BASE_URL,
    )
    logger.info(f"Ollama initialized - LLM: {llm_model}, Embed: {embed_model}")


async def embed_texts(texts: list[str]) -> list[list[float]]:
    embed_model = Settings.embed_model
    embeddings = await embed_model.aget_text_embedding_batch(texts)
    return embeddings


async def embed_single_text(text: str) -> list[float]:
    embed_model = Settings.embed_model
    embedding = await embed_model.aget_text_embedding(text)
    return embedding
