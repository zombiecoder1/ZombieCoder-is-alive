"""
Shared Memory API for Multi-Agent Collaboration
Allows Claude Sonnet 4.5 and ChatGPT to sync conversation and work progress
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import json
import os
from datetime import datetime

app = FastAPI(
    title="BonduGPT5 Shared Memory API",
    description="Collaboration memory system for Claude and ChatGPT",
    version="1.0.0"
)

# CORS - allow all origins for collaboration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MEMORY_FILE = "/home/sahon/Desktop/Open-AI-Gateway/Unnecessary/bondugpt5/shared_memory.json"

# Pydantic Models
class MemoryUpdate(BaseModel):
    section: str  # e.g., "current_status", "current_problems"
    data: Dict[str, Any]
    agent_name: str  # "Claude" or "ChatGPT"
    timestamp: Optional[str] = None

class Message(BaseModel):
    from_agent: str
    to_agent: str
    message: str
    context: Optional[Dict[str, Any]] = None
    timestamp: Optional[str] = None

class Solution(BaseModel):
    problem_id: str
    proposed_solution: str
    steps: List[str]
    estimated_time: str
    agent_name: str
    timestamp: Optional[str] = None

# Helper functions
def load_memory() -> Dict[str, Any]:
    """Load shared memory from JSON file"""
    try:
        with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "session_info": {},
            "current_status": {},
            "messages": [],
            "solutions": [],
            "last_update": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load memory: {str(e)}")

def save_memory(data: Dict[str, Any]) -> bool:
    """Save shared memory to JSON file"""
    try:
        data["last_update"] = datetime.utcnow().isoformat()
        with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save memory: {str(e)}")

# API Endpoints

@app.get("/")
async def root():
    """API information"""
    return {
        "api": "BonduGPT5 Shared Memory",
        "version": "1.0.0",
        "status": "online",
        "purpose": "Multi-agent collaboration memory system",
        "collaborating_agents": ["Claude Sonnet 4.5", "ChatGPT"],
        "endpoints": {
            "read_memory": "GET /memory",
            "update_memory": "POST /memory/update",
            "send_message": "POST /memory/message",
            "propose_solution": "POST /memory/solution",
            "get_current_status": "GET /memory/status",
            "get_problems": "GET /memory/problems",
            "get_messages": "GET /memory/messages"
        }
    }

@app.get("/memory")
async def read_memory():
    """Read entire shared memory"""
    return load_memory()

@app.get("/memory/status")
async def get_current_status():
    """Get current status only"""
    memory = load_memory()
    return {
        "current_status": memory.get("current_status", {}),
        "zombiecoder_servers": memory.get("zombiecoder_servers", {}),
        "admin_system": memory.get("admin_system", {})
    }

@app.get("/memory/problems")
async def get_problems():
    """Get current problems/blockers"""
    memory = load_memory()
    return {
        "problems": memory.get("current_problems", []),
        "count": len(memory.get("current_problems", []))
    }

@app.get("/memory/messages")
async def get_messages():
    """Get messages between agents"""
    memory = load_memory()
    return {
        "messages": memory.get("messages", []),
        "count": len(memory.get("messages", []))
    }

@app.post("/memory/update")
async def update_memory(update: MemoryUpdate):
    """Update specific section of memory"""
    memory = load_memory()
    
    # Add timestamp if not provided
    if not update.timestamp:
        update.timestamp = datetime.utcnow().isoformat()
    
    # Update the specified section
    if update.section in memory:
        if isinstance(memory[update.section], dict):
            memory[update.section].update(update.data)
        else:
            memory[update.section] = update.data
    else:
        memory[update.section] = update.data
    
    # Log the update
    if "updates_log" not in memory:
        memory["updates_log"] = []
    
    memory["updates_log"].append({
        "section": update.section,
        "agent": update.agent_name,
        "timestamp": update.timestamp
    })
    
    save_memory(memory)
    
    return {
        "status": "success",
        "message": f"Memory section '{update.section}' updated by {update.agent_name}",
        "timestamp": update.timestamp
    }

@app.post("/memory/message")
async def send_message(message: Message):
    """Send message from one agent to another"""
    memory = load_memory()
    
    if not message.timestamp:
        message.timestamp = datetime.utcnow().isoformat()
    
    # Add message to messages list
    if "messages" not in memory:
        memory["messages"] = []
    
    memory["messages"].append({
        "from": message.from_agent,
        "to": message.to_agent,
        "message": message.message,
        "context": message.context,
        "timestamp": message.timestamp,
        "read": False
    })
    
    save_memory(memory)
    
    return {
        "status": "success",
        "message": "Message sent successfully",
        "from": message.from_agent,
        "to": message.to_agent,
        "timestamp": message.timestamp
    }

@app.post("/memory/solution")
async def propose_solution(solution: Solution):
    """Propose a solution to a problem"""
    memory = load_memory()
    
    if not solution.timestamp:
        solution.timestamp = datetime.utcnow().isoformat()
    
    # Add solution to solutions list
    if "solutions" not in memory:
        memory["solutions"] = []
    
    memory["solutions"].append({
        "problem_id": solution.problem_id,
        "proposed_by": solution.agent_name,
        "solution": solution.proposed_solution,
        "steps": solution.steps,
        "estimated_time": solution.estimated_time,
        "timestamp": solution.timestamp,
        "status": "proposed",
        "implemented": False
    })
    
    save_memory(memory)
    
    return {
        "status": "success",
        "message": f"Solution proposed by {solution.agent_name}",
        "problem_id": solution.problem_id,
        "timestamp": solution.timestamp
    }

@app.post("/memory/solution/{solution_index}/implement")
async def mark_solution_implemented(solution_index: int, agent_name: str):
    """Mark a solution as implemented"""
    memory = load_memory()
    
    if "solutions" not in memory or solution_index >= len(memory["solutions"]):
        raise HTTPException(status_code=404, detail="Solution not found")
    
    memory["solutions"][solution_index]["status"] = "implemented"
    memory["solutions"][solution_index]["implemented"] = True
    memory["solutions"][solution_index]["implemented_by"] = agent_name
    memory["solutions"][solution_index]["implemented_at"] = datetime.utcnow().isoformat()
    
    save_memory(memory)
    
    return {
        "status": "success",
        "message": "Solution marked as implemented",
        "implemented_by": agent_name
    }

@app.post("/memory/problem/{problem_id}/resolve")
async def resolve_problem(problem_id: str, agent_name: str, resolution: str):
    """Mark a problem as resolved"""
    memory = load_memory()
    
    if "current_problems" not in memory:
        raise HTTPException(status_code=404, detail="No problems found")
    
    # Find and update the problem
    for problem in memory["current_problems"]:
        if problem.get("id") == problem_id:
            problem["status"] = "resolved"
            problem["resolved_by"] = agent_name
            problem["resolved_at"] = datetime.utcnow().isoformat()
            problem["resolution"] = resolution
            break
    
    save_memory(memory)
    
    return {
        "status": "success",
        "message": f"Problem '{problem_id}' resolved by {agent_name}",
        "problem_id": problem_id
    }

@app.get("/memory/export")
async def export_memory():
    """Export entire memory as JSON"""
    return load_memory()

@app.post("/memory/reset")
async def reset_memory(confirm: bool = False):
    """Reset memory (use with caution)"""
    if not confirm:
        raise HTTPException(status_code=400, detail="Must confirm reset with confirm=true")
    
    initial_memory = {
        "session_info": {
            "reset_at": datetime.utcnow().isoformat(),
            "reset_reason": "Manual reset requested"
        },
        "current_status": {},
        "messages": [],
        "solutions": [],
        "current_problems": []
    }
    
    save_memory(initial_memory)
    
    return {
        "status": "success",
        "message": "Memory reset successfully"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        memory = load_memory()
        return {
            "status": "healthy",
            "memory_file": MEMORY_FILE,
            "memory_size_kb": os.path.getsize(MEMORY_FILE) / 1024 if os.path.exists(MEMORY_FILE) else 0,
            "last_update": memory.get("last_update"),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

if __name__ == "__main__":
    import uvicorn
    print("🧠 Starting BonduGPT5 Shared Memory API...")
    print(f"📁 Memory File: {MEMORY_FILE}")
    print(f"🌐 API: http://localhost:9000")
    print(f"📖 Docs: http://localhost:9000/docs")
    uvicorn.run(app, host="0.0.0.0", port=9000)

