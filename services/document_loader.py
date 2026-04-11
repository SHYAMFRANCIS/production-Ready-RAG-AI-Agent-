import logging
from pathlib import Path
from typing import Optional

from llama_index.core import Document
from llama_index.readers.file import (
    PDFReader,
    DocxReader,
    PptxReader,
)

logger = logging.getLogger(__name__)


class DocumentLoader:
    def __init__(self):
        self.pdf_reader = PDFReader()
        self.docx_reader = DocxReader()
        self.pptx_reader = PptxReader()

    def load(self, file_path: str, metadata: Optional[dict] = None) -> list[Document]:
        path = Path(file_path)
        suffix = path.suffix.lower()

        logger.info(f"Loading document: {file_path} (type: {suffix})")

        if suffix == ".pdf":
            docs = self.pdf_reader.load_data(file_path)
        elif suffix in [".docx", ".doc"]:
            docs = self.docx_reader.load_data(file_path)
        elif suffix in [".pptx", ".ppt"]:
            docs = self.pptx_reader.load_data(file_path)
        else:
            raise ValueError(f"Unsupported file type: {suffix}")

        for doc in docs:
            doc.metadata = {**(doc.metadata or {}), **(metadata or {})}

        logger.info(f"Loaded {len(docs)} document(s) from {file_path}")
        return docs
