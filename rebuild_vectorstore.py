#!/usr/bin/env python3
"""
Script to rebuild the vector store from all PDFs in the data/pdfs folder.
Run this whenever you add new PDFs manually to the folder.
"""

from rag.embed_store import rebuild_all_pdfs

def main():
    try:
        rebuild_all_pdfs()
        print("\n✅ Vector store successfully rebuilt!")
        print("You can now query your documents in the Chainlit app.")
    except Exception as e:
        print(f"\n❌ Error building vector store: {str(e)}")

if __name__ == "__main__":
    main()
