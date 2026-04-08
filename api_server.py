import os
import asyncio
import logging
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from typing import Dict, Any
import uvicorn

# Integration imports
from main import initialize_system
from config import Config

# Setup base logger for the server
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Jarvis.API")

app = FastAPI(
    title="Jarvis API Server",
    description="Dedicated API server for Jarvis Multi-Agent System",
    version="1.1.0"
)

# Shared system state
state: Dict[str, Any] = {
    "supervisor": None,
    "status": "initializing",
    "background_task": None
}

async def run_jarvis_background():
    """
    Background task to initialize and maintain the Jarvis system.
    Runs one cycle every second.
    """
    global state
    try:
        logger.info("Initializing Jarvis in background task...")
        # 1. Initialize the system (loads config and all 28 agents)
        supervisor = await initialize_system()
        state["supervisor"] = supervisor
        state["status"] = "running"
        logger.info("Jarvis is fully initialized and background cycle started.")
        
        # 2. Main Background Loop
        while True:
            try:
                # Run one cycle
                await supervisor.run_cycle()
            except Exception as e:
                logger.error(f"Error during Jarvis background cycle: {e}")
            
            # Stable 1-second interval
            await asyncio.sleep(1)
            
    except Exception as e:
        state["status"] = f"error: {str(e)}"
        logger.critical(f"Jarvis background task failed to initialize: {e}")

@app.on_event("startup")
async def startup_event():
    """
    Triggers when the FastAPI server starts.
    Runs Jarvis in a truly non-blocking background task.
    """
    state["background_task"] = asyncio.create_task(run_jarvis_background())

@app.get("/")
async def root():
    """Standard health check endpoint."""
    return {"message": "Jarvis is running", "system_status": state["status"]}

@app.get("/status")
async def get_status():
    """Returns detailed system health and agent status."""
    if state["supervisor"]:
        status = await state["supervisor"].get_system_status()
        status["api_status"] = state["status"]
        return status
    else:
        return {
            "api_status": state["status"],
            "message": "Supervisor is still initializing or encountered an error."
        }

@app.get("/logs", response_class=PlainTextResponse)
async def get_logs(lines: int = 100):
    """
    Returns the most recent log entries.
    Usage: /logs?lines=50
    """
    log_file = "logs/jarvis_system.log"
    if not os.path.exists(log_file):
        raise HTTPException(status_code=404, detail="Log file not found.")
    
    try:
        with open(log_file, "r") as f:
            # Get last N lines efficiently for large files
            content = f.readlines()
            return "".join(content[-lines:])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading logs: {str(e)}")

# Standard Entrypoint
if __name__ == "__main__":
    # Use PORT environment variable as requested
    port = int(os.getenv("PORT", 8000))
    logger.info(f"Starting API server on port {port}")
    
    uvicorn.run(app, host="0.0.0.0", port=port)
