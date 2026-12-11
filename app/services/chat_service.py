from app.core.exceptions import SessionNotFoundError,AIServiceError
from app.sessions.session_manager import session_manager
from app.services.question_classifier import classify_question
from app.services.embedding_service import (
    generate_query_embedding
)

from app.integrations.vector_store import (
    search_documents
)

from app.integrations.gemini_client import gemini_client

from app.core.config import GEMINI_CHAT_MODEL

import time

from google.genai.errors import ServerError

import logging

logger = logging.getLogger(__name__)

def generate_answer_with_retry(prompt, max_retries=3):

    for attempt in range(max_retries):

        try:
            response = gemini_client.models.generate_content(
                model=GEMINI_CHAT_MODEL,
                contents=prompt
            )

            return response

        except ServerError as exc:

            if exc.code != 503 or attempt == max_retries - 1:
                raise AIServiceError() from exc

            wait_time = 2 ** (attempt + 1)

            logger.warning(
    "Gemini temporarily unavailable. Retrying in %s seconds.",
    wait_time
)

            time.sleep(wait_time)

        except Exception as exc:

            raise AIServiceError() from exc


# NORMAL AI CHAT

def answer_general_question(question):

    prompt = f"""
You are a helpful AI assistant.

Answer the user's question clearly and accurately.

USER QUESTION:

{question}
"""

    response = generate_answer_with_retry(prompt)

    answer = response.text

    if not answer:
        raise ValueError("Gemini returned an empty response.")

    return {
        "answer": answer,
        "sources": []
    }


def answer_pdf_question(question, relevant_chunks):

    if not relevant_chunks:
        raise ValueError("No relevant PDF content found.")

    # Prepare PDF context
    context = "\n\n".join(
        [
            f"Page {chunk['page_number']}:\n{chunk['text']}"
            for chunk in relevant_chunks
        ]
    )

    prompt = f"""
You are an AI PDF assistant.

Answer the user's question using ONLY the provided PDF context.

Rules:
1. Do not invent information.
2. If the answer is not available in the context, clearly say so.
3. Give clear and understandable answers.
4. Mention relevant page numbers when possible.

PDF CONTEXT:

{context}

USER QUESTION:

{question}
"""

    response = generate_answer_with_retry(prompt)

    answer = response.text

    if not answer:
        raise ValueError("Gemini returned an empty response.")

    return {
        "answer": answer,
        "sources": [
            {
                "page_number": chunk["page_number"]
            }
            for chunk in relevant_chunks
        ]
    }


# MAIN CHAT FUNCTION

def answer_question(session_id, question):

    # Step 1: Retrieve session
    session = session_manager.get_session(session_id)

    if not session:
        raise SessionNotFoundError()

    # Step 2: Check whether a PDF is attached
    collection_name = session["vector_store"]

    if collection_name:

        # Step 3: Generate question embedding
        query_embedding = generate_query_embedding(question)

        # Step 4: Retrieve relevant PDF chunks
        relevant_chunks = search_documents(
            collection_name,
            query_embedding,
            top_k=4
        )

        logger.info(
    "PDF retrieval completed. Question: %s | Distances: %s",
    question,
    [chunk["distance"] for chunk in relevant_chunks]
)

        # Step 5: Classify the question
        if relevant_chunks:
            classification = classify_question(
                question,
                relevant_chunks
            )
        else:
            classification = "GENERAL"

        logger.info(
    "Question classified as: %s",
    classification
)

        # Step 6: Generate answer using the appropriate method
        if classification == "PDF":

            result = answer_pdf_question(
                question,
                relevant_chunks
            )

        else:

            result = answer_general_question(question)

    else:

        # No PDF attached: normal AI chat
        result = answer_general_question(question)

    # Step 7: Update session activity
    session_manager.update_activity(session_id)

    return result
