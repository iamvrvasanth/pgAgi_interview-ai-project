import os

import chromadb


def _writable_directory(path: str) -> str:
    try:
        os.makedirs(path, exist_ok=True)
        probe = os.path.join(path, ".write_test")
        with open(probe, "w", encoding="utf-8") as handle:
            handle.write("ok")
        os.remove(probe)
        return path
    except OSError:
        fallback = "/tmp/chroma_db"
        os.makedirs(fallback, exist_ok=True)
        return fallback


class VectorStore:
    def __init__(
        self,
        persist_directory: str = "./chroma_db",
        collection_name: str = "ai_ml_knowledge",
    ):
        self.client = chromadb.PersistentClient(
            path=_writable_directory(persist_directory)
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name
        )

    def add_documents(
        self,
        documents: list[dict],
        embeddings: list[list[float]],
    ):
        ids = []
        texts = []
        metadatas = []

        for index, document in enumerate(documents):
            metadata = document["metadata"]
            document_id = (
                f"{metadata['source']}_"
                f"{metadata['page_number']}_"
                f"{metadata['chunk_index']}_"
                f"{index}"
            )
            ids.append(document_id)
            texts.append(document["text"])
            metadatas.append(metadata)

        self.collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def count(self) -> int:
        return self.collection.count()

    def search(
        self,
        query_embedding: list[float],
        n_results: int = 5,
    ):
        if self.collection.count() == 0:
            return {
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]],
            }

        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
        )
