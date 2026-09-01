from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore


def main():

    print("Loading embedding model...")

    embedding_model = EmbeddingModel()

    print("Connecting to ChromaDB...")

    vector_store = VectorStore()

    print(
        f"Documents in database: "
        f"{vector_store.count()}"
    )

    query = "Transformer architecture"

    print(f"\nQuery: {query}")

    query_embedding = embedding_model.embed_text(
        query
    )

    results = vector_store.search(
        query_embedding=query_embedding,
        n_results=5,
    )

    print("\n========== RETRIEVED RESULTS ==========\n")

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    for index, (document, metadata, distance) in enumerate(
        zip(documents, metadatas, distances),
        start=1,
    ):

        print(f"RESULT {index}")
        print("-" * 50)

        print("Page:", metadata["page_number"])
        print("Chunk:", metadata["chunk_index"])
        print("Distance:", distance)

        print("\nText:")
        print(document[:1000])

        print("\n")


if __name__ == "__main__":
    main()