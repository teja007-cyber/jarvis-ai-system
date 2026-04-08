import logging
import asyncio
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class ExecutorAgent:
    """
    Executes specific tasks, provides parallel processing pipelines, 
    and manages dynamic routing of lower-level executions.
    """
    def __init__(self, agent_registry: Dict[str, Any] = None):
        # Optional registry to directly route sub-tasks to specialized sub-agents if needed
        self.agent_registry = agent_registry or {}

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Asynchronous interface method expected by the Supervisor.
        """
        return await self.execute(task)

    async def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes a single task logic step or handles an array of sub-tasks using parallel execution.
        """
        # Feature: Parallel Processing Support
        if "parallel_tasks" in task and isinstance(task["parallel_tasks"], list):
            logger.info(f"Detected parallel routing payload. Executing {len(task['parallel_tasks'])} branches concurrently.")
            return await self._execute_concurrently(task["parallel_tasks"])
            
        action = task.get("action", "")
        input_data = task.get("input", "")
        
        try:
            logger.debug(f"Executing action '{action}'. Payload: {str(input_data)[:50]}...")
            
            # --- Simulated System Execution Logic ---
            if action == "run_code":
                await asyncio.sleep(0.5)
                result = {"output": f"Mock code execution map successful for: {input_data}"}
                
            elif action == "write_file":
                await asyncio.sleep(0.2)
                result = {"output": f"Mock file written successfully."}
                
            elif action == "search":
                await asyncio.sleep(0.8)
                result = {"output": f"Mock web search results for query: {input_data}"}
                
            elif action == "validate_output":
                await asyncio.sleep(0.3)
                result = {"output": "Validation checks passed with code 0."}
                
            else:
                # Default logic or routing
                await asyncio.sleep(0.1)
                result = {"output": f"Completed fallback logic for action: {action}"}
                
            return {"status": "success", "result": result, "executed_task": task}
            
        # Feature: Robust Error Handling
        except Exception as e:
            logger.error(f"Execution fault trapped during '{action}': {e}")
            return {"status": "error", "error": str(e), "failed_task": task}

    async def _execute_concurrently(self, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Executes an array of tasks concurrently using asyncio.gather for significant speedup.
        Catches isolated exceptions seamlessly without crashing the whole bundle.
        """
        coroutines = [self.execute(t) for t in tasks]
        
        try:
            # return_exceptions=True ensures one failing task doesn't blow up the entire parallel branch
            results = await asyncio.gather(*coroutines, return_exceptions=True)
            
            formatted_results = []
            for r in results:
                if isinstance(r, Exception):
                    formatted_results.append({"status": "error", "error": str(r)})
                else:
                    formatted_results.append(r)
                    
            return {"status": "success", "parallel_results": formatted_results}
            
        except Exception as e:
            logger.critical(f"Critical error mapping parallel execution block: {e}")
            return {"status": "error", "error": str(e)}
