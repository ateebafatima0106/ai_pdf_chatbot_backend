from fastapi import APIRouter, UploadFile, File, HTTPException
from starlette.concurrency import run_in_threadpool

from app.core.config import MAX_PDF_SIZE_MB
from app.core.exceptions import InvalidPDFError
from app.services.pdf_service import process_uploaded_pdf

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post(
    "/upload",
    summary="Upload PDF",
    description=(
        "Uploads and processes a PDF document for the current session. "
        "The extracted text is divided into chunks and stored in a "
        "temporary vector store for PDF-related questions. "
        f"Maximum file size: {MAX_PDF_SIZE_MB} MB."
    ),
    response_description="PDF processing information.",
    responses={
        200: {
            "description": "PDF uploaded and processed successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "PDF uploaded and processed successfully.",
                        "data": {
                            "session_id": "your-session-id",
                            "filename": "example.pdf",
                            "total_pages": 10,
                            "total_chunks": 13
                        }
                    }
                }
            }
        },
        400: {
            "description": "Invalid PDF file or empty upload."
        },
        404: {
            "description": "Session not found or expired."
        },
        413: {
            "description": "PDF file exceeds the maximum allowed size."
        },
        422: {
            "description": "Invalid request data."
        }
    }
)
async def upload_pdf(
    session_id: str,
    file: UploadFile = File(
        ...,
        description="PDF document to upload."
    )
):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    if file.content_type not in (
        "application/pdf",
        "application/octet-stream"
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid file content type."
        )

    pdf_bytes = await file.read(
        MAX_PDF_SIZE_MB * 1024 * 1024 + 1
    )

    if len(pdf_bytes) > MAX_PDF_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail=f"PDF size cannot exceed {MAX_PDF_SIZE_MB} MB."
        )

    if not pdf_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF is empty."
        )

    try:
        result = await run_in_threadpool(
            process_uploaded_pdf,
            session_id,
            pdf_bytes,
            file.filename
        )

        return {
            "success": True,
            "message": "PDF uploaded and processed successfully.",
            "data": result
        }

    except ValueError as exc:
        raise InvalidPDFError(str(exc)) from exc