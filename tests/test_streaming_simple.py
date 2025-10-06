#!/usr/bin/env python3
"""
Simple standalone streaming test with a mini FastAPI server
"""

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import asyncio
import json
import uvicorn
import requests
import time
from typing import Optional

# Mini server
app = FastAPI()

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: str
    messages: list[ChatMessage]
    stream: Optional[bool] = False

@app.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest):
    """Test endpoint with streaming support"""
    
    # Get user message
    user_message = ""
    for msg in request.messages:
        if msg.role == "user":
            user_message = msg.content
            break
    
    response_text = f"Test response for: {user_message}"
    
    if request.stream:
        async def generate_stream():
            chunk_id = "test-chunk-123"
            created = int(time.time())
            
            # Split into words for streaming
            words = response_text.split()
            
            for i, word in enumerate(words):
                chunk = {
                    "id": chunk_id,
                    "object": "chat.completion.chunk",
                    "created": created,
                    "model": request.model,
                    "choices": [{
                        "index": 0,
                        "delta": {"content": word + " " if i < len(words) - 1 else word},
                        "finish_reason": None
                    }]
                }
                yield f"data: {json.dumps(chunk)}\n\n"
                await asyncio.sleep(0.05)
            
            # Final chunk
            final_chunk = {
                "id": chunk_id,
                "object": "chat.completion.chunk",
                "created": created,
                "model": request.model,
                "choices": [{
                    "index": 0,
                    "delta": {},
                    "finish_reason": "stop"
                }]
            }
            yield f"data: {json.dumps(final_chunk)}\n\n"
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive"
            }
        )
    
    # Non-streaming response
    return {
        "id": "test-123",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": request.model,
        "choices": [{
            "index": 0,
            "message": {"role": "assistant", "content": response_text},
            "finish_reason": "stop"
        }]
    }

def test_streaming():
    """Test the streaming functionality"""
    print("\n" + "="*60)
    print("Testing Streaming Response")
    print("="*60)
    
    url = "http://localhost:9999/v1/chat/completions"
    
    # Test 1: Non-streaming
    print("\n1️⃣  Testing Non-Streaming Mode:")
    print("-" * 60)
    payload = {
        "model": "test-model",
        "messages": [{"role": "user", "content": "Hello world"}],
        "stream": False
    }
    
    response = requests.post(url, json=payload, timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Non-streaming works!")
        print(f"   Response: {data['choices'][0]['message']['content']}")
    else:
        print(f"❌ Failed: {response.status_code}")
    
    # Test 2: Streaming
    print("\n2️⃣  Testing Streaming Mode:")
    print("-" * 60)
    payload["stream"] = True
    
    start_time = time.time()
    response = requests.post(url, json=payload, stream=True, timeout=5)
    
    if response.status_code == 200:
        content_type = response.headers.get('Content-Type', '')
        print(f"✅ Content-Type: {content_type}")
        
        if 'text/event-stream' in content_type:
            print(f"✅ Correct streaming Content-Type!")
        else:
            print(f"⚠️  Expected text/event-stream")
        
        chunks_received = 0
        total_content = ""
        first_chunk_time = None
        
        print(f"\n📡 Receiving chunks:")
        for line in response.iter_lines():
            if line:
                line_text = line.decode('utf-8')
                
                if line_text.startswith('data: '):
                    chunks_received += 1
                    
                    if first_chunk_time is None:
                        first_chunk_time = time.time()
                        ttfb = (first_chunk_time - start_time) * 1000
                        print(f"⚡ TTFB: {ttfb:.0f}ms")
                    
                    if line_text == 'data: [DONE]':
                        print(f"✅ Received [DONE] marker")
                        break
                    
                    try:
                        data_str = line_text[6:]
                        chunk_data = json.loads(data_str)
                        
                        if 'choices' in chunk_data:
                            delta = chunk_data['choices'][0].get('delta', {})
                            if 'content' in delta:
                                content = delta['content']
                                total_content += content
                                if chunks_received <= 5:
                                    print(f"   Chunk #{chunks_received}: '{content}'")
                    except:
                        pass
        
        elapsed = (time.time() - start_time) * 1000
        print(f"\n✅ Streaming completed!")
        print(f"   Total chunks: {chunks_received}")
        print(f"   Content length: {len(total_content)} chars")
        print(f"   Total time: {elapsed:.0f}ms")
        print(f"   Full content: '{total_content}'")
    else:
        print(f"❌ Failed: {response.status_code}")

if __name__ == "__main__":
    import sys
    import threading
    
    if len(sys.argv) > 1 and sys.argv[1] == "server":
        # Run server
        print("Starting test server on port 9999...")
        uvicorn.run(app, host="0.0.0.0", port=9999, log_level="info")
    elif len(sys.argv) > 1 and sys.argv[1] == "test":
        # Run test
        print("Waiting for server to be ready...")
        time.sleep(2)
        test_streaming()
    else:
        # Run both
        print("Starting integrated test...")
        
        # Start server in background thread
        server_thread = threading.Thread(
            target=lambda: uvicorn.run(app, host="0.0.0.0", port=9999, log_level="error"),
            daemon=True
        )
        server_thread.start()
        
        # Wait for server to start
        print("Waiting for server to start...")
        time.sleep(3)
        
        # Run test
        test_streaming()
        
        print("\n" + "="*60)
        print("✅ Streaming test demonstration complete!")
        print("="*60)
