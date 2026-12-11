from google.genai import types

from app.core.config import GEMINI_EMBEDDING_MODEL
from app.integrations.gemini_client import gemini_client


def generate_embeddings(texts, task_type):

    embeddings = []

    batch_size = 50

    for start in range(0, len(texts), batch_size):

        batch = texts[start:start + batch_size]

        response = gemini_client.models.embed_content(
            model=GEMINI_EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=768
            )
        )

        if not response.embeddings:
            raise ValueError("Gemini returned no embeddings.")

        if len(response.embeddings) != len(batch):
            raise ValueError("Embedding count does not match input count.")

        for embedding in response.embeddings:
            embeddings.append(embedding.values)

    return embeddings


def generate_document_embeddings(texts):

    return generate_embeddings(
        texts,
        task_type="RETRIEVAL_DOCUMENT"
    )


def generate_query_embedding(question):

    embeddings = generate_embeddings(
        [question],
        task_type="RETRIEVAL_QUERY"
    )

    return embeddings[0]