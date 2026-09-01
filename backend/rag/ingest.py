from rag.loader import load_pdf
from rag.chunker import create_document_chunks
from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore


KNOWLEDGE_SOURCES = [
    {
        "path": "knowledge_base/ai_ml/textbook.pdf",
        "source": "hundred_page_ml_book",
        "role": "ai_ml",
    },
    {
        "path": "knowledge_base/ai_ml/nlp_book.pdf",
        "source": "nlp_book",
        "role": "nlp_transformers",
    },
]


def ingest_knowledge_base():

    all_documents = []

    # ---------------------------------------------------------
    # 1. LOAD PDFs + CREATE CHUNKS
    # ---------------------------------------------------------

    for source_config in KNOWLEDGE_SOURCES:

        print("\n" + "=" * 60)
        print(f"Source: {source_config['source']}")
        print("=" * 60)

        print("1. Loading PDF...")

        pages = load_pdf(source_config["path"])

        print(f"   Pages loaded: {len(pages)}")

        print("2. Creating chunks...")

        documents = create_document_chunks(
            pages,
            chunk_size=1000,
            chunk_overlap=150,
            source=source_config["source"],
            role=source_config["role"],
        )

        print(f"   Chunks created: {len(documents)}")

        all_documents.extend(documents)

    # ---------------------------------------------------------
    # 2. LOAD EMBEDDING MODEL
    # ---------------------------------------------------------

    print("\n" + "=" * 60)
    print("3. Loading embedding model...")
    print("=" * 60)

    embedding_model = EmbeddingModel()

    # ---------------------------------------------------------
    # 3. GENERATE EMBEDDINGS
    # ---------------------------------------------------------

    print("4. Generating embeddings...")

    texts = [
        document["text"]
        for document in all_documents
    ]

    embeddings = embedding_model.embed_documents(texts)

    print(
        f"   Total documents: {len(all_documents)}"
    )

    print(
        f"   Embeddings generated: {len(embeddings)}"
    )

    # ---------------------------------------------------------
    # 4. STORE IN CHROMADB
    # ---------------------------------------------------------

    print("\n" + "=" * 60)
    print("5. Storing in ChromaDB...")
    print("=" * 60)

    vector_store = VectorStore()

    vector_store.add_documents(
        all_documents,
        embeddings,
    )

    print(
        f"   ChromaDB documents: "
        f"{vector_store.count()}"
    )

    print("\nKnowledge base ingestion completed.")


if __name__ == "__main__":
    ingest_knowledge_base()