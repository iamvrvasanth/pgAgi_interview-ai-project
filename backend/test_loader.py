from rag.loader import load_pdf


PDF_PATH = "knowledge_base/ai_ml/textbook.pdf"


pages = load_pdf(PDF_PATH)

print("Pages extracted:", len(pages))

print("\nFirst page:")
print(pages[0]["text"][:2000])

print("\nPage number:")
print(pages[0]["page_number"])