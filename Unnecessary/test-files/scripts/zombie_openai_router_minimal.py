#!/usr/bin/env python3
"""
ZombieCoder OpenAI Router Gateway - Minimal Memory Version
Ultra-optimized for low-resource systems
"""

import asyncio
import logging
import time
import gc
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import httpx
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Minimal FastAPI app
app = FastAPI(
    title="ZombieCoder Gateway - Minimal",
    description="Ultra-minimal AI agent routing",
    version="1.0.0"
)

# Minimal agent configurations
AGENTS = {
    "bengali_nlp": {"url": "http://127.0.0.1:8002", "timeout": 8},
    "code_generation": {"url": "http://127.0.0.1:8003", "timeout": 8},
    "code_review": {"url": "http://127.0.0.1:8004", "timeout": 6},
    "documentation": {"url": "http://127.0.0.1:8005", "timeout": 6},
    "testing": {"url": "http://127.0.0.1:8006", "timeout": 6},
    "deployment": {"url": "http://127.0.0.1:8007", "timeout": 6},
    "voice_processor": {"url": "http://127.0.0.1:8014", "timeout": 6}
}

# Simple model mappings
MODELS = {
    "gpt-3.5-turbo": "bengali_nlp",
    "gpt-4": "code_review",
    "codex": "code_generation",
    "claude": "documentation"
}

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    max_tokens: Optional[int] = 50  # Minimal default
    temperature: Optional[float] = 0.7

# Simple cache (in-memory, minimal)
simple_cache = {}
CACHE_SIZE_LIMIT = 10

def get_cached_response(key: str) -> Optional[Dict]:
    """Get cached response"""
    return simple_cache.get(key)

def cache_response(key: str, response: Dict):
    """Cache response with size limit"""
    if len(simple_cache) >= CACHE_SIZE_LIMIT:
        # Remove oldest entry
        oldest_key = next(iter(simple_cache))
        del simple_cache[oldest_key]
    simple_cache[key] = response

def route_to_agent(model: str, messages: List[ChatMessage]) -> str:
    """Minimal routing logic"""
    content = messages[-1].content.lower()
    
    # Quick Bengali detection
    if any(char in content for char in "আইউএকখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহড়ঢয়ৎ"):
        return "bengali_nlp"
    
    # Quick keyword matching
    if any(word in content for word in ["review", "check", "analyze"]):
        return "code_review"
    elif any(word in content for word in ["test", "testing"]):
        return "testing"
    elif any(word in content for word in ["deploy", "docker"]):
        return "deployment"
    elif any(word in content for word in ["doc", "documentation"]):
        return "documentation"
    elif any(word in content for word in ["create", "generate", "write", "code"]):
        return "code_generation"
    
    # Model-based fallback
    return MODELS.get(model, "code_generation")

@app.on_event("startup")
async def startup_event():
    """Minimal startup"""
    logger.info("🚀 Starting Minimal ZombieCoder Gateway...")
    # Force garbage collection
    gc.collect()
    logger.info("✅ Minimal Gateway started!")

@app.on_event("shutdown")
async def shutdown_event():
    """Clean shutdown"""
    logger.info("🛑 Shutting down Minimal Gateway...")
    simple_cache.clear()
    gc.collect()

@app.get("/health")
async def health_check():
    """Minimal health check"""
    return {
        "status": "healthy",
        "gateway": "zombiecoder-minimal",
        "timestamp": time.time(),
        "cache_size": len(simple_cache),
        "memory_optimized": True
    }

@app.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest):
    """Minimal chat completions"""
    try:
        # Check cache first
        cache_key = f"{request.model}:{request.messages[-1].content[:50]}"
        cached_response = get_cached_response(cache_key)
        if cached_response:
            return JSONResponse(content=cached_response)
        
        # Route to agent
        agent_name = route_to_agent(request.model, request.messages)
        agent_url = AGENTS[agent_name]["url"]
        timeout = AGENTS[agent_name]["timeout"]
        
        # Make request with minimal timeout
        async with httpx.AsyncClient(timeout=timeout) as client:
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
                cache_response(cache_key, result)
                
                # Add minimal metadata
                if "usage" in result:
                    result["usage"]["gateway"] = "minimal"
                    result["usage"]["agent"] = agent_name
                
                return JSONResponse(content=result)
            else:
                raise HTTPException(status_code=response.status_code, detail="Agent error")
                
    except Exception as e:
        logger.error(f"Gateway error: {e}")
        # Force garbage collection on error
        gc.collect()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/v1/models")
async def list_models():
    """List available models"""
    return {
        "object": "list",
        "data": [
            {"id": model, "object": "model", "created": int(time.time())}
            for model in MODELS.keys()
        ]
    }

@app.get("/monitoring/memory")
async def get_memory_status():
    """Get memory status"""
    import psutil
    return {
        "gateway": "minimal",
        "cache_size": len(simple_cache),
        "system_memory_mb": round(psutil.virtual_memory().used / 1024 / 1024, 2),
        "system_memory_percent": psutil.virtual_memory().percent,
        "optimized": True
    }

if __name__ == "__main__":
    logger.info("🚀 Starting ZombieCoder Minimal Gateway...")
    logger.info(f"📡 Available Agents: {len(AGENTS)}")
    logger.info(f"🤖 Available Models: {len(MODELS)}")
    logger.info("🔗 OpenAI API Base: http://127.0.0.1:8001/v1")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001,
        log_level="warning",  # Minimal logging
        access_log=False,     # No access logs
        workers=1,           # Single worker
        loop="asyncio"       # Use asyncio loop
    )

