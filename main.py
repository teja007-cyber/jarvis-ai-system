import asyncio
import logging
import sys
import json
import argparse
from config import Config
from utils.logger import setup_logger

# Import Supervisor and Agents
from agents.supervisor import JarvisSupervisor
from agents.planner_agent import PlannerAgent
from agents.reasoning_agent import ReasoningAgent
from agents.decision_agent import DecisionAgent
from agents.context_agent import ContextAgent
from agents.memory_short import ShortMemoryAgent
from agents.memory_long import LongMemoryAgent
from agents.executor_agent import ExecutorAgent
from agents.tool_agent import ToolAgent
from agents.api_agent import APIAgent
from agents.file_agent import FileAgent
from agents.code_agent import CodeAgent
from agents.database_agent import DatabaseAgent
from agents.automation_agent import AutomationAgent
from agents.scheduler_agent import SchedulerAgent
from agents.voice_agent import VoiceAgent
from agents.vision_agent import VisionAgent
from agents.ocr_agent import OCRAgent
from agents.nlp_agent import NLPAgent
from agents.goal_agent import GoalAgent
from agents.task_generator import TaskGenerator
from agents.learning_agent import LearningAgent
from agents.reflection_agent import ReflectionAgent
from agents.feedback_agent import FeedbackAgent
from agents.security_agent import SecurityAgent
from agents.monitoring_agent import MonitoringAgent
from agents.logging_agent import LoggingAgent
from agents.error_agent import ErrorAgent
from agents.rate_limiter import RateLimiter

try:
    import aioconsole
except ImportError:
    aioconsole = None

# Setup logger
logger = setup_logger("Jarvis.Core")

async def initialize_system():
    """Initializes the supervisor and all 28 agents."""
    logger.info("Initializing Jarvis multi-agent architecture...")
    
    # Reload config to ensure all env vars and YAML are picked up
    Config.load_config()
    
    # 1. Start Supervisor
    supervisor = JarvisSupervisor()
    
    # 2. Shared/Dependency instances (Mock LLM Client for now)
    llm_client = None 
    
    # 3. Initialize all 28 agents
    agents = {
        "planner": PlannerAgent(),
        "reasoning": ReasoningAgent(),
        "decision": DecisionAgent(),
        "context": ContextAgent(),
        "memory_short": ShortMemoryAgent(),
        "memory_long": LongMemoryAgent(db_path=Config.DB_PATH),
        "executor": ExecutorAgent(),
        "tool": ToolAgent(),
        "api": APIAgent(),
        "file": FileAgent(),
        "code": CodeAgent(llm_client=llm_client),
        "database": DatabaseAgent(db_path=Config.DB_PATH),
        "automation": AutomationAgent(supervisor_ref=supervisor),
        "scheduler": SchedulerAgent(supervisor_ref=supervisor),
        "voice": VoiceAgent(),
        "vision": VisionAgent(),
        "ocr": OCRAgent(tesseract_cmd_path=Config.TESSERACT_PATH),
        "nlp": NLPAgent(model_name=Config.SPACY_MODEL),
        "goal": GoalAgent(),
        "task_gen": TaskGenerator(llm_client=llm_client),
        "learning": LearningAgent(memory_agent=None), 
        "reflection": ReflectionAgent(llm_client=llm_client),
        "feedback": FeedbackAgent(llm_client=llm_client),
        "security": SecurityAgent(),
        "monitoring": MonitoringAgent(),
        "logging": LoggingAgent(),
        "error": ErrorAgent(llm_client=llm_client),
        "rate_limiter": RateLimiter(max_requests=Config.MAX_CONCURRENCY)
    }
    
    # Link memory to learning agent
    agents["learning"].memory = agents["memory_long"]

    # 4. Register all agents with supervisor
    for name, instance in agents.items():
        supervisor.register_agent(name, instance)
        
    logger.info(f"System initialization complete. {len(agents)} agents online.")
    return supervisor

async def run_cli_loop(supervisor):
    """Legacy CLI loop for local debugging."""
    print("\n--- JARVIS MULTI-AGENT SYSTEM (CLI MODE) ---")
    print("Type '/help' for commands or enter your request.")
    
    while True:
        try:
            if aioconsole:
                user_input = await aioconsole.ainput("\n[User]: ")
            else:
                user_input = input("\n[User]: ")
            
            user_input = user_input.strip()
            if not user_input: continue
            if user_input.lower() in ("exit", "quit", "bye"):
                print("[Jarvis]: Goodbye.")
                break
            
            if user_input.startswith("/"):
                cmd = user_input[1:].lower()
                if cmd == "status":
                    status = await supervisor.get_system_status()
                    print(f"[Jarvis]: System Status:\n{json.dumps(status, indent=2)}")
                continue
                
            response = await supervisor.handle_request(user_input)
            print(f"\n[Jarvis]: {response.get('message', 'Done.')}")
                
        except (KeyboardInterrupt, EOFError):
            break
        except Exception as e:
            logger.exception(f"Error in CLI loop: {e}")

async def main():
    parser = argparse.ArgumentParser(description="Jarvis Multi-Agent System")
    parser.add_argument("--cli", action="store_true", help="Run in interactive CLI mode")
    parser.add_argument("--serve", action="store_true", help="Start the FastAPI server")
    args = parser.parse_args()

    supervisor = await initialize_system()

    if args.cli:
        await run_cli_loop(supervisor)
    elif args.serve:
        import uvicorn
        # We'll import the app from app.py to avoid circular imports if any
        from app import app
        # Inject supervisor into app state if needed, or app.py will call initialize_system
        config = uvicorn.Config("app:app", host="0.0.0.0", port=8000, log_level="info")
        server = uvicorn.Server(config)
        await server.serve()
    else:
        logger.info("Jarvis is running in automated mode. Waiting for tasks...")
        # In a real cloud env, this might wait for cloud events or just keep the process alive
        while True:
            await asyncio.sleep(3600)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
