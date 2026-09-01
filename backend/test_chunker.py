from rag.loader import load_pdf
from rag.chunker import create_document_chunks


PDF_PATH = "knowledge_base/ai_ml/textbook.pdf"


pages = load_pdf(PDF_PATH)

documents = create_document_chunks(
    pages,
    chunk_size=1000,
    chunk_overlap=150,
)


print("Pages:", len(pages))
print("Chunks:", len(documents))

print("\nFirst chunk:")
print(documents[0]["text"])

print("\nMetadata:")
print(documents[0]["metadata"])