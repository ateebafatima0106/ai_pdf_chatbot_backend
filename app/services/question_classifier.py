from app.integrations.gemini_client import gemini_client

from app.core.config import GEMINI_CLASSIFIER_MODEL


def classify_question(question, relevant_chunks):

    # Prepare PDF context
    context = "\n\n".join(
        [
            chunk["text"]
            for chunk in relevant_chunks
        ]
    )

    prompt = f"""
You are a question relevance classifier.

Determine whether the user's question can be
meaningfully answered using the provided PDF context.

Return ONLY one word:

PDF
or
GENERAL

Rules:

1. Return PDF if the context contains useful information
   to answer the user's question.

2. Return GENERAL if the context does not contain
   useful information to answer the question.

3. Sharing a similar topic is not enough.
   The actual information must be available.

4. Questions about unrelated subjects, general knowledge,
   and calculations should be classified as GENERAL
   unless the PDF contains the required information.

PDF CONTEXT:

{context}

USER QUESTION:

{question}

CLASSIFICATION:
"""

    response = gemini_client.models.generate_content(
        model=GEMINI_CLASSIFIER_MODEL,
        contents=prompt
    )

    classification = response.text

    if not classification:
        raise ValueError(
            "Gemini classifier returned an empty response."
        )

    classification = classification.strip().upper()

    if classification not in ["PDF", "GENERAL"]:
        raise ValueError(
            f"Invalid classification returned: {classification}"
        )

    return classification