#!/usr/bin/env python3
"""
Cursor API Provider for ZombieCoder Gateway
Integrates Cursor Agent CLI and Cloud Agent API
"""

import os
import httpx
import logging
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Cursor API Configuration
CURSOR_API_KEY = os.getenv("CURSOR_API_KEY") or os.getenv("CURSOR_USER_API_KEY")
CURSOR_API_BASE = os.getenv("CURSOR_API_BASE", "https://api.cursor.com/v1")

class CursorProvider:
    """Cursor API Provider for ZombieCoder Gateway"""
    
    def __init__(self):
        self.api_key = CURSOR_API_KEY
        self.base_url = CURSOR_API_BASE
        self.name = "Cursor API"
        self.provider_type = "cloud"
        
        if not self.api_key:
            logger.warning("⚠️ CURSOR_API_KEY not found in environment variables")
            logger.info("💡 Add CURSOR_API_KEY=key_abc3d29f7d1c01f63bee53979a3f56f6 to .env file")
    
    async def is_available(self) -> bool:
        """Check if Cursor API is available"""
        if not self.api_key:
            return False
        
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(
                    f"{self.base_url}/health",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                return response.status_code == 200
        except Exception as e:
            logger.debug(f"Cursor API health check failed: {e}")
            return False
    
    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        max_tokens: Optional[int] = 1000,
        temperature: Optional[float] = 0.7,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate response using Cursor API
        
        Args:
            prompt: User prompt
            model: Model name (optional, uses Cursor default)
            max_tokens: Maximum tokens
            temperature: Temperature
            **kwargs: Additional parameters
        
        Returns:
            Dict with response text and metadata
        """
        if not self.api_key:
            raise ValueError("CURSOR_API_KEY not configured")
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                payload = {
                    "messages": [
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": max_tokens,
                    "temperature": temperature
                }
                
                if model:
                    payload["model"] = model
                
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Extract response text
                    response_text = ""
                    if "choices" in result and len(result["choices"]) > 0:
                        response_text = result["choices"][0].get("message", {}).get("content", "")
                    
                    return {
                        "text": response_text,
                        "provider": "cursor",
                        "model": result.get("model", model or "cursor-default"),
                        "usage": result.get("usage", {}),
                        "raw": result
                    }
                else:
                    raise Exception(f"Cursor API error: {response.status_code} - {response.text}")
        
        except Exception as e:
            logger.error(f"Cursor API request failed: {e}")
            raise
    
    async def chat_completions(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        max_tokens: Optional[int] = 1000,
        temperature: Optional[float] = 0.7,
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Chat completions using Cursor API
        
        Args:
            messages: List of message dicts with role and content
            model: Model name
            max_tokens: Maximum tokens
            temperature: Temperature
            stream: Whether to stream response
            **kwargs: Additional parameters
        
        Returns:
            Dict with response
        """
        if not self.api_key:
            raise ValueError("CURSOR_API_KEY not configured")
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                payload = {
                    "messages": messages,
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "stream": stream
                }
                
                if model:
                    payload["model"] = model
                
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json=payload
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    raise Exception(f"Cursor API error: {response.status_code} - {response.text}")
        
        except Exception as e:
            logger.error(f"Cursor API chat completions failed: {e}")
            raise
    
    async def list_models(self) -> List[str]:
        """List available Cursor models"""
        if not self.api_key:
            return []
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.base_url}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    models = []
                    if "data" in result:
                        for model_info in result["data"]:
                            if "id" in model_info:
                                models.append(model_info["id"])
                    return models
                else:
                    return []
        
        except Exception as e:
            logger.debug(f"Failed to list Cursor models: {e}")
            return []
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get provider health status"""
        return {
            "name": self.name,
            "type": self.provider_type,
            "configured": bool(self.api_key),
            "base_url": self.base_url
        }

# Global provider instance
cursor_provider = CursorProvider()

# Export for use in gateway
__all__ = ["CursorProvider", "cursor_provider"]

