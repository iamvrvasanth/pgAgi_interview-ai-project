def chunk_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> list[str]:

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be smaller than chunk_size"
        )

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - chunk_overlap

    return chunks


def create_document_chunks(
    pages: list[dict],
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
    source: str = "hundred_page_ml_book",
    role: str = "ai_ml",
) -> list[dict]:

    documents = []

    for page in pages:
        page_number = page["page_number"]
        page_text = page["text"]

        chunks = chunk_text(
            page_text,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

        for chunk_index, chunk in enumerate(chunks, start=1):

            documents.append(
                {
                    "text": chunk,
                    "metadata": {
                        "source": source,
                        "role": role,
                        "page_number": page_number,
                        "chunk_index": chunk_index,
                    },
                }
            )

    return documents