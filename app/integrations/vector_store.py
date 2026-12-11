import chromadb

from uuid import uuid4


# Ephemeral ChromaDB client.
# Data is held in memory, not persisted to disk.
chroma_client = chromadb.Client()


def create_collection(session_id):

    collection_name = f"pdf_{session_id.replace('-', '')}"

    # Delete existing collection if present
    try:
        chroma_client.delete_collection(
            name=collection_name
        )
    except Exception:
        pass

    chroma_client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}
    )

    return collection_name


def add_documents(
    collection_name,
    chunks,
    embeddings
):

    collection = chroma_client.get_collection(
        name=collection_name
    )

    collection.add(
        ids=[
            str(uuid4()) for _ in chunks
        ],

        documents=[
            chunk["text"] for chunk in chunks
        ],

        embeddings=embeddings,

        metadatas=[
            {
                "page_number": chunk["page_number"]
            }
            for chunk in chunks
        ]
    )


def search_documents(
    collection_name,
    query_embedding,
    top_k=4
):

    collection = chroma_client.get_collection(
        name=collection_name
    )

    total_documents = collection.count()

    if total_documents == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total_documents),
        include=["documents", "metadatas", "distances"]
    )

    documents = []

    for index, text in enumerate(results["documents"][0]):

        documents.append({
            "text": text,
            "page_number": results["metadatas"][0][index]["page_number"],
            "distance": results["distances"][0][index]
        })

    return documents


def delete_collection(collection_name):

    try:
        chroma_client.delete_collection(
            name=collection_name
        )

    except Exception:
        pass