import asyncio
import logging
from typing import Any, Dict, List, Optional
import time

try:
    from config import Config
except ImportError:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from config import Config

logger = logging.getLogger(__name__)

class JarvisSupervisor:
    """
    Central orchestrator of all agents in the Jarvis system.
    Supports dynamic routing, parallel task execution, and centralized configuration.
    """
    def __init__(self):
        self._agents: Dict[str, Any] = {}
        self._action_map: Dict[str, str] = {} # Action -> Agent mapping
        self._start_time = time.time()

    def register_agent(self, name: str, agent_instance: Any) -> None:
        """Register an agent and its capabilities with the supervisor."""
        self._agents[name] = agent_instance
        # In a real system, we'd introspect the agent or have it declare capabilities
        # For now, we'll manually or dynamically populate the action map as needed
        logger.info(f"Agent '{name}' successfully registered.")

    def get_registered_agents(self) -> List[str]:
        """Returns a list of all currently registered agent names."""
        return list(self._agents.keys())

    async def get_system_status(self) -> Dict[str, Any]:
        """Provides a detailed health check of all registered agents."""
        status = {
            "uptime": f"{time.time() - self._start_time:.2f}s",
            "agents": {},
            "total_registered": len(self._agents)
        }
        
        # Test basic responsiveness of each agent
        for name, agent in self._agents.items():
            try:
                # Basic check if it has process_task
                if hasattr(agent, "process_task"):
                    status["agents"][name] = "Ready"
                else:
                    status["agents"][name] = "Warning (Missing process_task)"
            except Exception as e:
                status["agents"][name] = f"Error: {str(e)}"
                
        return status

    async def _execute_with_retry(self, agent_name: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a task with retry logic and timeout from config."""
        agent = self._agents.get(agent_name)
        if not agent:
            raise ValueError(f"Agent '{agent_name}' not found.")
            
        max_retries = Config.get("supervisor.max_retries", 3)
        # Check for agent-specific timeout, else use global default
        timeout = Config.get(f"agents.{agent_name}.timeout", Config.get("supervisor.default_timeout", 30))
            
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"Dispatching task to '{agent_name}' (Action: '{task.get('action')}', Attempt {attempt}/{max_retries})")
                
                result = await asyncio.wait_for(agent.process_task(task), timeout=timeout)
                
                # Standardize success response
                if isinstance(result, dict):
                    result.setdefault("status", "success")
                else:
                    result = {"status": "success", "data": result}
                
                logger.info(f"Task completed by '{agent_name}'.")
                return result
                
            except asyncio.TimeoutError:
                logger.error(f"Task to '{agent_name}' timed out after {timeout}s (Attempt {attempt}).")
                if attempt == max_retries:
                    return {"status": "error", "error": f"Timeout after {timeout}s", "agent": agent_name}
                    
            except Exception as e:
                logger.exception(f"Error in '{agent_name}' (Attempt {attempt}): {e}")
                if attempt == max_retries:
                    return {"status": "error", "error": str(e), "agent": agent_name}
                
                # Exponential backoff
                await asyncio.sleep(2 ** attempt)
        
        return {"status": "error", "error": "Max retries reached"}

    async def dispatch(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Dynamically route the task to the appropriate agent.
        If target_agent is missing, it attempts to infer it from the action.
        """
        target_agent = task.get("target_agent")
        
        # Simple heuristic if no target specified: check if the action name matches an agent
        if not target_agent:
            action = task.get("action", "")
            if action in self._agents:
                target_agent = action
            else:
                # Future: LLM-based routing can be added here
                logger.error(f"Cannot route task: No target_agent and no mapping for action '{action}'.")
                return {"status": "error", "error": "Routing failure: No target_agent specified"}
        
        if target_agent not in self._agents:
            logger.error(f"Agent '{target_agent}' not registered.")
            return {"status": "error", "error": f"Agent '{target_agent}' not found"}

        return await self._execute_with_retry(target_agent, task)

    async def dispatch_many(self, tasks: List[Dict[str, Any]], parallel: bool = True) -> List[Dict[str, Any]]:
        """Dispatch multiple tasks, optionally in parallel."""
        if not tasks:
            return []

        if parallel:
            logger.info(f"Executing {len(tasks)} tasks in parallel...")
            return await asyncio.gather(*(self.dispatch(task) for task in tasks), return_exceptions=True)
        else:
            logger.info(f"Executing {len(tasks)} tasks sequentially...")
            results = []
            for task in tasks:
                results.append(await self.dispatch(task))
            return results

    async def run_cycle(self) -> None:
        """
        Executes one heartbeat cycle of the supervisor.
        Checks for scheduled tasks and monitors agent health.
        """
        try:
            # 1. Heartbeat log
            logger.debug("Supervisor heartbeat cycle triggered.")
            
            # 2. Check Scheduler Agent for due tasks
            scheduler = self._agents.get("scheduler")
            if scheduler and hasattr(scheduler, "check_pending_tasks"):
                await scheduler.check_pending_tasks()
            
            # 3. Monitor for system-level background activities
            # (Additional background logic can be added here)
            
        except Exception as e:
            logger.error(f"Error in supervisor cycle: {e}")

    async def handle_request(self, user_input: str) -> Dict[str, Any]:
        """
        Main entrypoint for coordinating the response to a user's request.
        """
        logger.info(f"Initial request processing: '{user_input}'")
        
        try:
            # 1. Planning Layer
            plan_task = {
                "action": "plan",
                "target_agent": "planner",
                "payload": user_input
            }
            plan_result = await self.dispatch(plan_task)
            
            if plan_result.get("status") == "error":
                return {"status": "error", "message": "Failed to generate execution plan.", "details": plan_result}

            # 2. Extract tasks
            tasks = plan_result.get("tasks", [])
            if not tasks:
                return {"status": "success", "message": "No actions required."}

            # 3. Execution Layer (with potential parallelism)
            # Example logic: if the planner marks tasks as parallelizable
            should_parallelize = plan_result.get("parallel", False)
            results = await self.dispatch_many(tasks, parallel=should_parallelize)

            # 4. Final aggregation (could be delegated to a reflection/feedback agent)
            return {
                "status": "success",
                "plan": plan_result,
                "execution_results": results,
                "message": f"Successfully executed {len(tasks)} tasks."
            }

        except Exception as e:
            logger.exception(f"Supervisor critical failure: {e}")
            return {"status": "error", "message": "Jarvis encountered a kernel panic."}
