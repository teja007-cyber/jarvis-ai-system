import logging
import asyncio
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ErrorAgent:
    """
    Agent responsible for handling and triaging system-wide exceptions.
    """
    def __init__(self, llm_client=None):
        self.llm_client = llm_client

    async def handle_error(self, error_data: Any) -> Dict[str, Any]:
        """Triage and suggest resolution for a given error."""
        logger.error(f"ErrorAgent processing error: {str(error_data)}")
        
        # Simple rule-based triage
        err_str = str(error_data).lower()
        if "timeout" in err_str:
            severity, resolution = "high", "Trigger exponential backoff retry."
        elif "key" in err_str or "attribute" in err_str:
            severity, resolution = "medium", "Check data structure and mission-criticality."
        else:
            severity, resolution = "low", "Check system logs for details."
            
        return {
            "status": "success",
            "triage": {
                "error": str(error_data),
                "severity": severity,
                "resolution": resolution
            }
        }

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        action = task.get("action", "")
        if action == "handle_error":
            error_val = task.get("error", "Unknown")
            return await self.handle_error(error_val)
        else:
            return {"status": "error", "error": f"Unknown action: {action}"}
