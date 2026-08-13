import chromadb
from chromadb.utils import embedding_functions


class ChromaClient:

    def __init__(self, persist_directory: str = "./chroma_db"):

        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        self.embedding_function = (
            embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
        )

        self.collection = self.client.get_or_create_collection(
            name="retail_research",
            embedding_function=self.embedding_function
        )

    def add_documents(
        self,
        documents: list[str],
        ids: list[str],
        metadatas: list[dict]
    ):

        self.collection.add(
            documents=documents,
            ids=ids,
            metadatas=metadatas
        )

    def search(
        self,
        query: str,
        n_results: int = 5
    ):

        return self.collection.query(
            query_texts=[query],
            n_results=n_results
        )