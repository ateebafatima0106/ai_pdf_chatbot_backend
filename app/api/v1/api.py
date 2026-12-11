from fastapi import APIRouter
from app.api.v1.endpoints.session_routes import router as session_router
from app.api.v1.endpoints.health_routes import router as health_router
from app.api.v1.endpoints.document_routes import router as document_router
from app.api.v1.endpoints.chat_routes import router as chat_router


api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(document_router)
api_router.include_router(chat_router)
api_router.include_router(session_router)