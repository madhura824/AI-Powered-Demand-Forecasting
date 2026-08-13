from app.infrastructure.vector_store.chroma_client import (
    ChromaClient
)


class RetrievalService:

    def __init__(self):

        self.vector_store = ChromaClient()

    def retrieve(
        self,
        query: str,
        n_results: int = 5
    ):

        return self.vector_store.search(
            query=query,
            n_results=n_results
        )