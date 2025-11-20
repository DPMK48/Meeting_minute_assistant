# rag/retriever.py

from langchain_chroma import Chroma
from rag.embed_store import create_embeddings


def load_vector_store(persist_directory="data/chroma"):
    """Load the existing Chroma vector store."""
    
    embeddings = create_embeddings()

    vectordb = Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings
    )

    return vectordb


def retrieve_chunks(query: str, k: int = 5):
    """
    Returns top-k most relevant chunks for the user's query.
    """
    
    vectordb = load_vector_store()
    results = vectordb.similarity_search(query, k=k)
    
    return results


# Manual test
if __name__ == "__main__":
    samples = retrieve_chunks("Who was assigned tasks?")
    for i, doc in enumerate(samples):
        print(f"\nChunk {i+1}:")
        print(doc.page_content[:300])
