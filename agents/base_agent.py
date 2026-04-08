import logging
from typing import Dict, Any
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """
    Abstract base class for all Jarvis agents.
    Ensures a consistent interface for task processing and communication.
    """
    def __init__(self, name: str):
        self.name = name
        logger.info(f"Initializing agent: {self.name}")

    @abstractmethod
    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main entry point for task execution. 
        Must be implemented by all subclasses.
        Args:
            task: A dictionary containing 'action' and 'payload' (or other keys).
        Returns:
            A JSON-serializable dictionary with 'status' and results.
        """
        pass

    def validate_payload(self, task: Dict[str, Any], required_keys: list) -> bool:
        """Utility to check if task payload contains necessary data."""
        for key in required_keys:
            if key not in task:
                logger.error(f"Agent '{self.name}' missing required task key: '{key}'")
                return False
        return True

    def success(self, data: Any = None, message: str = "") -> Dict[str, Any]:
        """Utility to return a standardized success response."""
        res = {"status": "success", "agent": self.name}
        if data is not None:
            res["data"] = data
        if message:
            res["message"] = message
        return res

    def error(self, error_msg: str, code: int = 500) -> Dict[str, Any]:
        """Utility to return a standardized error response."""
        logger.error(f"Agent '{self.name}' error: {error_msg}")
        return {
            "status": "error",
            "agent": self.name,
            "error": error_msg,
            "code": code
        }
