
from sqlalchemy.orm import Session as DBSession

from backend.services.document_service import get_document
from backend.services.llm_service import generate_response
from backend.services.embedding_service import find_similar_chunks


def split_into_chunks(
    text: str,
    chunk_size: int = 1200,
    overlap: int = 200
):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


def answer_document_question(
    document_id: str,
    question: str,
    user_id: str,
    db: DBSession
):

    # Retrieve only the document owned by the logged-in user
    document = get_document(
        document_id,
        user_id,
        db
    )

    if document is None:
        raise ValueError("Document not found.")

    document_content = document["content"]

    # Divide document into smaller chunks
    chunks = split_into_chunks(document_content)

    # Find the most relevant chunks
    relevant_chunks = find_similar_chunks(
        question=question,
        chunks=chunks,
        top_k=4
    )

    if not relevant_chunks:
        raise ValueError(
            "No relevant information found in the document."
        )

    document_context = "\n\n".join(
        item["content"] for item in relevant_chunks
    )

    prompt = f"""
You are Argus, an intelligent AI document assistant.

Answer the user's question using the document excerpts below.

Instructions:
1. Use the supplied excerpts as your primary source.
2. Do not invent information.
3. If the answer is unavailable in the excerpts, clearly say so.
4. Give a clear and structured answer.

DOCUMENT:
{document["filename"]}

RELEVANT EXCERPTS:
{document_context}

USER QUESTION:
{question}
"""

    answer = generate_response(prompt)

    return {
        "document_id": document_id,
        "filename": document["filename"],
        "question": question,
        "answer": answer,
        "chunks_used": len(relevant_chunks),
        "retrieval_method": "semantic_search"
    }
