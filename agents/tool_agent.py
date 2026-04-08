import logging
import asyncio
import functools
from typing import Dict, Any, Callable

logger = logging.getLogger(__name__)

class ToolAgent:
    """
    Manages and gracefully wraps dynamic external tools and APIs for other agents to consume.
    """
    def __init__(self):
        # Secure mapping configuration for tool names -> executable function definitions
        self._tools: Dict[str, Callable] = {}

    def register_tool(self, name: str, func: Callable) -> None:
        """
        Populate the dynamic registry with mapped callable utilities hookups.
        """
        if not callable(func):
            logger.error(f"Failed to register tool '{name}'. Endpoint is not a true Callable.")
            return raise_value_error_if_needed
            
        if name in self._tools:
            logger.warning(f"Overwriting an existing tool hook: '{name}'")
            
        self._tools[name] = func
        logger.info(f"System tool mapped successfully: '{name}'")

    async def call_tool(self, name: str, *args, **kwargs) -> Any:
        """
        Calls a pre-registered tool intelligently handling both synchronous scripts
        (mapped to thread pools) and async pipelines automatically.
        """
        if name not in self._tools:
            err = f"Request for unregistered tool '{name}' rejected dynamically."
            logger.error(err)
            raise ValueError(err)
            
        logger.debug(f"Triggering tool API hook for '{name}'")
        target_func = self._tools[name]
        
        try:
            # Route logic based on whether function is coroutine natively
            if asyncio.iscoroutinefunction(target_func):
                result = await target_func(*args, **kwargs)
            else:
                # To prevent blocking the main asyncio application loop, sync APIs spin on thread executor
                loop = asyncio.get_running_loop()
                bound_func = functools.partial(target_func, *args, **kwargs)
                result = await loop.run_in_executor(None, bound_func)
                
            return result
        except Exception as e:
            logger.error(f"Critical execution fault triggered inside tool map '{name}': {e}")
            raise e

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Asynchronous interface method expected by the Supervisor.
        """
        action = task.get("action", "")
        tool_name = task.get("tool_name", "")
        args = task.get("args", [])
        kwargs = task.get("kwargs", {})
        
        if action == "execute_tool":
            try:
                # Unwrap array and mapping dictionaries into function standard calls
                res = await self.call_tool(tool_name, *args, **kwargs)
                return {"status": "success", "result": res}
            except Exception as e:
                return {"status": "error", "error": str(e)}
        else:
            return {"status": "error", "error": f"ToolAgent unable to interpret root action: {action}"}
