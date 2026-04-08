import logging
import asyncio
from typing import Dict, Any
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)

class CodeAgent(BaseAgent):
    """
    Agent for code generation, fixing, and explanation.
    """
    def __init__(self, llm_client=None):
        super().__init__("code_agent")
        self.llm_client = llm_client

    async def generate_code(self, prompt: str) -> str:
        logger.info(f"Generating code for: {prompt[:50]}...")
        await asyncio.sleep(1.2) # Simulate latency
        if not self.llm_client:
            return f"# Simulated code output\ndef execute_task():\n    print('Hello World')\n    return True"
        return "# LLM output placeholder"

    async def fix_code(self, code: str) -> str:
        logger.info("Fixing code...")
        await asyncio.sleep(1.0)
        return f"{code}\n# [Bug fixed]"

    async def explain_code(self, code: str) -> str:
        logger.info("Explaining code...")
        await asyncio.sleep(0.8)
        return "This code executes a task safely."

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        action = task.get("action", "")
        payload = task.get("payload", "")
        
        if not payload:
            return self.error("No payload provided for code task")

        try:
            if action == "generate_code":
                result = await self.generate_code(prompt=payload)
                return self.success(result)
                
            elif action == "fix_code":
                result = await self.fix_code(code=payload)
                return self.success(result)
                
            elif action == "explain_code":
                result = await self.explain_code(code=payload)
                return self.success(result)
                
            else:
                return self.error(f"Unknown action: {action}")
                
        except Exception as e:
            return self.error(str(e))
