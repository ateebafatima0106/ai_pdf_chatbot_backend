import asyncio
import logging
from app.sessions.session_manager import session_manager

from app.integrations.vector_store import delete_collection

logger = logging.getLogger(__name__)

async def cleanup_sessions():

    while True:

        await asyncio.sleep(60)

        expired_sessions = session_manager.get_expired_sessions()

        deleted_count = 0

        for session_id in expired_sessions:

            session = session_manager.get_session(session_id)

            if not session:
                continue

            collection_name = session.get("vector_store")

            # Delete associated ChromaDB collection
            if collection_name:
                delete_collection(collection_name)

            # Delete session
            session_manager.delete_session(session_id)

            deleted_count += 1

        logger.info(
    "Session cleanup: %s expired session(s) removed.",
    deleted_count
)