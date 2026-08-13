from pathlib import Path

from app.services.knowledge_base_service import (
    KnowledgeBaseService
)


DOCUMENTS_DIR = Path("data/documents")


def main():

    service = KnowledgeBaseService()

    pdf_files = list(DOCUMENTS_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF documents found.")
        return

    for index, pdf_file in enumerate(pdf_files, start=1):

        document_id = f"DOC-{index:03d}"

        metadata = {
            "title": pdf_file.stem,
            "file_name": pdf_file.name,
            "source_type": "research_paper"
        }

        result = service.ingest_document(
            file_path=str(pdf_file),
            document_id=document_id,
            metadata=metadata
        )

        print(
            f"Processed {document_id}: "
            f"{result['chunks_created']} chunks"
        )


if __name__ == "__main__":
    main()