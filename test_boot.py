import asyncio
import logging
from main import initialize_system

# Disable most logging for the test
logging.getLogger("Jarvis").setLevel(logging.CRITICAL)

async def test_boot():
    print("Testing Jarvis boot sequence...")
    try:
        supervisor = await initialize_system()
        agents = supervisor.get_registered_agents()
        print(f"Successfully registered {len(agents)} agents.")
        expected_count = 28 # Plus supervisor makes it 28 registered *in* supervisor
        if len(agents) >= 28:
            print("Status: SUCCESS - All 28 agents registered.")
        else:
            print(f"Status: FAILURE - Only {len(agents)} agents registered.")
            print(f"Missing: {set(['planner', 'reasoning', 'decision', 'context', 'memory_short', 'memory_long', 'executor', 'tool', 'api', 'file', 'code', 'database', 'automation', 'scheduler', 'voice', 'vision', 'ocr', 'nlp', 'goal', 'task_gen', 'learning', 'reflection', 'feedback', 'security', 'monitoring', 'logging', 'error', 'rate_limiter']) - set(agents)}")
    except Exception as e:
        print(f"Status: CRITICAL FAILURE - {e}")

if __name__ == "__main__":
    asyncio.run(test_boot())
