#!/usr/bin/env python3
"""
ZombieCoder OpenAI Router Gateway
Unified OpenAI-compatible API for all agents (8002-8007, 8014)
"""

import asyncio
import json
import logging
import time
import uuid
from typing import Dict, List, Optional, Any, AsyncGenerator
from fastapi import FastAPI, HTTPException, Header, Request, Response
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import httpx
import uvicorn
import os

# Import optimization systems
from optimized_cache_warmup import cache_warmup as cache_manager
from async_task_queue import task_queue_manager, TaskPriority, TaskStatus
from connection_pool_monitor import connection_monitor
from user_rate_limiter import user_rate_limiter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Agent Configuration
AGENTS = {
    "bengali_nlp": {"url": f"http://127.0.0.1:{os.getenv('BENGALI_NLP_PORT', '8002')}", "name": "Bengali NLP", "type": "language"},
    "code_generation": {"url": f"http://127.0.0.1:{os.getenv('CODE_GEN_PORT', '8003')}", "name": "Code Generation", "type": "coding"},
    "code_review": {"url": f"http://127.0.0.1:{os.getenv('CODE_REVIEW_PORT', '8004')}", "name": "Code Review", "type": "coding"},
    "documentation": {"url": f"http://127.0.0.1:{os.getenv('DOCS_PORT', '8005')}", "name": "Documentation", "type": "writing"},
    "testing": {"url": f"http://127.0.0.1:{os.getenv('TESTING_PORT', '8006')}", "name": "Testing", "type": "coding"},
    "deployment": {"url": f"http://127.0.0.1:{os.getenv('DEPLOY_PORT', '8007')}", "name": "Deployment", "type": "infrastructure"},
    "voice_processor": {"url": "http://127.0.0.1:8014", "name": "Voice Processor", "type": "audio"}
}

# OpenAI-compatible Models - Fine-tuned routing with dedicated model IDs
OPENAI_MODELS = {
    "gpt-3.5-turbo": "bengali_nlp",      # Keep for Bengali queries
    "gpt-4": "code_review",              # Fixed: Code review tasks
    "gpt-4-turbo": "testing",            # Fixed: Testing tasks
    "codex": "code_generation",          # Keep: Code generation
    "local-code-gen": "code_generation", # NEW: Dedicated code generation model
    "local-code-review": "code_review",  # NEW: Dedicated code review model
    "local-testing": "testing",          # NEW: Dedicated testing model
    "local-docs": "documentation",       # NEW: Dedicated documentation model
    "local-deploy": "deployment",        # NEW: Dedicated deployment model
    "davinci-codex": "deployment",       # Fixed: Deployment tasks
    "claude-instant": "documentation",   # Keep: Documentation
    "claude": "documentation",           # Keep: Documentation
    "tts-1": "voice_processor",          # Keep: Voice processing
    "whisper-1": "voice_processor"       # Keep: Voice processing
}

app = FastAPI(
    title="ZombieCoder OpenAI Gateway",
    description="Unified OpenAI-compatible API for Multi-Agent System with Advanced Optimization",
    version="2.2.0"
)

# Mount static files directory for HTML interfaces
if os.path.exists("public"):
    app.mount("/public", StaticFiles(directory="public"), name="public")
    logger.info("✅ Static files mounted: /public")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize optimization systems on startup"""
    logger.info("🚀 Starting ZombieCoder Gateway with Live Streaming Support...")
    
    # Start user rate limiter
    await user_rate_limiter.start_cleanup()
    logger.info("✅ User rate limiter started")
    
    # Load personal user configuration
    try:
        from personal_user_config import PERSONAL_USER_CONFIG, ALTERNATIVE_KEYS
        
        # Add main personal user
        success = user_rate_limiter.add_user(PERSONAL_USER_CONFIG)
        if success:
            logger.info(f"✅ Personal user loaded: {PERSONAL_USER_CONFIG['user_id']}")
        
        # Add alternative keys
        for tool, api_key in ALTERNATIVE_KEYS.items():
            config = PERSONAL_USER_CONFIG.copy()
            config["user_id"] = f"sahon_{tool}"
            config["api_key"] = api_key
            user_rate_limiter.add_user(config)
        
        logger.info("✅ Personal user configurations loaded")
    except Exception as e:
        logger.warning(f"⚠️ Failed to load personal user config: {str(e)}")
    
    # Start connection pool monitoring
    await connection_monitor.start_monitoring()
    logger.info("✅ Connection pool monitoring started")
    
    # Start task queue workers
    await task_queue_manager.start_workers()
    logger.info("✅ Task queue workers started")
    
    # Warm up cache (with delay to let gateway fully start)
    logger.info("🔥 Starting cache warmup...")
    await asyncio.sleep(5)  # Wait for gateway to be fully ready
    try:
        await cache_manager.warmup_cache_via_gateway()
        logger.info("✅ Cache warmup completed")
    except Exception as e:
        logger.warning(f"⚠️ Cache warmup failed: {str(e)}")
        logger.info("✅ Gateway started without cache warmup")
    
    logger.info("🎉 Gateway startup completed with all optimizations active!")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup optimization systems on shutdown"""
    logger.info("🛑 Shutting down ZombieCoder Gateway...")
    
    # Stop user rate limiter
    await user_rate_limiter.stop_cleanup()
    logger.info("✅ User rate limiter stopped")
    
    # Stop task queue workers
    await task_queue_manager.stop_workers()
    logger.info("✅ Task queue workers stopped")
    
    # Stop connection pool monitoring
    await connection_monitor.stop_monitoring()
    logger.info("✅ Connection pool monitoring stopped")
    
    logger.info("✅ Gateway shutdown completed")

# Pydantic Models
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionsRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    stream: Optional[bool] = False
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 1000
    top_p: Optional[float] = 1.0
    frequency_penalty: Optional[float] = 0.0
    presence_penalty: Optional[float] = 0.0

class AudioSpeechRequest(BaseModel):
    model: str = "tts-1"
    input: str
    voice: str = "alloy"
    response_format: str = "mp3"
    speed: float = 1.0

async def route_to_agent(model: str, messages: List[ChatMessage]) -> tuple[str, str]:
    """Route request to appropriate agent based on model and content - FINE-TUNED"""
    
    # Priority 1: Model-based routing (highest priority for dedicated models)
    if model in OPENAI_MODELS:
        agent_key = OPENAI_MODELS[model]
        return agent_key, AGENTS[agent_key]["url"]
    
    # Get content for analysis
    content = " ".join([msg.content for msg in messages if msg.role == "user"])
    content_lower = content.lower()
    
    # Priority 2: Content-based routing (fallback for generic models)
    
    # Code generation keywords (highest priority for coding tasks)
    code_keywords = ["write code", "generate code", "create function", "write function", "build function", "make api", "build a class", "function", "code", "program", "script", "algorithm", "কোড", "ফাংশন", "প্রোগ্রাম", "স্ক্রিপ্ট", "লিখো", "তৈরি করো", "বানাও"]
    if any(keyword in content_lower for keyword in code_keywords):
        return "code_generation", AGENTS["code_generation"]["url"]
    
    # Review keywords (high priority for analysis tasks)
    review_keywords = ["review", "check", "analyze", "security", "bug", "error", "fix", "improve", "optimize", "debug", "inspect", "audit", "refactor", "পরীক্ষা করো", "বাগ", "ত্রুটি", "সমস্যা", "ভুল", "ঠিক করো"]
    if any(keyword in content_lower for keyword in review_keywords):
        return "code_review", AGENTS["code_review"]["url"]
    
    # Testing keywords (high priority for testing tasks)
    test_keywords = ["test", "unit test", "pytest", "assert", "mock", "coverage", "testing", "spec", "validate", "verify", "check", "টেস্ট", "পরীক্ষা", "যাচাই", "চেক"]
    if any(keyword in content_lower for keyword in test_keywords):
        return "testing", AGENTS["testing"]["url"]
    
    # Deployment keywords (high priority for infrastructure tasks)
    deploy_keywords = ["deploy", "docker", "kubernetes", "server", "production", "infrastructure", "container", "ci/cd", "pipeline", "hosting", "publish", "ডিপ্লয়", "সার্ভার", "হোস্টিং", "পাবলিশ"]
    if any(keyword in content_lower for keyword in deploy_keywords):
        return "deployment", AGENTS["deployment"]["url"]
    
    # Documentation keywords (medium priority for writing tasks)
    doc_keywords = ["documentation", "doc", "readme", "api", "guide", "manual", "tutorial", "explain", "describe", "document", "user guide", "api docs", "ডকুমেন্ট", "ব্যাখ্যা", "বর্ণনা", "ম্যানুয়াল", "গাইড"]
    if any(keyword in content_lower for keyword in doc_keywords):
        return "documentation", AGENTS["documentation"]["url"]
    
    # Voice/Audio keywords (low priority)
    audio_keywords = ["speech", "audio", "voice", "sound", "tts", "text-to-speech", "speak"]
    if any(keyword in content_lower for keyword in audio_keywords):
        return "voice_processor", AGENTS["voice_processor"]["url"]
    
    # Bengali language detection (fallback for Bengali content)
    bengali_count = sum(1 for ch in content if '\u0980' <= ch <= '\u09FF')
    alpha_count = sum(1 for ch in content if ch.isalpha())
    if bengali_count >= 3 or (alpha_count > 0 and (bengali_count / alpha_count) > 0.3):
        return "bengali_nlp", AGENTS["bengali_nlp"]["url"]
    
    # Priority 3: Default fallback (changed from bengali_nlp to code_generation)
    return "code_generation", AGENTS["code_generation"]["url"]

async def call_agent(agent_url: str, payload: dict, headers: dict) -> dict:
    """Call individual agent with error handling"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{agent_url}/v1/chat/completions",
                json=payload,
                headers=headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Agent {agent_url} returned {response.status_code}: {response.text}")
                return {
                    "error": f"Agent error: {response.status_code}",
                    "details": response.text
                }
    except httpx.TimeoutException:
        logger.error(f"Timeout calling agent {agent_url}")
        return {"error": "Agent timeout", "details": "Request timed out"}
    except Exception as e:
        logger.error(f"Error calling agent {agent_url}: {str(e)}")
        return {"error": "Agent communication error", "details": str(e)}

async def stream_agent_response(agent_url: str, payload: dict, headers: dict) -> AsyncGenerator[str, None]:
    """Stream response from agent"""
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream(
                "POST",
                f"{agent_url}/v1/chat/completions",
                json=payload,
                headers=headers
            ) as response:
                if response.status_code == 200:
                    async for chunk in response.aiter_text():
                        if chunk.strip():
                            yield chunk
                else:
                    error_msg = f"data: {json.dumps({'error': f'Agent error: {response.status_code}'})}\n\n"
                    yield error_msg
    except Exception as e:
        error_msg = f"data: {json.dumps({'error': f'Streaming error: {str(e)}'})}\n\n"
        yield error_msg

async def simulate_streaming_response(content: str, model: str, agent: str) -> AsyncGenerator[str, None]:
    """Simulate streaming response for testing when agents are not available"""
    words = content.split()
    chunk_size = 3  # Send 3 words at a time
    
    for i in range(0, len(words), chunk_size):
        chunk_words = words[i:i + chunk_size]
        chunk_content = " ".join(chunk_words)
        
        # Create streaming response chunk
        chunk_data = {
            "id": f"chatcmpl-{uuid.uuid4()}",
            "object": "chat.completion.chunk",
            "created": int(time.time()),
            "model": model,
            "choices": [{
                "index": 0,
                "delta": {
                    "content": chunk_content + " " if i + chunk_size < len(words) else chunk_content
                },
                "finish_reason": None if i + chunk_size < len(words) else "stop"
            }],
            "meta": {
                "gateway": True,
                "routed_to": agent,
                "streaming": True
            }
        }
        
        yield f"data: {json.dumps(chunk_data)}\n\n"
        await asyncio.sleep(0.1)  # Simulate streaming delay
    
    # Send final chunk
    final_chunk = {
        "id": f"chatcmpl-{uuid.uuid4()}",
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": model,
        "choices": [{
            "index": 0,
            "delta": {},
            "finish_reason": "stop"
        }]
    }
    yield f"data: {json.dumps(final_chunk)}\n\n"
    yield "data: [DONE]\n\n"

async def stream_response(agent_url: str, payload: dict, headers: dict, agent_key: str, task_id: str, priority: TaskPriority) -> AsyncGenerator[str, None]:
    """Stream response from agent - NO SIMULATION, ONLY REAL RESPONSES"""
    try:
        # Try to connect to actual agent
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{agent_url}/health")
            if response.status_code == 200:
                # Agent is available, stream from it
                logger.info(f"🔄 Streaming from live agent: {agent_key}")
                async for chunk in stream_agent_response(agent_url, payload, headers):
                    yield chunk
                return
    except Exception as e:
        logger.error(f"❌ Agent {agent_key} unavailable: {str(e)}")
    
    # Agent not available - Return ERROR instead of simulated response
    logger.error(f"🚫 Agent {agent_key} is not available. Returning error response.")
    error_chunk = {
        "id": f"chatcmpl-error-{uuid.uuid4()}",
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": payload.get("model", "unknown"),
        "choices": [{
            "index": 0,
            "delta": {
                "content": f"\n\n❌ Error: Agent '{agent_key}' is not available.\nPlease ensure the agent is running on {agent_url}\n\n"
            },
            "finish_reason": None
        }],
        "error": {
            "message": f"Agent {agent_key} unavailable at {agent_url}",
            "type": "agent_unavailable",
            "agent_key": agent_key,
            "agent_url": agent_url
        }
    }
    yield f"data: {json.dumps(error_chunk)}\n\n"
    
    # Send final chunk
    final_chunk = {
        "id": f"chatcmpl-error-{uuid.uuid4()}",
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": payload.get("model", "unknown"),
        "choices": [{
            "index": 0,
            "delta": {},
            "finish_reason": "stop"
        }],
        "error": {
            "message": f"Agent {agent_key} unavailable",
            "type": "agent_unavailable"
        }
    }
    yield f"data: {json.dumps(final_chunk)}\n\n"
    yield "data: [DONE]\n\n"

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
    """OpenAI-compatible chat completions endpoint with advanced optimization"""
    # Record request start time for latency calculation
    import time as time_module
    request._start_time = time_module.time()
    try:
        # Check authorization
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Invalid authorization header")
        
        # Extract API key and validate rate limits
        api_key = authorization.replace("Bearer ", "")
        
        # Calculate estimated tokens for this request
        estimated_tokens = sum(len(msg.content.split()) for msg in request.messages) * 1.3  # Rough estimation
        estimated_tokens = int(estimated_tokens) + (request.max_tokens or 1000)
        
        # Validate request against rate limits
        validation_result = await user_rate_limiter.validate_request(api_key, estimated_tokens)
        if not validation_result["valid"]:
            logger.warning(f"🚫 Rate limit exceeded: {validation_result['error']}")
            raise HTTPException(
                status_code=429, 
                detail={
                    "error": validation_result["error"],
                    "error_code": validation_result.get("error_code", "RATE_LIMIT_EXCEEDED")
                }
            )
        
        # Route to appropriate agent
        agent_key, agent_url = await route_to_agent(request.model, request.messages)
        
        # Get user query for cache check
        user_query = " ".join([msg.content for msg in request.messages if msg.role == "user"])
        
        # TODO: Cache check disabled temporarily - get_cached_response method not implemented
        # if not request.stream:
        #     cached_response = await cache_manager.get_cached_response(user_query, agent_key)
        #     if cached_response:
        #         logger.info(f"🎯 Cache hit for {agent_key}: {user_query[:50]}...")
        #         return cached_response
        
        logger.info(f"Routing request to {agent_key} ({agent_url}) - Streaming: {request.stream}")
        
        # Determine priority based on query type
        priority = TaskPriority.NORMAL
        if any(keyword in user_query.lower() for keyword in ["urgent", "asap", "critical", "error", "bug"]):
            priority = TaskPriority.HIGH
        elif any(keyword in user_query.lower() for keyword in ["review", "check", "analyze"]):
            priority = TaskPriority.NORMAL
        else:
            priority = TaskPriority.LOW
        
        # Add task to queue for processing
        task_id = await task_queue_manager.add_task(agent_key, user_query, priority)
        logger.info(f"📥 Added task {task_id} to {agent_key} queue (Priority: {priority.name})")
        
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
        
        # Handle streaming vs non-streaming
        if request.stream:
            # Return streaming response
            return StreamingResponse(
                stream_response(agent_url, payload, headers, agent_key, task_id, priority),
                media_type="text/plain"
            )
        else:
            # Non-streaming response - Check if agent is available first
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    health_check = await client.get(f"{agent_url}/health")
                    if health_check.status_code != 200:
                        raise HTTPException(
                            status_code=503,
                            detail={
                                "error": f"Agent '{agent_key}' is not available",
                                "error_type": "agent_unavailable",
                                "agent_key": agent_key,
                                "agent_url": agent_url,
                                "message": f"Please ensure the agent is running on {agent_url}"
                            }
                        )
            except httpx.RequestError as e:
                raise HTTPException(
                    status_code=503,
                    detail={
                        "error": f"Agent '{agent_key}' is not reachable",
                        "error_type": "agent_unreachable",
                        "agent_key": agent_key,
                        "agent_url": agent_url,
                        "message": f"Cannot connect to agent at {agent_url}. Please start the agent."
                    }
                )
            
            # Agent is available, make request
            agent_response = await connection_monitor.make_request(
                f"{agent_url}/v1/chat/completions",
                payload,
                agent_key,
                headers
            )
            
            if "error" in agent_response:
                raise HTTPException(status_code=500, detail=agent_response["error"])
            
            # Add comprehensive gateway metadata
            import time as time_module
            if "meta" not in agent_response:
                agent_response["meta"] = {}
            
            # Core routing metadata
            agent_response["meta"]["gateway"] = True
            agent_response["meta"]["routed_to"] = agent_key
            agent_response["meta"]["agent_url"] = agent_url
            agent_response["meta"]["task_id"] = task_id
            agent_response["meta"]["priority"] = priority.name
            
            # Provider and model information
            agent_response["meta"]["provider"] = "local"  # Local Ollama-based system
            agent_response["meta"]["model_source"] = "ollama"  # Using Ollama models
            agent_response["meta"]["model_name"] = payload.get("model", "unknown")
            agent_response["meta"]["base_model"] = "deepseek-coder:1.3b"  # Base Ollama model
            
            # ZombieCoder Identity Metadata
            agent_response["meta"]["agent_name"] = "ZombieCoder"
            agent_response["meta"]["tagline"] = "যেখানে কোড ও কথা বলে"
            agent_response["meta"]["owner"] = "Sahon Srabon"
            agent_response["meta"]["company"] = "Developer Zone"
            agent_response["meta"]["contact"] = "+880 1323-626282"
            agent_response["meta"]["address"] = "235 south pirarbag, Amtala Bazar, Mirpur -60 feet"
            agent_response["meta"]["website"] = "https://zombiecoder.my.id/"
            agent_response["meta"]["email"] = "infi@zombiecoder.my.id"
            agent_response["meta"]["version"] = "1.0.0-alpha"
            
            # Response source chain
            agent_response["meta"]["response_chain"] = [
                {"step": 1, "service": "gateway", "port": 8001},
                {"step": 2, "service": agent_key, "port": agent_url.split(":")[-1] if ":" in agent_url else "unknown"},
                {"step": 3, "service": "ollama_model_service", "port": 5252},
                {"step": 4, "service": "ollama_local", "port": 11434}
            ]
            
            # Timing and performance
            request_start = getattr(request, '_start_time', time_module.time())
            total_latency = (time_module.time() - request_start) * 1000
            agent_response["meta"]["latency_ms"] = round(total_latency, 2)
            agent_response["meta"]["timestamp"] = time_module.time()
            agent_response["meta"]["timestamp_iso"] = time_module.strftime("%Y-%m-%dT%H:%M:%S", time_module.gmtime())
            
            # Cache status
            agent_response["meta"]["cached"] = False
            agent_response["meta"]["cache_hit"] = False
            
            # Log automatically (already configured in logging)
            logger.info(f"✅ Response metadata: provider=local, model={payload.get('model')}, agent={agent_key}, latency={total_latency:.2f}ms")
            
            # Record token usage
            actual_tokens = agent_response.get("usage", {}).get("total_tokens", estimated_tokens)
            await user_rate_limiter.record_usage(api_key, actual_tokens)
            
            return agent_response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Gateway error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/v1/chat/stream")
async def chat_stream(request: Request):
    """Placeholder for live streaming endpoint.
    Returns a simple JSON response for now so clients probing /v1/chat/stream
    do not receive 404. This can be expanded into SSE or WebSocket streaming.
    """
    # If client disconnects early, FastAPI will raise; this is a lightweight guard.
    if await request.is_disconnected():
        return {"status": "disconnected"}
    return {"status": "ok", "message": "Streaming endpoint placeholder active."}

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
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{agent_url}/v1/audio/speech",
                json=payload,
                headers=headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(status_code=response.status_code, detail=response.text)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Audio gateway error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ping")
async def ping():
    """Zombie Truth Pulse - Verify local operation"""
    return {
        "status": "alive",
        "provider": "local",
        "gateway": "ZombieCoder",
        "version": "1.0.0-alpha",
        "agent_name": "ZombieCoder",
        "tagline": "যেখানে কোড ও কথা বলে",
        "owner": "Sahon Srabon",
        "company": "Developer Zone",
        "local_verified": True,
        "cloud_dependency": False
    }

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
    cache_stats = cache_manager.get_cache_stats()
    queue_stats = task_queue_manager.get_overall_stats()
    health_status["optimizations"] = {
        "cache": {
            "active": True,
            "hit_rate": cache_stats.get("hit_rate", 0.0),
            "cache_size": cache_stats.get("cache_size", 0)
        },
        "task_queue": {
            "active": queue_stats.get("system_load", {}).get("running", False),
            "total_tasks": queue_stats.get("total_tasks", 0),
            "active_workers": queue_stats.get("system_load", {}).get("active_workers", 0)
        },
        "connection_pool": {
            "active": connection_monitor.monitoring,
            "health_score": connection_monitor.get_health_status().get("health_score", 0.0),
            "status": connection_monitor.get_health_status().get("status", "unknown")
        },
        "streaming": {
            "supported": True,
            "live_streaming": True
        }
    }
    
    return health_status

@app.get("/usage/{api_key}")
async def get_usage_stats(api_key: str):
    """Get usage statistics for a user"""
    stats = user_rate_limiter.get_usage_stats(api_key)
    if not stats:
        raise HTTPException(status_code=404, detail="User not found")
    return stats

@app.get("/monitoring/cache")
async def get_cache_stats():
    """Get cache statistics"""
    return cache_manager.get_cache_stats()

@app.get("/monitoring/task-queue")
async def get_task_queue_stats():
    """Get task queue statistics"""
    return task_queue_manager.get_queue_stats()

@app.get("/monitoring/connection-pool")
async def get_connection_pool_stats():
    """Get connection pool statistics"""
    return connection_monitor.get_connection_stats()

@app.get("/monitoring/performance")
async def get_performance_report():
    """Get detailed performance report"""
    return connection_monitor.get_performance_report()

@app.get("/monitoring/health")
async def get_health_status():
    """Get overall health status"""
    return connection_monitor.get_health_status()

@app.post("/monitoring/cache/clear")
async def clear_cache():
    """Clear the cache"""
    cache_manager.clear_cache()
    return {"message": "Cache cleared successfully"}

@app.post("/monitoring/cache/warmup")
async def warmup_cache():
    """Manually trigger cache warmup"""
    results = await cache_manager.warmup_cache_via_gateway()
    return {"message": "Cache warmup completed", "results": results}

@app.get("/agents")
async def list_agents():
    """List all available agents"""
    return {
        "agents": AGENTS,
        "models": OPENAI_MODELS,
        "total_agents": len(AGENTS),
        "total_models": len(OPENAI_MODELS),
        "streaming_supported": True
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "ZombieCoder OpenAI Gateway with Live Streaming",
        "status": "healthy",
        "version": "3.0.0",
        "features": ["streaming", "multi-agent", "optimization", "cache", "task-queue"],
        "endpoints": {
            "chat": "/v1/chat/completions",
            "models": "/v1/models",
            "audio": "/v1/audio/speech",
            "health": "/health",
            "docs": "/docs"
        }
    }

if __name__ == "__main__":
    print("🚀 Starting ZombieCoder OpenAI Gateway with Live Streaming...")
    print(f"📡 Available Agents: {len(AGENTS)}")
    print(f"🤖 Available Models: {len(OPENAI_MODELS)}")
    print("🔗 OpenAI API Base: http://127.0.0.1:8001/v1")
    print("📋 Models: http://127.0.0.1:8001/v1/models")
    print("💬 Chat: http://127.0.0.1:8001/v1/chat/completions")
    print("🎵 Audio: http://127.0.0.1:8001/v1/audio/speech")
    print("🔄 Live Streaming: Supported")
    
    uvicorn.run(app, host="0.0.0.0", port=8001)
