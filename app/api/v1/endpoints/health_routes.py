from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get(
    "/",
    summary="Welcome",
    description="Welcome endpoint to confirm that the AI PDF Assistant API is accessible.",
    response_description="Welcome message."
)
def home():
    return {
        "message": "Welcome to AI PDF Assistant!"
    }


@router.get(
    "/health",
    summary="Health Check",
    description="Checks whether the backend is running.",
    response_description="Backend health status."
)
def health_check():
    return {
        "status": "Backend is running!"
    }