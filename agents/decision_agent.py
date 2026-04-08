import logging
import json
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class DecisionAgent:
    """
    Chooses the best execution path, prioritizes tasks, and removes redundancies.
    Acts as the final filter before execution.
    """
    def __init__(self):
        pass

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Asynchronous interface method expected by the Supervisor.
        """
        payload = task.get("payload", [])
        action = task.get("action", "")
        
        if action == "decide":
            logger.info("Decision Agent evaluating 'decide' action on refined plan.")
            final_plan = self.decide(payload)
            return {"status": "success", "tasks": final_plan}
        else:
            return {"status": "error", "error": f"DecisionAgent cannot handle action: {action}"}

    def decide(self, plan: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Reviews the plan to remove duplicates and finalize priorities/execution path.
        """
        logger.info(f"Decision Agent evaluating {len(plan)} tasks for redundancies and optimal pathing.")
        
        if not plan:
            return []

        final_plan = []
        seen_actions_and_inputs = set()
        
        # 1. Remove redundant tasks
        for task in plan:
            # Create a simple uniqueness signature based on action and input target
            action = task.get("action", "unknown")
            input_val = task.get("input", "")
            
            signature = f"{action}:{input_val}"
            
            if signature in seen_actions_and_inputs:
                logger.info(f"Redundancy spotted! Removing duplicated task signature: {signature}")
                continue
                
            seen_actions_and_inputs.add(signature)
            final_plan.append(task)
            
        # 2. Choose best execution path / Prioritize
        # In a full system, this would construct a DAG and apply heuristics.
        # Here we solidify the priority assignments and ensure a logical path.
        for idx, task in enumerate(final_plan):
            if "priority" not in task:
                task["priority"] = idx + 10 # Fallback baseline
                
        # Final pass sorting by priority (lower number == higher urgency)
        final_plan.sort(key=lambda x: x.get("priority", 99))
        
        logger.debug(f"Final Execution Path chosen:\n{json.dumps(final_plan, indent=2)}")
        
        return final_plan
