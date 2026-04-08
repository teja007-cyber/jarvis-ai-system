import logging
import json
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class ReasoningAgent:
    """
    Analyzes plans deeply, adds missing steps, resolves dependencies,
    and optimizes logical task flow.
    """
    def __init__(self):
        # Placeholder for LLM configuration, similarly to planner_agent
        pass

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Asynchronous interface method expected by the Supervisor.
        """
        payload = task.get("payload", [])
        action = task.get("action", "")
        
        if action == "reason":
            logger.info("Reasoning Agent processing 'reason' task on plan.")
            refined_plan = self.refine_plan(payload)
            return {"status": "success", "tasks": refined_plan}
        else:
            return {"status": "error", "error": f"ReasoningAgent cannot handle action: {action}"}

    def refine_plan(self, plan: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Deep analysis of the plan to optimize task flow and resolve dependencies.
        Returns the optimized plan pipeline.
        """
        logger.info(f"Refining plan containing {len(plan)} tasks.")
        
        if not plan:
            return []

        refined_plan = []
        task_id_counter = 1
        
        # --- Dependency Resolution & Logical Chaining ---
        # We simulate dependency graphing by assigning 'task_id' and 'depends_on'
        
        for task in plan:
            # We copy avoiding immediate mutation
            current_task = dict(task)
            current_task["task_id"] = f"t{task_id_counter}"
            current_task["depends_on"] = []
            
            # 1. Feature: Add Missing Steps
            # Example heuristic: If a code execution is requested, ensure there is a validation step linked
            if current_task.get("action") == "run_code":
                if task_id_counter > 1:
                    current_task["depends_on"].append(f"t{task_id_counter - 1}")
                refined_plan.append(current_task)
                
                logger.info(f"Adding validation step for {current_task['task_id']} logic execution.")
                validation_task = {
                    "agent": "executor",
                    "target_agent": "executor",
                    "action": "validate_output",
                    "input": f"Check syntax and runtime outputs of {current_task['task_id']}",
                    "priority": current_task.get("priority", 3) + 1,
                    "task_id": f"t{task_id_counter + 1}",
                    "depends_on": [current_task["task_id"]]
                }
                refined_plan.append(validation_task)
                task_id_counter += 2
                continue
                
            # 2. Feature: Basic Logical Chaining
            # Sequentially chain tasks based on the assumption of procedural pipeline
            if task_id_counter > 1:
                # Depends on the immediate predecessor tasks
                current_task["depends_on"].append(f"t{task_id_counter - 1}")
                
            refined_plan.append(current_task)
            task_id_counter += 1

        # --- Optimize Task Flow ---
        # Re-sort the plan formally taking into account priorities (and theoretically dependencies later via topological sort)
        refined_plan.sort(key=lambda x: x.get("priority", 99))
        
        logger.debug(f"Refined and optimized plan:\n{json.dumps(refined_plan, indent=2)}")
        
        return refined_plan
