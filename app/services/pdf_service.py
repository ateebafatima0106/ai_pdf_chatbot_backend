import fitz
from app.core.exceptions import SessionNotFoundError
from app.sessions.session_manager import session_manager

from app.services.embedding_service import (
    generate_document_embeddings
)

from app.integrations.vector_store import (
    create_collection,
    add_documents,
    delete_collection
)


def extract_text_from_pdf(pdf_bytes: bytes):

    extracted_pages = []

    try:
        pdf_document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        if pdf_document.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        if pdf_document.page_count == 0:
            raise ValueError("PDF contains no pages.")

        for page_number, page in enumerate(pdf_document):

            page_text = page.get_text().strip()

            if page_text:
                extracted_pages.append({
                    "text": page_text,
                    "page_number": page_number + 1
                })

        pdf_document.close()

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError("Invalid or corrupted PDF file.") from exc

    if not extracted_pages:
        raise ValueError(
            "No readable text found in this PDF. "
            "Scanned PDFs require OCR, which is not implemented yet."
        )

    return extracted_pages


def split_text_into_chunks(
    extracted_pages,
    chunk_size=1000,
    overlap=150
):

    chunks = []

    for page in extracted_pages:

        text = page["text"]

        start = 0

        while start < len(text):

            end = start + chunk_size

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "page_number": page["page_number"]
                })

            if end >= len(text):
                break

            start = end - overlap

    return chunks

def process_uploaded_pdf(session_id, pdf_bytes, filename):

    # Check whether the session exists
    session = session_manager.get_session(session_id)

    if not session:
        raise SessionNotFoundError()

    collection_name = None

    try:

        # Step 1: Extract PDF text
        extracted_pages = extract_text_from_pdf(pdf_bytes)

        # Step 2: Split text into chunks
        chunks = split_text_into_chunks(extracted_pages)

        if not chunks:
            raise ValueError("No text chunks could be generated.")

        # Step 3: Generate embeddings
        texts = [
            chunk["text"] for chunk in chunks
        ]

        embeddings = generate_document_embeddings(texts)

        # Step 4: Create a ChromaDB collection
        collection_name = create_collection(session_id)

        # Step 5: Store chunks and embeddings
        add_documents(
            collection_name,
            chunks,
            embeddings
        )

        # Step 6: Attach PDF to the existing session
        session_manager.update_pdf_info(
            session_id,
            filename,
            collection_name
        )

        return {
            "session_id": session_id,
            "filename": filename,
            "total_pages": len(extracted_pages),
            "total_chunks": len(chunks)
        }

    except Exception:

        # Clean up partially created resources
        if collection_name:
            delete_collection(collection_name)

        raise