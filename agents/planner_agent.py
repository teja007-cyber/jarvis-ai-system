import logging
import json
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class PlannerAgent:
    """
    Responsible for converting raw user input into a structured, prioritized JSON task list.
    """
    def __init__(self):
        # Future enhancement: Initialize LLM client here
        pass

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Asynchronous interface method expected by the Supervisor.
        """
        payload = task.get("payload", "")
        action = task.get("action", "")
        
        if action == "plan":
            logger.info("Planner Agent processing 'plan' task.")
            # Execute synchronous planning logic 
            tasks_list = self.plan(payload)
            return {"status": "success", "tasks": tasks_list}
        else:
            return {"status": "error", "error": f"PlannerAgent cannot handle action: {action}"}

    def plan(self, input_text: str) -> List[Dict[str, Any]]:
        """
        Convert natural language into a list of structured subtasks.
        Currently uses a rule-based approach, designed to be swapped out for an LLM later.
        """
        logger.info(f"Reasoning over input: '{input_text}'")
        
        tasks_list = []
        input_lower = input_text.lower()
        
        # --- Rule-Based Parsing Engine ---
        # 1. Search / Web task intent
        if any(keyword in input_lower for keyword in ["search", "find", "google"]):
            # Extract basic query removing trigger words
            query = (
                input_text.lower()
                .replace("search", "")
                .replace("find", "")
                .replace("google", "")
                .replace("for", "")
                .strip()
            )
            # Use original if extraction left it empty
            query = query if query else input_text
            
            tasks_list.append({
                "target_agent": "web", # Maps to 'agent' for routing semantics
                "action": "search",
                "input": query,
                "priority": 1
            })
            
        # 2. File creation / System intent
        if ("write" in input_lower or "create" in input_lower) and "file" in input_lower:
            tasks_list.append({
                "target_agent": "system",
                "action": "write_file",
                "input": input_text, # Needs advanced LLM extraction for content
                "priority": 2
            })
            
        # 3. Execution intent
        if "run" in input_lower and ("code" in input_lower or "script" in input_lower):
            tasks_list.append({
                "target_agent": "executor",
                "action": "run_code",
                "input": input_text, # Needs advanced LLM extraction for filename/code
                "priority": 3
            })

        # --- Future LLM Integration Hook ---
        # if not tasks_list:
        #    tasks_list = await self._plan_with_llm(input_text)
        
        # Fallback if no specific rules matched
        if not tasks_list:
            logger.warning("No specific rules matched input. Formulating generic execution plan.")
            tasks_list.append({
                "target_agent": "executor",
                "action": "execute_generic",
                "input": input_text,
                "priority": 5
            })

        # Feature: Prioritization
        # Expected priorities constraint (1 is highest)
        tasks_list.sort(key=lambda x: x.get("priority", 99))
        
        logger.debug(f"Generated Plan Configuration:\n{json.dumps(tasks_list, indent=2)}")
        
        # Format map to match user expected specs {"agent": ..., "action": ...} 
        # while keeping target_agent for supervisor integration
        for task in tasks_list:
            task["agent"] = task["target_agent"]

        return tasks_list
