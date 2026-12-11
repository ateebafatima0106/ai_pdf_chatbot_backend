from fastapi import APIRouter
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from app.services.chat_service import answer_question

router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    session_id: str = Field(
        description="ID of the active chat session.",
        examples=["your-session-id"]
    )

    question: str = Field(
        min_length=1,
        max_length=2000,
        description="Question to ask the AI assistant.",
        examples=["Explain how binary search works."]
    )


@router.post(
    "/ask",
    summary="Ask a Question",
    description=(
        "Sends a question to the AI assistant. "
        "The assistant can answer general questions or use an uploaded PDF "
        "when the question is related to its content."
    ),
    response_description="AI-generated answer and relevant PDF sources.",
    responses={
        200: {
            "description": "Answer generated successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Answer generated successfully.",
                        "data": {
                            "answer": "Binary search is an algorithm...",
                            "sources": []
                        }
                    }
                }
            }
        },
        404: {
            "description": "Session not found or expired.",
            "content": {
                "application/json": {
                    "example": {
                        "success": False,
                        "error": {
                            "code": "SESSION_NOT_FOUND",
                            "message": "Session not found or expired."
                        }
                    }
                }
            }
        },
        422: {
            "description": "Invalid request data."
        },
        502: {
            "description": "AI service is temporarily unavailable."
        }
    }
)
async def ask_question(request: ChatRequest):

    result = await run_in_threadpool(
        answer_question,
        request.session_id,
        request.question
    )

    return {
        "success": True,
        "message": "Answer generated successfully.",
        "data": result
    }