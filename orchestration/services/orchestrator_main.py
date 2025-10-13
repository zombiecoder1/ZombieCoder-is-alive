"""
Orchestrator Main Service
FastAPI-based orchestrator that routes requests to appropriate agents using intelligent routing.
"""

import os
import sys
import uuid
import time
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add services directory to Python path
services_dir = Path(__file__).parent
sys.path.insert(0, str(services_dir))

# Import orchestration services
from intent_classifier import get_classifier
from agent_client import get_agent_client
from prompt_builder import get_prompt_builder
from report_generator import get_report_generator

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Orchestrator Service",
    description="Smart routing orchestrator for multi-agent system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response Models
class OrchestrationRequest(BaseModel):
    query: str
    context: Optional[Dict] = {}
    stream: bool = False
    intent_hint: Optional[str] = None
    agent_preference: Optional[str] = None


class OrchestrationResponse(BaseModel):
    task_id: str
    intent: str
    selected_agent: str
    response: Any
    metadata: Dict[str, Any]


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize orchestrator on startup"""
    logger.info("🚀 Starting Orchestrator Service...")
    
    # Initialize services
    classifier = get_classifier()
    agent_client = get_agent_client()
    prompt_builder = get_prompt_builder()
    report_gen = get_report_generator()
    
    logger.info(f"✅ Loaded {len(classifier.get_all_intents())} intents")
    logger.info(f"✅ Loaded {len(agent_client.get_all_agents())} agents")
    logger.info(f"✅ Loaded {len(prompt_builder.get_all_templates())} templates")
    logger.info("🎉 Orchestrator ready!")


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    agent_client = get_agent_client()
    agents_status = await agent_client.get_agents_status()
    
    healthy_count = sum(1 for a in agents_status.values() if a['healthy'])
    total_count = len(agents_status)
    
    return {
        "status": "healthy",
        "service": "orchestrator",
        "timestamp": datetime.now().isoformat(),
        "agents": {
            "total": total_count,
            "healthy": healthy_count,
            "unhealthy": total_count - healthy_count
        }
    }


# Main orchestration endpoint
@app.post("/orchestrate")
async def orchestrate(request: OrchestrationRequest):
    """
    Main orchestration endpoint - routes requests to appropriate agents
    
    Flow:
    1. Detect intent from query
    2. Select appropriate agent based on intent and capabilities
    3. Build prompt using templates
    4. Call agent with retry and fallback
    5. Generate report
    6. Return response
    """
    task_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        logger.info(f"Task {task_id}: Processing query: {request.query[:100]}...")
        
        # Step 1: Intent Classification
        classifier = get_classifier()
        intent_name, agent_route, confidence, intent_meta = classifier.classify(request.query)
        
        logger.info(
            f"Task {task_id}: Intent={intent_name}, Agent={agent_route}, "
            f"Confidence={confidence:.2f}"
        )
        
        # Use agent preference if provided
        if request.agent_preference:
            agent_route = request.agent_preference
            logger.info(f"Task {task_id}: Using preferred agent: {agent_route}")
        
        # Step 2: Build Prompt
        prompt_builder = get_prompt_builder()
        context_docs = request.context.get('docs', '')
        
        enhanced_query = prompt_builder.build_prompt_auto(
            agent_key=agent_route,
            user_query=request.query,
            intent=intent_name,
            context_docs=context_docs
        )
        
        # Step 3: Prepare agent payload
        agent_client = get_agent_client()
        agent_config = agent_client.get_agent_config(agent_route)
        
        if not agent_config:
            raise HTTPException(status_code=404, detail=f"Agent not found: {agent_route}")
        
        # Get model from agent config
        models = agent_config.get('models', ['gpt-3.5-turbo'])
        model = models[0] if models else 'gpt-3.5-turbo'
        
        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": enhanced_query}
            ],
            "stream": request.stream
        }
        
        # Step 4: Call Agent with retry/fallback
        try:
            agent_response = await agent_client.call_agent(
                agent_key=agent_route,
                payload=payload,
                stream=request.stream
            )
        except Exception as e:
            logger.error(f"Task {task_id}: Primary agent failed, trying fallback")
            # Try fallback to bengali_nlp
            agent_response = await agent_client.call_with_fallback(
                primary_agent=agent_route,
                fallback_agents=['bengali_nlp'],
                payload=payload
            )
            agent_route = agent_response.get('_agent_used', agent_route)
        
        # Calculate duration
        end_time = time.time()
        duration_ms = int((end_time - start_time) * 1000)
        
        # Step 5: Prepare metadata
        metadata = {
            'task_id': task_id,
            'intent': intent_name,
            'intent_confidence': confidence,
            'detection_method': intent_meta.get('detection_method'),
            'agent_url': agent_config['host'],
            'routing_score': confidence,
            'was_fallback': agent_response.get('_was_fallback', False),
            'start_time': datetime.fromtimestamp(start_time).isoformat(),
            'end_time': datetime.fromtimestamp(end_time).isoformat(),
            'duration_ms': duration_ms,
            'success': True,
            'model': model
        }
        
        # Step 6: Generate report (async)
        try:
            report_gen = get_report_generator()
            report_gen.generate_report(
                task_id=task_id,
                user_query=request.query,
                intent=intent_name,
                agent_used=agent_route,
                agent_response=agent_response,
                metadata=metadata,
                formats=['json', 'md']
            )
        except Exception as e:
            logger.error(f"Failed to generate report: {e}")
        
        # Step 7: Return response
        return {
            "task_id": task_id,
            "intent": intent_name,
            "selected_agent": agent_route,
            "response": agent_response,
            "metadata": metadata
        }
        
    except Exception as e:
        logger.error(f"Task {task_id}: Error - {e}")
        
        # Generate error report
        duration_ms = int((time.time() - start_time) * 1000)
        metadata = {
            'task_id': task_id,
            'error': str(e),
            'duration_ms': duration_ms,
            'success': False
        }
        
        raise HTTPException(status_code=500, detail={
            "task_id": task_id,
            "error": str(e),
            "metadata": metadata
        })


# Agent status endpoint
@app.get("/agents")
async def get_agents():
    """Get status of all agents"""
    agent_client = get_agent_client()
    agents_status = await agent_client.get_agents_status()
    
    return {
        "agents": agents_status,
        "total": len(agents_status),
        "healthy": sum(1 for a in agents_status.values() if a['healthy'])
    }


# Agents meta-profile central registry endpoint
@app.get("/profiles")
async def get_agent_profiles():
    """Get meta/profile info of all configured agents (central registry)"""
    agent_client = get_agent_client()
    profiles = await agent_client.get_all_agent_profiles()
    return {"profiles": profiles, "total": len(profiles)}


# Intents list endpoint
@app.get("/intents")
async def get_intents():
    """Get all configured intents"""
    classifier = get_classifier()
    intents = classifier.get_all_intents()
    
    return {
        "intents": intents,
        "total": len(intents)
    }


# Templates list endpoint
@app.get("/templates")
async def get_templates():
    """Get all configured templates"""
    prompt_builder = get_prompt_builder()
    templates = prompt_builder.get_all_templates()
    
    return {
        "templates": {
            tid: {
                'name': data.get('name'),
                'description': data.get('description'),
                'agent': data.get('agent')
            }
            for tid, data in templates.items()
        },
        "total": len(templates)
    }


# Config reload endpoint
@app.post("/reload")
async def reload_configs():
    """Reload all configurations (hot-reload)"""
    try:
        classifier = get_classifier()
        agent_client = get_agent_client()
        prompt_builder = get_prompt_builder()
        
        classifier.reload_config()
        agent_client.reload_configs()
        prompt_builder.reload_templates()
        
        return {
            "status": "success",
            "message": "All configurations reloaded",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Failed to reload configs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Test endpoint
@app.post("/test/intent")
async def test_intent_classification(query: str):
    """Test intent classification for a query"""
    classifier = get_classifier()
    intent_name, agent_route, confidence, metadata = classifier.classify(query)
    
    return {
        "query": query,
        "intent": intent_name,
        "agent": agent_route,
        "confidence": confidence,
        "metadata": metadata
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with service information"""
    return {
        "service": "Orchestrator",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "orchestrate": "/orchestrate",
            "health": "/health",
            "agents": "/agents",
            "intents": "/intents",
            "templates": "/templates",
            "reload": "/reload",
            "docs": "/docs"
        }
    }


# Run the app
if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("ORCHESTRATOR_PORT", 8100))
    host = os.getenv("ORCHESTRATOR_HOST", "0.0.0.0")
    
    uvicorn.run(
        "orchestrator_main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )

