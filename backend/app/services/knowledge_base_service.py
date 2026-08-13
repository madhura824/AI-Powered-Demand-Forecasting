from app.infrastructure.vector_store.chroma_client import ChromaClient
from app.utils.document_processor import (
    extract_pages_from_pdf,
    chunk_text
)


class KnowledgeBaseService:

    def __init__(self):
        self.vector_store = ChromaClient()

    def ingest_document(
        self,
        file_path: str,
        metadata: dict
    ):

        pages = extract_pages_from_pdf(file_path)

        documents = []
        ids = []
        metadatas = []

        document_id = metadata["document_id"]

        chunk_index = 0

        for page in pages:

            page_number = page["page_number"]
            page_text = page["text"]

            chunks = chunk_text(page_text)

            for chunk in chunks:

                chunk_id = (
                    f"{document_id}-chunk-{chunk_index}"
                )

                documents.append(chunk)

                ids.append(chunk_id)

                chunk_metadata = {
                    **metadata,
                    "chunk_id": chunk_id,
                    "page_number": page_number
                }

                metadatas.append(chunk_metadata)

                chunk_index += 1

        self.vector_store.add_documents(
            documents=documents,
            ids=ids,
            metadatas=metadatas
        )

        return {
            "document_id": document_id,
            "pages_processed": len(pages),
            "chunks_created": len(documents)
        }