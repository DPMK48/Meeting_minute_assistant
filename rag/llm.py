# rag/llm.py

import os
from openai import OpenAI
from rag.retriever import retrieve_chunks
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


SYSTEM_PROMPT = """
You are a Meeting Minutes Assistant.
Your job is to answer questions ONLY using information found in the retrieved meeting minutes.
Follow these rules:
- Be concise and factual.
- If the answer is not in the documents, say: "I could not find that in the meeting records."
- Always cite the source (meeting name + page or chunk reference).
"""


def build_context(chunks):
    """
    Convert retrieved chunks into a formatted context string for the LLM.
    """
    context = ""
    for idx, c in enumerate(chunks):
        source = c.metadata.get("source", "Unknown PDF")
        page = c.metadata.get("page", "N/A")

        context += f"\n\n[Source: {source}, Page: {page}, Chunk {idx+1}]\n{c.page_content}"

    return context


def answer_query(query: str):
    """
    Retrieves relevant chunks → sends to LLM → returns final answer.
    """
    try:
        chunks = retrieve_chunks(query)
        
        if not chunks:
            return "I could not find that in the meeting records. The vector store may be empty. Please upload a PDF first."
        
        context = build_context(chunks)

        prompt = f"{SYSTEM_PROMPT}\n\nContext:\n{context}\n\nUser Question: {query}\nAnswer:"

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content
    except Exception as e:
        return f"Error processing query: {str(e)}"

