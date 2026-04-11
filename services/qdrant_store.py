import logging
import os
from typing import Optional

from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.exceptions import UnexpectedResponse

logger = logging.getLogger(__name__)

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "rag_documents")


class QdrantStore:
    def __init__(
        self,
        url: str = QDRANT_URL,
        api_key: Optional[str] = QDRANT_API_KEY,
        collection_name: str = COLLECTION_NAME,
        vector_size: int = 768,
    ):
        self.collection_name = collection_name
        self.vector_size = vector_size

        self.client = QdrantClient(url=url, api_key=api_key)
        self._ensure_collection()

    def _ensure_collection(self):
        try:
            self.client.get_collection(self.collection_name)
            logger.info(f"Collection '{self.collection_name}' already exists")
        except (UnexpectedResponse, Exception):
            logger.info(f"Creating collection '{self.collection_name}'")
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=self.vector_size,
                    distance=models.Distance.COSINE,
                ),
            )

    def upsert_nodes(self, nodes: list[dict], embeddings: list[list[float]]):
        from uuid import uuid4

        points = [
            models.PointStruct(
                id=str(node.get("id", uuid4())),
                vector=embedding,
                payload={
                    "text": node.get("text"),
                    "metadata": node.get("metadata", {}),
                },
            )
            for node, embedding in zip(nodes, embeddings)
        ]

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )
        logger.info(f"Upserted {len(points)} points to '{self.collection_name}'")

    def search(
        self,
        query_vector: list[float],
        limit: int = 5,
        filter_conditions: Optional[dict] = None,
    ) -> list[dict]:
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit,
            query_filter=filter_conditions,
        )

        return [
            {
                "id": result.id,
                "score": result.score,
                "text": result.payload.get("text"),
                "metadata": result.payload.get("metadata", {}),
            }
            for result in results
        ]


def get_qdrant_store() -> QdrantStore:
    return QdrantStore()
