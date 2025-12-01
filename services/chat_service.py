import logging

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(self, db, chat_history_model):
        self.db = db
        self.ChatHistory = chat_history_model

    def get_recent_history(self, session_id: str, limit: int = 4):
        """Retrieve recent chat messages for a session"""
        try:
            messages = self.ChatHistory.query.filter_by(session_id=session_id)\
                .order_by(self.ChatHistory.created_at.desc())\
                .limit(limit)\
                .all()
            return list(reversed(messages))
        except Exception as e:
            logger.error(f"Failed to retrieve chat history: {e}")
            return []

    def get_history_as_text(self, session_id: str) -> str:
        """Format chat history as text for LLM prompt"""
        messages = self.get_recent_history(session_id)
        if not messages:
            return "No previous history."
        return "\n".join([f"{msg.role}: {msg.message}" for msg in messages])

    def save_interaction(self, session_id: str, user_text: str, assistant_text: str):
        """Save both user and assistant messages in a single transaction"""
        try:
            self.db.session.add(self.ChatHistory(
                session_id=session_id,
                role="user",
                message=user_text
            ))
            self.db.session.add(self.ChatHistory(
                session_id=session_id,
                role="assistant",
                message=assistant_text
            ))
            self.db.session.commit()
        except Exception as e:
            self.db.session.rollback()
            logger.error(f"Failed to save chat interaction: {e}")
