import logging
import asyncio
import os
import time
from typing import Dict, Any

try:
    import psutil
except ImportError:
    psutil = None

logger = logging.getLogger(__name__)

class MonitoringAgent:
    """
    Dedicated agent natively supervising core execution flows and tracking system health.
    """
    def __init__(self, polling_interval_sec: float = 60.0):
        self.polling_interval = polling_interval_sec
        self.uptime_start = time.time()
        
        if not psutil:
            logger.warning("MonitoringAgent missing 'psutil'. Health metrics will be gracefully mocked.")

    async def monitor(self) -> Dict[str, Any]:
        """
        Asynchronously checks system resources for structurally degraded states.
        """
        logger.info("MonitoringAgent tracking system memory and CPU bounds...")
        await asyncio.sleep(0.5)
        
        health_packet = {
            "uptime_seconds": int(time.time() - self.uptime_start),
            "status": "healthy"
        }

        if psutil:
            try:
                health_packet["cpu_percent"] = psutil.cpu_percent(interval=None)
                virtual_mem = psutil.virtual_memory()
                health_packet["memory_percent"] = virtual_mem.percent
                health_packet["memory_available_mb"] = virtual_mem.available // (1024 * 1024)
                
                logger.debug(f"Metrics - CPU: {health_packet['cpu_percent']}%, RAM: {health_packet['memory_percent']}%")
                
                if health_packet["cpu_percent"] > 90.0 or health_packet["memory_percent"] > 90.0:
                     health_packet["status"] = "degraded"
                     logger.warning("Monitoring gracefully detected severely degraded system performance!")
                     
            except Exception as e:
                logger.error(f"Fault retrieving physical hardware metrics: {e}")
                
        return {"status": "success", "health": health_packet}

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Standardized dynamic asynchronous interface.
        """
        action = task.get("action", "")
        
        try:
            if action == "monitor":
                return await self.monitor()
            else:
                return {"status": "error", "error": f"MonitoringAgent unrecognized action securely trapped: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
