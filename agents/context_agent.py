import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class ContextAgent:
    """
    Maintains session context and history, enabling Jarvis to understand
    user intent consecutively across multiple interactions.
    """
    def __init__(self, max_context_window: int = 10):
        # Dictionary to store session history mapping session_id -> list of context entries
        self._sessions: Dict[str, List[Any]] = {}
        # Maximum number of history steps retained per session
        self.max_context_window = max_context_window

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Asynchronous interface method expected by the Supervisor.
        Handles dynamic context routing.
        """
        action = task.get("action", "")
        # Payload can be any string or structured data dictionary passed by the user
        payload = task.get("payload")
        session_id = task.get("session_id", "default")
        
        if action == "update_context":
            self.update_context(payload, session_id)
            return {"status": "success", "message": "Context window updated."}
            
        elif action == "get_context":
            context = self.get_context(session_id)
            return {"status": "success", "context": context}
            
        else:
            return {"status": "error", "error": f"ContextAgent cannot handle action: {action}"}

    def update_context(self, input_data: Any, session_id: str = "default") -> None:
        """
        Appends new structured inputs into the session's context window.
        Uses a sliding window approach to cap memory footprint.
        """
        logger.info(f"Updating context history for session '{session_id}'")
        
        if session_id not in self._sessions:
            self._sessions[session_id] = []
            
        self._sessions[session_id].append(input_data)
        
        # Enforce sliding context window logic (FIFO)
        if len(self._sessions[session_id]) > self.max_context_window:
            logger.debug(f"Context window ({self.max_context_window}) exceeded for '{session_id}'. Evicting oldest entry.")
            self._sessions[session_id].pop(0)

    def get_context(self, session_id: str = "default") -> List[Any]:
        """
        Fetches the complete context window for the requested session_id.
        """
        logger.info(f"Retrieving context for session '{session_id}'")
        return self._sessions.get(session_id, [])
