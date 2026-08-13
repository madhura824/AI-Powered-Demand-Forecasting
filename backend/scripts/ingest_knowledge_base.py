import json
from pathlib import Path

from app.services.knowledge_base_service import (
    KnowledgeBaseService
)


DOCUMENTS_DIR = Path("data/documents")
METADATA_FILE = Path("data/metadata.json")


def load_metadata():

    with open(
        METADATA_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def main():

    service = KnowledgeBaseService()

    metadata = load_metadata()

    pdf_files = list(
        DOCUMENTS_DIR.glob("*.pdf")
    )

    if not pdf_files:

        print("No PDF documents found.")

        return

    for pdf_file in pdf_files:

        file_name = pdf_file.name

        if file_name not in metadata:

            print(
                f"Skipping {file_name}: "
                "metadata not found."
            )

            continue

        document_metadata = metadata[file_name]

        document_metadata["file_name"] = file_name

        result = service.ingest_document(
            file_path=str(pdf_file),
            metadata=document_metadata
        )

        print(
            f"Processed "
            f"{result['document_id']}: "
            f"{result['chunks_created']} chunks"
        )


if __name__ == "__main__":
    main()