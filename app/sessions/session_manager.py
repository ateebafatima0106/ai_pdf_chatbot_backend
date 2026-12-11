from datetime import datetime, timezone
from uuid import uuid4

from app.core.config import SESSION_TIMEOUT_MINUTES


class SessionManager:

    def __init__(self):
        self.sessions = {}

    def create_session(self):
        session_id = str(uuid4())

        now = datetime.now(timezone.utc)

        self.sessions[session_id] = {
            "created_at": now,
            "last_activity": now,
            "pdf_name": None,
            "vector_store": None
        }

        return session_id

    def get_session(self, session_id):
        return self.sessions.get(session_id)

    def update_activity(self, session_id):

        session = self.get_session(session_id)

        if session:
            session["last_activity"] = datetime.now(timezone.utc)
            return True

        return False

    def update_pdf_info(self, session_id, pdf_name, collection_name):

        session = self.get_session(session_id)

        if not session:
            return False

        session["pdf_name"] = pdf_name
        session["vector_store"] = collection_name

        self.update_activity(session_id)

        return True

    def delete_session(self, session_id):

        if session_id in self.sessions:
            del self.sessions[session_id]
            return True

        return False

    def get_expired_sessions(self):

        current_time = datetime.now(timezone.utc)

        expired_sessions = []

        for session_id, session_data in self.sessions.items():

            inactive_duration = (
                current_time - session_data["last_activity"]
            )

            if inactive_duration.total_seconds() > (
                SESSION_TIMEOUT_MINUTES * 60
            ):
                expired_sessions.append(session_id)

        return expired_sessions


session_manager = SessionManager()