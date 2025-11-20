# rag/embed_store.py

import os
import glob
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from rag.ingest import load_and_clean_pdf


def chunk_documents(docs):
    """Split cleaned PDF pages into chunks."""
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ".", "!", "?", " "]
    )

    return splitter.split_documents(docs)


def create_embeddings():
    """Return the embedding model."""
    
    embedding_model = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )
    
    return embedding_model


def build_vector_store(pdf_paths, persist_directory="data/chroma"):
    """
    Takes a list of PDF paths, loads + cleans them, chunks them,
    embeds them, and stores them inside ChromaDB.
    
    This function REPLACES the entire vector store with the provided PDFs.
    To include all PDFs, pass all PDF paths or use rebuild_all_pdfs().
    """

    all_docs = []

    # Step 1: Load & clean PDFs
    for path in pdf_paths:
        docs = load_and_clean_pdf(path)
        all_docs.extend(docs)

    # Step 2: Chunk documents
    chunks = chunk_documents(all_docs)

    # Step 3: Embeddings
    embeddings = create_embeddings()

    # Step 4: Store in ChromaDB (this REPLACES existing data)
    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory
    )

    print(f"✅ Vector store created with {len(chunks)} chunks and saved in: {persist_directory}")
    return vectordb


def add_to_vector_store(pdf_paths, persist_directory="data/chroma"):
    """
    Adds new PDFs to the EXISTING vector store without deleting old data.
    """
    import glob
    
    # Load existing vector store
    embeddings = create_embeddings()
    
    try:
        vectordb = Chroma(
            persist_directory=persist_directory,
            embedding_function=embeddings
        )
        print(f"📂 Loaded existing vector store from: {persist_directory}")
    except:
        # If no existing store, create a new one
        print("📂 No existing vector store found. Creating new one.")
        return build_vector_store(pdf_paths, persist_directory)
    
    # Process new PDFs
    all_docs = []
    for path in pdf_paths:
        docs = load_and_clean_pdf(path)
        all_docs.extend(docs)
    
    # Chunk documents
    chunks = chunk_documents(all_docs)
    
    # Add to existing store
    vectordb.add_documents(chunks)
    
    print(f"✅ Added {len(chunks)} new chunks to vector store")
    return vectordb


def rebuild_all_pdfs(pdf_directory="data/pdfs", persist_directory="data/chroma"):
    """
    Rebuilds the vector store from ALL PDFs in the specified directory.
    This REPLACES the entire vector store.
    """
    import glob
    
    pdf_paths = glob.glob(f"{pdf_directory}/*.pdf")
    
    if not pdf_paths:
        print(f"❌ No PDF files found in {pdf_directory}")
        return None
    
    print(f"📄 Found {len(pdf_paths)} PDF file(s):")
    for pdf in pdf_paths:
        print(f"   - {os.path.basename(pdf)}")
    
    print("\n⏳ Building vector store from all PDFs...")
    return build_vector_store(pdf_paths, persist_directory)


# Manual test
if __name__ == "__main__":
    pdfs = [
        "data/pdfs/meeting1.pdf",
        "data/pdfs/meeting2.pdf",
        # add more PDFs here
    ]

    build_vector_store(pdfs)
