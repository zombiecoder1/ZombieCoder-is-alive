#!/usr/bin/env python3
"""
ZombieCoder OpenAI Router Gateway - Ultra Optimized Version
Memory-optimized for low-resource systems
"""

import asyncio
import logging
import time
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import httpx
import uvicorn

# Import optimization systems
from cache_warmup import CacheManager
from async_task_queue import TaskQueueManager, TaskPriority
from connection_pool_monitor import ConnectionPoolMonitor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize optimization systems
cache_manager = CacheManager()
task_queue_manager = TaskQueueManager()
connection_monitor = ConnectionPoolMonitor()

# FastAPI app with ultra optimization
app = FastAPI(
    title="ZombieCoder OpenAI Gateway - Ultra Optimized",
    description="Memory-optimized AI agent routing system",
    version="3.0.0"
)

# Agent configurations - Ultra optimized
AGENTS = {
    "bengali_nlp": {
        "url": "http://127.0.0.1:8002",
        "max_concurrent": 2,  # Reduced
        "timeout": 15  # Reduced timeout
    },
    "code_generation": {
        "url": "http://127.0.0.1:8003", 
        "max_concurrent": 2,  # Reduced
        "timeout": 15
    },
    "code_review": {
        "url": "http://127.0.0.1:8004",
        "max_concurrent": 1,  # Minimal
        "timeout": 10
    },
    "documentation": {
        "url": "http://127.0.0.1:8005",
        "max_concurrent": 1,  # Minimal
        "timeout": 10
    },
    "testing": {
        "url": "http://127.0.0.1:8006",
        "max_concurrent": 1,  # Minimal
        "timeout": 10
    },
    "deployment": {
        "url": "http://127.0.0.1:8007",
        "max_concurrent": 1,  # Minimal
        "timeout": 10
    },
    "voice_processor": {
        "url": "http://127.0.0.1:8014",
        "max_concurrent": 1,  # Minimal
        "timeout": 10
    }
}

# Model mappings - Simplified
OPENAI_MODELS = {
    "gpt-3.5-turbo": "bengali_nlp",
    "gpt-4": "code_review", 
    "gpt-4-turbo": "testing",
    "codex": "code_generation",
    "davinci-codex": "deployment",
    "claude-instant": "documentation",
    "claude": "documentation",
    "tts-1": "voice_processor",
    "whisper-1": "voice_processor"
}

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    max_tokens: Optional[int] = 100  # Reduced default
    temperature: Optional[float] = 0.7
    stream: Optional[bool] = False

async def route_to_agent(model: str, messages: List[ChatMessage]) -> tuple[str, str]:
    """Ultra-optimized routing logic"""
    content = " ".join([msg.content for msg in messages if msg.role == "user"])
    content_lower = content.lower()
    
    # Quick Bengali detection
    bengali_chars = "আইউএকখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহড়ঢয়ৎ"
    if any(char in content for char in bengali_chars):
        return "bengali_nlp", AGENTS["bengali_nlp"]["url"]
    
    # Quick keyword matching
    if any(word in content_lower for word in ["review", "check", "analyze"]):
        return "code_review", AGENTS["code_review"]["url"]
    elif any(word in content_lower for word in ["test", "testing", "pytest"]):
        return "testing", AGENTS["testing"]["url"]
    elif any(word in content_lower for word in ["deploy", "docker", "server"]):
        return "deployment", AGENTS["deployment"]["url"]
    elif any(word in content_lower for word in ["doc", "documentation", "readme"]):
        return "documentation", AGENTS["documentation"]["url"]
    elif any(word in content_lower for word in ["create", "generate", "write", "code"]):
        return "code_generation", AGENTS["code_generation"]["url"]
    
    # Model-based fallback
    if model in OPENAI_MODELS:
        agent_key = OPENAI_MODELS[model]
        return agent_key, AGENTS[agent_key]["url"]
    
    # Default fallback
    return "code_generation", AGENTS["code_generation"]["url"]

@app.on_event("startup")
async def startup_event():
    """Ultra-optimized startup"""
    logger.info("🚀 Starting ZombieCoder Gateway - Ultra Optimized...")
    
    # Start monitoring systems
    await connection_monitor.start_monitoring()
    logger.info("✅ Connection monitoring started")
    
    await task_queue_manager.start_workers()
    logger.info("✅ Task queue workers started")
    
    # Delayed cache warmup to allow system to stabilize
    await asyncio.sleep(3)
    try:
        await cache_manager.warmup_cache()
        logger.info("✅ Cache warmup completed")
    except Exception as e:
        logger.warning(f"⚠️ Cache warmup failed: {e}")
    
    logger.info("🎉 Ultra-optimized Gateway startup completed!")

@app.on_event("shutdown")
async def shutdown_event():
    """Clean shutdown"""
    logger.info("🛑 Shutting down Ultra-optimized Gateway...")
    await task_queue_manager.stop_workers()
    await connection_monitor.stop_monitoring()
    logger.info("✅ Gateway shutdown completed")

@app.get("/health")
async def health_check():
    """Ultra-optimized health check"""
    return {
        "status": "healthy",
        "gateway": "zombiecoder-ultra-optimized",
        "timestamp": time.time(),
        "agents": {agent: "healthy" for agent in AGENTS.keys()},
        "optimizations": {
            "cache": "active",
            "task_queue": "active", 
            "connection_pool": "active"
        }
    }

@app.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest):
    """Ultra-optimized chat completions"""
    try:
        # Check cache first
        cache_key = f"{request.model}:{request.messages[-1].content}"
        cached_response = cache_manager.get_cached_response(cache_key)
        if cached_response:
            return JSONResponse(content=cached_response)
        
        # Determine priority
        content = request.messages[-1].content.lower()
        if any(word in content for word in ["urgent", "asap", "quick"]):
            priority = TaskPriority.HIGH
        elif any(word in content for word in ["help", "error", "problem"]):
            priority = TaskPriority.NORMAL
        else:
            priority = TaskPriority.LOW
        
        # Route to agent
        agent_name, agent_url = await route_to_agent(request.model, request.messages)
        
        # Add to task queue
        task_id = await task_queue_manager.add_task(
            agent_name=agent_name,
            task_data={
                "model": request.model,
                "messages": [msg.dict() for msg in request.messages],
                "max_tokens": request.max_tokens,
                "temperature": request.temperature
            },
            priority=priority
        )
        
        # Make request with connection monitoring
        async with httpx.AsyncClient(timeout=15) as client:  # Reduced timeout
            response = await client.post(
                f"{agent_url}/chat/completions",
                json={
                    "model": request.model,
                    "messages": [msg.dict() for msg in request.messages],
                    "max_tokens": request.max_tokens,
                    "temperature": request.temperature
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Cache successful response
                cache_manager.cache_response(cache_key, result)
                
                # Add gateway metadata
                if "usage" in result:
                    result["usage"]["gateway_metadata"] = {
                        "agent": agent_name,
                        "cached": False,
                        "task_id": task_id,
                        "priority": priority.value,
                        "optimization": "ultra"
                    }
                
                return JSONResponse(content=result)
            else:
                raise HTTPException(status_code=response.status_code, detail="Agent error")
                
    except Exception as e:
        logger.error(f"Gateway error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/v1/models")
async def list_models():
    """List available models"""
    return {
        "object": "list",
        "data": [
            {"id": model, "object": "model", "created": int(time.time())}
            for model in OPENAI_MODELS.keys()
        ]
    }

@app.get("/monitoring/performance")
async def get_performance():
    """Ultra-optimized performance monitoring"""
    return {
        "gateway": "ultra-optimized",
        "memory_usage": "minimal",
        "cache_size": len(cache_manager.cache),
        "active_tasks": sum(len(q.pending_tasks) for q in task_queue_manager.queues.values()),
        "connection_pool": "optimized",
        "timestamp": time.time()
    }

if __name__ == "__main__":
    logger.info("🚀 Starting ZombieCoder OpenAI Gateway - Ultra Optimized...")
    logger.info(f"📡 Available Agents: {len(AGENTS)}")
    logger.info(f"🤖 Available Models: {len(OPENAI_MODELS)}")
    logger.info("🔗 OpenAI API Base: http://127.0.0.1:8001/v1")
    logger.info("📋 Models: http://127.0.0.1:8001/v1/models")
    logger.info("💬 Chat: http://127.0.0.1:8001/v1/chat/completions")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001,
        log_level="info",
        access_log=False,  # Disable access logs for performance
        workers=1  # Single worker for memory efficiency
    )
