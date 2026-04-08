from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, Any
import asyncio
from main import initialize_system
from config import Config

app = FastAPI(
    title="Jarvis AI API",
    description="Cloud-ready API for the Jarvis Multi-Agent System",
    version="1.0.0"
)

# Global supervisor instance
supervisor = None

@app.on_event("startup")
async def startup_event():
    global supervisor
    supervisor = await initialize_system()

@app.get("/")
async def root():
    return {
        "status": "online",
        "system": "Jarvis Multi-Agent System",
        "version": "1.0.0",
        "environment": Config.ENVIRONMENT
    }

@app.get("/health")
async def health_check():
    if supervisor:
        status = await supervisor.get_system_status()
        return {"status": "healthy", "agents_online": len(status.get("agents", {}))}
    return HTTPException(status_code=503, detail="System not initialized")

class TaskRequest(BaseModel):
    request: str
    context: Optional[Dict[str, Any]] = None

@app.post("/process")
async def process_request(task: TaskRequest):
    if not supervisor:
        raise HTTPException(status_code=503, detail="Supervisor not ready")
    
    try:
        response = await supervisor.handle_request(task.request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/status")
async def get_status():
    if not supervisor:
        raise HTTPException(status_code=503, detail="Supervisor not ready")
    return await supervisor.get_system_status()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
