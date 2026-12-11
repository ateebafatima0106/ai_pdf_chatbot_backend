import asyncio
from contextlib import asynccontextmanager
from app.core.logging_config import setup_logging
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
import logging
from app.api.v1.api import api_router
from app.core.exception_handlers import (
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler,
    app_exception_handler
)
from app.core.exceptions import AppException
from app.tasks.session_cleanup import cleanup_sessions

logger = logging.getLogger(__name__)
@asynccontextmanager
async def lifespan(app: FastAPI):

    cleanup_task = asyncio.create_task(cleanup_sessions())

    logger.info("Background session cleanup started.")

    yield

    cleanup_task.cancel()

    try:
        await cleanup_task

    except asyncio.CancelledError:
        logger.info("Background session cleanup stopped.")

setup_logging()

app = FastAPI(
    title="AI PDF Assistant API",
    description="""
    # AI PDF Assistant API

    Backend API for an AI-powered PDF chatbot.

    ## Features

    - Temporary chat session management.
    - PDF document uploading and processing.
    - AI-powered general question answering.
    - PDF-based question answering.
    - Automatic session cleanup after expiration.

    ## How to use

    1. Create a session using the Sessions endpoint.
    2. Optionally upload a PDF using the Documents endpoint.
    3. Ask questions using the Chat endpoint.
    4. You can also use general AI chat without uploading a PDF.

    **Note:** Sessions and uploaded PDF data are temporary.
    """,
    version="1.0.0",
    openapi_tags=[
        {
            "name": "Health",
            "description": "Backend availability and health checks."
        },
        {
            "name": "Sessions",
            "description": "Create temporary chat sessions."
        },
        {
            "name": "Documents",
            "description": "Upload and process PDF documents."
        },
        {
            "name": "Chat",
            "description": "Ask general or PDF-related questions."
        }
    ],
    lifespan=lifespan
)


app.add_exception_handler(
    HTTPException,
    http_exception_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.add_exception_handler(
    Exception,
    general_exception_handler
)

app.add_exception_handler(
    AppException,
    app_exception_handler
)


app.include_router(
    api_router,
    prefix="/api/v1"
)