#!/usr/bin/env python3
"""
ZombieCoder OpenAI Router Gateway - Memory Optimized Version
Unified OpenAI-compatible API for all agents with memory optimization
"""

import asyncio
import json
import logging
import time
import uuid
from typing import Dict, List, Optional, Any
from fastapi import FastAPI, HTTPException, Header, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import httpx
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Agent Configuration
AGENTS = {
    "bengali_nlp": {"url": "http://127.0.0.1:8002", "name": "Bengali NLP", "type": "language"},
    "code_generation": {"url": "http://127.0.0.1:8003", "name": "Code Generation", "type": "coding"},
    "code_review": {"url": "http://127.0.0.1:8004", "name": "Code Review", "type": "coding"},
    "documentation": {"url": "http://127.0.0.1:8005", "name": "Documentation", "type": "writing"},
    "testing": {"url": "http://127.0.0.1:8006", "name": "Testing", "type": "coding"},
    "deployment": {"url": "http://127.0.0.1:8007", "name": "Deployment", "type": "infrastructure"},
    "voice_processor": {"url": "http://127.0.0.1:8014", "name": "Voice Processor", "type": "audio"}
}

# OpenAI-compatible Models - Fixed routing
OPENAI_MODELS = {
    "gpt-3.5-turbo": "bengali_nlp",  # Keep for Bengali queries
    "gpt-4": "code_review",          # Fixed: Code review tasks
    "gpt-4-turbo": "testing",        # Fixed: Testing tasks
    "codex": "code_generation",      # Keep: Code generation
    "davinci-codex": "deployment",   # Fixed: Deployment tasks
    "claude-instant": "documentation", # Keep: Documentation
    "claude": "documentation",       # Keep: Documentation
    "tts-1": "voice_processor",      # Keep: Voice processing
    "whisper-1": "voice_processor"   # Keep: Voice processing
}

app = FastAPI(
    title="ZombieCoder OpenAI Gateway - Memory Optimized",
    description="Unified OpenAI-compatible API for Multi-Agent System with Memory Optimization",
    version="2.2.1"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple in-memory cache (memory optimized)
class SimpleCache:
    def __init__(self, max_size: int = 20, ttl: int = 1800):
        self.cache = {}
        self.max_size = max_size
        self.ttl = ttl
    
    def get(self, key: str) -> Optional[Dict[str, Any]]:
        if key in self.cache:
            entry = self.cache[key]
            if time.time() - entry["timestamp"] < self.ttl:
                return entry["data"]
            else:
                del self.cache[key]
        return None
    
    def set(self, key: str, data: Dict[str, Any]):
        if len(self.cache) >= self.max_size:
            # Remove oldest entry
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k]["timestamp"])
            del self.cache[oldest_key]
        
        self.cache[key] = {
            "data": data,
            "timestamp": time.time()
        }
    
    def clear(self):
        self.cache.clear()
    
    def stats(self):
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "ttl": self.ttl
        }

# Global cache instance
simple_cache = SimpleCache()

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize optimization systems on startup"""
    logger.info("🚀 Starting ZombieCoder Gateway with Memory Optimization...")
    logger.info("✅ Memory-optimized gateway ready!")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 Shutting down ZombieCoder Gateway...")
    simple_cache.clear()
    logger.info("✅ Gateway shutdown completed")

# Pydantic Models
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionsRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    stream: bool = False
    temperature: float = 0.7
    max_tokens: int = 1000
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0

class AudioSpeechRequest(BaseModel):
    model: str
    input: str
    voice: str = "alloy"
    response_format: str = "mp3"
    speed: float = 1.0

# Routing Logic
async def route_to_agent(model: str, messages: List[ChatMessage]) -> tuple[str, str]:
    """Route request to appropriate agent based on model and content - IMPROVED"""
    
    # Get content for analysis
    content = " ".join([msg.content for msg in messages if msg.role == "user"])
    content_lower = content.lower()
    
    # Priority 1: Content-based routing (most specific first)
    
    # Bengali language detection (highest priority for Bengali content)
    bengali_chars = "আইউএকখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহড়ঢ়য়ৎ"
    if any(char in content for char in bengali_chars):
        return "bengali_nlp", AGENTS["bengali_nlp"]["url"]
    
    # Review keywords (high priority)
    review_keywords = ["review", "check", "analyze", "security", "bug", "error", "fix", "improve", "optimize"]
    if any(keyword in content_lower for keyword in review_keywords):
        return "code_review", AGENTS["code_review"]["url"]
    
    # Testing keywords (high priority)
    test_keywords = ["test", "unit test", "pytest", "assert", "mock", "coverage", "testing", "spec", "validate"]
    if any(keyword in content_lower for keyword in test_keywords):
        return "testing", AGENTS["testing"]["url"]
    
    # Deployment keywords (high priority)
    deploy_keywords = ["deploy", "docker", "kubernetes", "server", "production", "infrastructure", "container", "ci/cd", "pipeline"]
    if any(keyword in content_lower for keyword in deploy_keywords):
        return "deployment", AGENTS["deployment"]["url"]
    
    # Documentation keywords (medium priority)
    doc_keywords = ["documentation", "doc", "readme", "api", "guide", "manual", "tutorial", "explain", "describe"]
    if any(keyword in content_lower for keyword in doc_keywords):
        return "documentation", AGENTS["documentation"]["url"]
    
    # Code generation keywords (medium priority)
    code_keywords = ["create", "generate", "write", "build", "function", "class", "def", "import", "code", "program", "script", "algorithm"]
    if any(keyword in content_lower for keyword in code_keywords):
        return "code_generation", AGENTS["code_generation"]["url"]
    
    # Voice/Audio keywords (low priority)
    audio_keywords = ["speech", "audio", "voice", "sound", "tts", "text-to-speech", "speak"]
    if any(keyword in content_lower for keyword in audio_keywords):
        return "voice_processor", AGENTS["voice_processor"]["url"]
    
    # Priority 2: Model-based routing (fallback)
    if model in OPENAI_MODELS:
        agent_key = OPENAI_MODELS[model]
        return agent_key, AGENTS[agent_key]["url"]
    
    # Priority 3: Default fallback
    return "code_generation", AGENTS["code_generation"]["url"]

async def call_agent(agent_url: str, payload: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
    """Call agent with optimized connection"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(f"{agent_url}/v1/chat/completions", json=payload, headers=headers)
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Agent {agent_url} returned status {response.status_code}")
                return {"error": f"Agent returned status {response.status_code}"}
    except Exception as e:
        logger.error(f"Error calling agent {agent_url}: {str(e)}")
        return {"error": "Agent communication error", "details": str(e)}

@app.get("/v1/models")
async def list_models():
    """List available models"""
    return {
        "object": "list",
        "data": [
            {
                "id": model,
                "object": "model",
                "created": int(time.time()),
                "owned_by": "zombiecoder",
                "permission": [],
                "root": model,
                "parent": None
            }
            for model in OPENAI_MODELS.keys()
        ]
    }

@app.post("/v1/chat/completions")
async def chat_completions(
    request: ChatCompletionsRequest,
    authorization: Optional[str] = Header(None),
    x_session_id: Optional[str] = Header(None)
):
    """OpenAI-compatible chat completions endpoint with memory optimization"""
    try:
        # Check authorization
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Invalid authorization header")
        
        # Route to appropriate agent
        agent_key, agent_url = await route_to_agent(request.model, request.messages)
        
        # Get user query for cache check
        user_query = " ".join([msg.content for msg in request.messages if msg.role == "user"])
        cache_key = f"{agent_key}:{hash(user_query)}"
        
        # Check cache first
        cached_response = simple_cache.get(cache_key)
        if cached_response:
            logger.info(f"🎯 Cache hit for {agent_key}: {user_query[:50]}...")
            cached_response["meta"] = {
                "gateway": True,
                "routed_to": agent_key,
                "agent_url": agent_url,
                "cached": True,
                "cache_hit": True
            }
            return cached_response
        
        logger.info(f"Routing request to {agent_key} ({agent_url})")
        
        # Prepare headers for agent call
        headers = {
            "Content-Type": "application/json",
            "Authorization": authorization,
        }
        if x_session_id:
            headers["X-Session-ID"] = x_session_id
        
        # Prepare payload for agent
        payload = {
            "model": request.model,
            "messages": [{"role": msg.role, "content": msg.content} for msg in request.messages],
            "stream": request.stream,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
            "top_p": request.top_p,
            "frequency_penalty": request.frequency_penalty,
            "presence_penalty": request.presence_penalty
        }
        
        # Call agent
        agent_response = await call_agent(agent_url, payload, headers)
        
        if "error" in agent_response:
            raise HTTPException(status_code=500, detail=agent_response["error"])
        
        # Add gateway metadata
        if "meta" not in agent_response:
            agent_response["meta"] = {}
        
        agent_response["meta"]["gateway"] = True
        agent_response["meta"]["routed_to"] = agent_key
        agent_response["meta"]["agent_url"] = agent_url
        agent_response["meta"]["cached"] = False
        agent_response["meta"]["cache_hit"] = False
        
        # Cache the response
        simple_cache.set(cache_key, agent_response)
        
        return agent_response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Gateway error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/v1/audio/speech")
async def audio_speech(
    request: AudioSpeechRequest,
    authorization: Optional[str] = Header(None)
):
    """OpenAI-compatible audio speech endpoint"""
    try:
        # Check authorization
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Invalid authorization header")
        
        # Route to voice processor
        agent_url = AGENTS["voice_processor"]["url"]
        
        # Prepare headers and payload
        headers = {
            "Content-Type": "application/json",
            "Authorization": authorization
        }
        
        payload = {
            "model": request.model,
            "input": request.input,
            "voice": request.voice,
            "response_format": request.response_format,
            "speed": request.speed
        }
        
        # Call voice processor
        agent_response = await call_agent(agent_url, payload, headers)
        
        if "error" in agent_response:
            raise HTTPException(status_code=500, detail=agent_response["error"])
        
        return agent_response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Audio gateway error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint with optimization status"""
    health_status = {"status": "healthy", "gateway": "zombiecoder", "timestamp": time.time()}
    
    # Check all agents
    for agent_key, agent_info in AGENTS.items():
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{agent_info['url']}/health")
                health_status[agent_key] = "healthy" if response.status_code == 200 else "unhealthy"
        except:
            health_status[agent_key] = "unreachable"
    
    # Add optimization system status
    cache_stats = simple_cache.stats()
    health_status["optimizations"] = {
        "cache": {
            "active": True,
            "size": cache_stats["size"],
            "max_size": cache_stats["max_size"],
            "ttl": cache_stats["ttl"]
        },
        "memory_optimized": True,
        "version": "2.2.1"
    }
    
    return health_status

@app.get("/monitoring/cache")
async def get_cache_stats():
    """Get cache statistics"""
    return simple_cache.stats()

@app.post("/monitoring/cache/clear")
async def clear_cache():
    """Clear the cache"""
    simple_cache.clear()
    return {"message": "Cache cleared successfully"}

@app.get("/agents")
async def list_agents():
    """List all available agents"""
    return {
        "agents": AGENTS,
        "models": OPENAI_MODELS,
        "total_agents": len(AGENTS),
        "total_models": len(OPENAI_MODELS)
    }

if __name__ == "__main__":
    print("🚀 Starting ZombieCoder OpenAI Gateway - Memory Optimized...")
    print("📡 Available Agents:", len(AGENTS))
    print("🤖 Available Models:", len(OPENAI_MODELS))
    print("🔗 OpenAI API Base: http://127.0.0.1:8001/v1")
    print("📋 Models: http://127.0.0.1:8001/v1/models")
    print("💬 Chat: http://127.0.0.1:8001/v1/chat/completions")
    print("🎵 Audio: http://127.0.0.1:8001/v1/audio/speech")
    
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
