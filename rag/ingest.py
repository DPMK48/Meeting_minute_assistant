# rag/ingest.py

import re
from langchain_community.document_loaders import PyPDFLoader

def clean_text(text: str) -> str:
    """Cleans raw PDF text by removing noise."""

    # Remove page numbers like "Page 1", "1 of 12", "12/20"
    text = re.sub(r"(Page\s*\d+)|(\d+\s*/\s*\d+)|(\d+\s+of\s+\d+)", "", text, flags=re.IGNORECASE)

    # Remove timestamps like "10:30 AM", "14:55"
    text = re.sub(r"\b\d{1,2}:\d{2}\s*(AM|PM)?\b", "", text, flags=re.IGNORECASE)

    # Remove excessive whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def load_and_clean_pdf(path: str):
    """Loads a PDF and returns cleaned LangChain Document objects."""
    
    loader = PyPDFLoader(path)
    raw_docs = loader.load()

    cleaned_docs = []

    for d in raw_docs:
        cleaned = clean_text(d.page_content)
        d.page_content = cleaned
        cleaned_docs.append(d)

    return cleaned_docs


# Quick manual test
if __name__ == "__main__":
    test_docs = load_and_clean_pdf("data/pdfs/meeting1.pdf")
    print("Sample extracted text:\n")
    print(test_docs[0].page_content[:600])
