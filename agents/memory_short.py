import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class ShortMemoryAgent:
    """
    Stores temporary session data for quick retrieval.
    Acts as a fast, volatile storage module for active execution pipelines.
    """
    def __init__(self):
        # Memory dictionary mapping session mapping to temporary data states
        self._memory_store: Dict[str, Any] = {}

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Asynchronous interface method requested by the Supervisor.
        """
        action = task.get("action", "")
        session_id = task.get("session_id", "default")
        payload = task.get("payload")
        
        if action == "save":
            self.save(payload, session_id)
            return {"status": "success", "message": "Data successfully pinned to short-term memory."}
            
        elif action == "retrieve":
            data = self.retrieve(session_id)
            return {"status": "success", "data": data}
            
        else:
            return {"status": "error", "error": f"ShortMemoryAgent cannot handle action: {action}"}

    def save(self, data: Any, session_id: str = "default") -> None:
        """
        Save temporary session data strictly to volatile memory overwriting existing session state.
        """
        logger.debug(f"Saving temporary state map to memory for session: '{session_id}'")
        self._memory_store[session_id] = data

    def retrieve(self, session_id: str = "default") -> Optional[Any]:
        """
        Extract temporary session data cleanly from the active active store.
        """
        logger.debug(f"Extracting temporary state map from memory for session: '{session_id}'")
        return self._memory_store.get(session_id)
