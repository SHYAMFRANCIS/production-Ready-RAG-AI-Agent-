import logging
from typing import Optional

from llama_index.core import Document
from llama_index.core.schema import TextNode
from llama_index.core.node_parser import SentenceSplitter

logger = logging.getLogger(__name__)


class TextChunker:
    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
    ):
        self.splitter = SentenceSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    def chunk(self, documents: list[Document]) -> list[TextNode]:
        nodes = self.splitter.get_nodes_from_documents(documents)
        logger.info(f"Created {len(nodes)} chunks from {len(documents)} documents")
        return nodes
