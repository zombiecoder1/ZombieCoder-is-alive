#!/usr/bin/env python3
"""
Ollama Model Service for ZombieCoder Agents
Provides AI model responses via Ollama API (port 5252)
"""

from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
import os
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
import ollama
import logging
import asyncio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Ollama Model Service",
    description="AI model service using Ollama for ZombieCoder agents",
    version="1.0.0"
)

# Default model/host via .env
load_dotenv()
DEFAULT_MODEL = os.getenv("OLLAMA_DEFAULT_MODEL", "deepseek-coder:1.3b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1")
OLLAMA_PORT = int(os.getenv("OLLAMA_PORT", "11434"))

class GenerateRequest(BaseModel):
    prompt: str
    model: Optional[str] = DEFAULT_MODEL
    max_tokens: Optional[int] = 1000
    temperature: Optional[float] = 0.7

class GenerateResponse(BaseModel):
    response: str
    model: str
    success: bool

@app.get("/health")
async def health_check():
    """Health check endpoint - Zombie Truth Pulse verification"""
    try:
        # Check if Ollama is available
        models = ollama.list()
        return {
            "status": "healthy",
            "service": "ollama_model_service",
            "provider": "ollama",
            "model_name": DEFAULT_MODEL,
            "default_model": DEFAULT_MODEL,
            "local_verified": True,
            "cloud_dependency": False,
            "models_available": len(models.get('models', [])) if isinstance(models, dict) else 0
        }
    except Exception as e:
        return {"status": "unhealthy", "error": str(e), "provider": "local"}

@app.get("/models")
async def list_models():
    """List available Ollama models"""
    try:
        models = ollama.list()
        model_names = [model['name'] for model in models.get('models', [])]
        return {"models": model_names, "default": DEFAULT_MODEL}
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        return {"models": [], "error": str(e)}

@app.post("/api/generate", response_model=GenerateResponse)
async def generate(request: GenerateRequest):
    """
    Generate AI response using Ollama
    This endpoint is called by agents to get authentic AI responses
    """
    try:
        logger.info(f"Generating response with model: {request.model}, prompt length: {len(request.prompt)}")
        
        # Use Ollama to generate response
        response = ollama.generate(
            model=request.model or DEFAULT_MODEL,
            prompt=request.prompt,
            options={
                "temperature": request.temperature,
                "num_predict": request.max_tokens
            }
        )
        
        # Extract response text
        response_text = response.get("response", "")
        
        if not response_text:
            raise HTTPException(status_code=500, detail="Empty response from Ollama")
        
        logger.info(f"Generated response length: {len(response_text)}")
        
        return GenerateResponse(
            response=response_text,
            model=request.model or DEFAULT_MODEL,
            success=True
        )
        
    except Exception as e:
        logger.error(f"Error generating response: {e}")
        raise HTTPException(status_code=500, detail=f"Generation error: {str(e)}")

@app.post("/api/chat")
async def chat(messages: List[dict], model: Optional[str] = DEFAULT_MODEL):
    """
    Chat completion endpoint (alternative format)
    """
    try:
        # Convert messages to Ollama chat format
        ollama_messages = []
        for msg in messages:
            ollama_messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        
        response = ollama.chat(
            model=model or DEFAULT_MODEL,
            messages=ollama_messages
        )
        
        return {
            "response": response.get("message", {}).get("content", ""),
            "model": model or DEFAULT_MODEL,
            "success": True
        }
    except Exception as e:
        logger.error(f"Error in chat: {e}")
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Ollama Model Service",
        "version": "1.0.0",
        "port": 5252,
        "default_model": DEFAULT_MODEL,
        "endpoints": {
            "generate": "/api/generate",
            "chat": "/api/chat",
            "health": "/health",
            "models": "/models"
        }
    }

if __name__ == "__main__":
    logger.info("🚀 Starting Ollama Model Service on port 5252...")
    logger.info(f"📦 Default model: {DEFAULT_MODEL}")
    logger.info("🌐 API: http://localhost:5252/api/generate")
    
    uvicorn.run(app, host="0.0.0.0", port=5252)

