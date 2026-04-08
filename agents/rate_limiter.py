import logging
import asyncio
import time
from typing import Dict, Any

logger = logging.getLogger(__name__)

class RateLimiter:
    """
    Prevents overload of the system or external APIs by enforcing rate limits.
    """
    def __init__(self, max_requests: int = 10, time_window: float = 1.0):
        self.max_requests = max_requests
        self.time_window = time_window
        self.request_timestamps = []

    async def limit(self) -> Dict[str, Any]:
        """Calculates and applies the necessary wait time for rate limiting."""
        now = time.time()
        self.request_timestamps = [t for t in self.request_timestamps if now - t < self.time_window]
        
        if len(self.request_timestamps) >= self.max_requests:
            oldest = self.request_timestamps[0]
            delay = self.time_window - (now - oldest)
            if delay > 0:
                logger.warning(f"Rate limit hit! Sleeping for {delay:.2f}s...")
                await asyncio.sleep(delay)
                 
        self.request_timestamps.append(time.time())
        return {"status": "success", "limited": False, "message": "Limit verified."}

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        action = task.get("action", "")
        if action == "limit":
            return await self.limit()
        else:
            return {"status": "error", "error": f"Unknown action: {action}"}
