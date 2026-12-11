from fastapi import APIRouter
from app.sessions.session_manager import session_manager

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.post(
    "",
    summary="Create Session",
    description=(
        "Creates a new temporary chat session. "
        "A session ID is required for chat and PDF upload operations."
    ),
    response_description="Newly created session ID.",
    responses={
        200: {
            "description": "Session created successfully.",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Session created successfully.",
                        "data": {
                            "session_id": "your-session-id"
                        }
                    }
                }
            }
        }
    }
)
def create_session():
    session_id = session_manager.create_session()

    return {
        "success": True,
        "message": "Session created successfully.",
        "data": {
            "session_id": session_id
        }
    }