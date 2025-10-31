#!/usr/bin/env python3
"""
Editor Integration Test - Verify Gateway responses from editor perspective
"""

import asyncio
import httpx
import json
from datetime import datetime

GATEWAY_URL = "http://localhost:8001"
API_KEY = "sk-sahon-personal-2024"

async def test_editor_request():
    """Simulate editor (Cursor/VS Code) API request"""
    print("🔌 Testing Editor Integration...")
    print("=" * 60)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Simulate typical editor request
        request_data = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": "You are a helpful coding assistant."},
                {"role": "user", "content": "Write a Python function to calculate factorial"}
            ],
            "stream": False,
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        print(f"📤 Request: {request_data['messages'][-1]['content'][:50]}...")
        
        try:
            response = await client.post(
                f"{GATEWAY_URL}/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json"
                },
                json=request_data
            )
            
            if response.status_code == 200:
                data = response.json()
                reply = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                model_used = data.get("model", "unknown")
                routed_to = data.get("meta", {}).get("routed_to", "unknown")
                
                print(f"✅ Status: Success")
                print(f"📥 Model: {model_used}")
                print(f"🔀 Routed To: {routed_to}")
                print(f"📝 Response Length: {len(reply)} chars")
                print(f"📄 Response Preview:\n{reply[:200]}...")
                print(f"\n🎯 Is Authentic: {'Yes' if reply and len(reply) > 50 else 'No'}")
                
                return {
                    "success": True,
                    "authentic": len(reply) > 50,
                    "routed_to": routed_to,
                    "response_length": len(reply)
                }
            else:
                print(f"❌ Status: Error ({response.status_code})")
                print(f"Error: {response.text[:200]}")
                return {"success": False, "error": response.text[:200]}
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
            return {"success": False, "error": str(e)}

if __name__ == "__main__":
    result = asyncio.run(test_editor_request())
    print("\n" + "=" * 60)
    print(f"📊 Result: {'✅ PASSED' if result.get('success') and result.get('authentic') else '❌ FAILED'}")

