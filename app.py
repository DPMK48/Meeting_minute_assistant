import chainlit as cl
import os
import shutil
from rag.embed_store import rebuild_all_pdfs
from rag.llm import answer_query

# Folder where PDFs will be saved
PDF_UPLOAD_DIR = "data/pdfs"
os.makedirs(PDF_UPLOAD_DIR, exist_ok=True)


@cl.on_chat_start
async def start():
    await cl.Message(
        content=(
            "👋 Welcome! Upload one or more PDF files containing your meeting minutes.\n\n"
            "After processing, you can ask any question and I will answer from the documents."
        )
    ).send()


@cl.on_message
async def handle_message(message: cl.Message):
    """
    Handles:
    1. File uploads (PDFs)
    2. User questions
    """

    # -------------------------------
    # 1. Handle PDF uploads
    # -------------------------------
    if message.elements:
        pdf_paths = []

        for el in message.elements:
            # Only process PDF files
            if el.mime and "pdf" in el.mime:
                pdf_path = os.path.join(PDF_UPLOAD_DIR, el.name)

                try:
                    # Try to read from el.path (Chainlit stores uploaded files temporarily)
                    if hasattr(el, 'path') and el.path:
                        # Copy from temporary path to our PDFs directory
                        shutil.copy(el.path, pdf_path)
                    elif hasattr(el, 'content') and el.content:
                        # Fallback: read from content if available
                        with open(pdf_path, "wb") as f:
                            f.write(el.content)
                    else:
                        await cl.Message(
                            content=f"❌ Failed to read `{el.name}`. Could not access file content."
                        ).send()
                        continue

                    pdf_paths.append(pdf_path)
                    
                except Exception as e:
                    await cl.Message(
                        content=f"❌ Error saving `{el.name}`: {str(e)}"
                    ).send()
                    continue

        if pdf_paths:
            # Build vector store from ALL PDFs (including newly uploaded ones)
            try:
                await cl.Message(content="⏳ Processing PDFs and rebuilding vector store from all documents...").send()
                rebuild_all_pdfs()
                await cl.Message(
                    content=f"✅ Successfully processed and indexed all PDF files! You can now ask questions."
                ).send()
            except Exception as e:
                await cl.Message(
                    content=f"❌ Error processing PDFs: {str(e)}"
                ).send()
            return

    # -------------------------------
    # 2. Handle user questions
    # -------------------------------
    question = message.content.strip()
    if not question:
        await cl.Message(content="Please type a question.").send()
        return

    response = answer_query(question)
    await cl.Message(content=response).send()
