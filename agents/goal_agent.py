import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class GoalAgent:
    """
    Agent responsible for setting and tracking high-level system goals.
    """
    def __init__(self):
        self.active_goals: List[Dict[str, Any]] = []

    def set_goal(self, goal: Any) -> Dict[str, Any]:
        """Define and store a system-wide objective."""
        if isinstance(goal, str):
            goal_struct = {"description": goal, "status": "active", "sub_goals": []}
        elif isinstance(goal, dict):
            goal_struct = dict(goal)
            goal_struct.setdefault("status", "active")
        else:
            goal_struct = {"description": str(goal), "status": "active", "sub_goals": []}

        logger.info(f"Goal set: '{goal_struct.get('description', '')}'")
        self.active_goals.append(goal_struct)
        
        return {"status": "success", "goal_set": goal_struct}

    def get_goals(self) -> List[Dict[str, Any]]:
        """Return the current set of active goals."""
        return self.active_goals

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        action = task.get("action", "")
        try:
            if action == "set_goal":
                goal_payload = task.get("goal")
                if not goal_payload:
                    return {"status": "error", "error": "Goal payload missing"}
                return self.set_goal(goal_payload)
            elif action == "get_goals":
                return {"status": "success", "goals": self.get_goals()}
            else:
                return {"status": "error", "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
