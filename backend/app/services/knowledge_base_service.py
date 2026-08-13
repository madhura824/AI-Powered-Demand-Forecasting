from pathlib import Path

from app.infrastructure.vector_store.chroma_client import ChromaClient
from app.utils.document_processor import (
    extract_text_from_pdf,
    chunk_text
)


class KnowledgeBaseService:

    def __init__(self):

        self.vector_store = ChromaClient()

    def ingest_document(
        self,
        file_path: str,
        document_id: str,
        metadata: dict
    ):

        text = extract_text_from_pdf(file_path)

        chunks = chunk_text(text)

        documents = []
        ids = []
        metadatas = []

        for index, chunk in enumerate(chunks):

            chunk_id = f"{document_id}-chunk-{index}"

            documents.append(chunk)

            ids.append(chunk_id)

            chunk_metadata = {
                **metadata,
                "document_id": document_id,
                "chunk_id": chunk_id
            }

            metadatas.append(chunk_metadata)

        self.vector_store.add_documents(
            documents=documents,
            ids=ids,
            metadatas=metadatas
        )

        return {
            "document_id": document_id,
            "chunks_created": len(chunks)
        }