import re
import pymupdf


def clean_text(text: str) -> str:
    # Replace non-breaking spaces
    text = text.replace("\xa0", " ")

    # Fix hyphenation caused by line breaks.
    # Example:
    # machine-\nlearning -> machinelearning
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)

    # Replace remaining line breaks with spaces
    text = re.sub(r"\s*\n\s*", " ", text)

    # Collapse multiple spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def load_pdf(file_path: str) -> list[dict]:
    document = pymupdf.open(file_path)

    pages = []

    for page_number, page in enumerate(document, start=1):
        raw_text = page.get_text()

        cleaned_text = clean_text(raw_text)

        if cleaned_text:
            pages.append(
                {
                    "page_number": page_number,
                    "text": cleaned_text,
                }
            )

    document.close()

    return pages