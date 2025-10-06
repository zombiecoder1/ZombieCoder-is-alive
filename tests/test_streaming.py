#!/usr/bin/env python3
"""
Streaming Response Testing
Tests Server-Sent Events (SSE) streaming from agents and gateway
"""

import requests
import json
import time
from datetime import datetime

def test_agent_streaming(agent_name, port, question):
    """Test streaming response from an individual agent"""
    print(f"\n{'='*60}")
    print(f"Testing Streaming: {agent_name} (Port {port})")
    print(f"{'='*60}")
    
    url = f"http://localhost:{port}/v1/chat/completions"
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [
            {"role": "user", "content": question}
        ],
        "stream": True  # Enable streaming
    }
    
    try:
        start_time = time.time()
        
        # Make streaming request
        response = requests.post(
            url,
            json=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer zombiecoder-test-token"
            },
            stream=True,  # Important: enable streaming in requests
            timeout=30
        )
        
        if response.status_code != 200:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
        
        # Check if response is streaming (chunked transfer)
        if 'text/event-stream' in response.headers.get('Content-Type', ''):
            print(f"✅ Content-Type: text/event-stream")
        else:
            print(f"⚠️  Content-Type: {response.headers.get('Content-Type', 'unknown')}")
        
        # Process streaming chunks
        chunks_received = 0
        total_content = ""
        first_chunk_time = None
        
        print(f"\n📡 Receiving stream chunks:")
        print("-" * 60)
        
        for line in response.iter_lines():
            if line:
                line_text = line.decode('utf-8')
                
                # SSE format: "data: {...}"
                if line_text.startswith('data: '):
                    chunks_received += 1
                    
                    if first_chunk_time is None:
                        first_chunk_time = time.time()
                        ttfb = (first_chunk_time - start_time) * 1000
                        print(f"⚡ First chunk received: {ttfb:.0f}ms (TTFB)")
                    
                    # Skip [DONE] marker
                    if line_text == 'data: [DONE]':
                        print(f"✅ Stream completed with [DONE] marker")
                        break
                    
                    # Parse JSON data
                    try:
                        data_str = line_text[6:]  # Remove "data: " prefix
                        chunk_data = json.loads(data_str)
                        
                        # Extract content delta
                        if 'choices' in chunk_data and len(chunk_data['choices']) > 0:
                            choice = chunk_data['choices'][0]
                            if 'delta' in choice and 'content' in choice['delta']:
                                content = choice['delta']['content']
                                total_content += content
                                
                                # Show first few chunks
                                if chunks_received <= 3:
                                    print(f"   Chunk #{chunks_received}: '{content[:50]}{'...' if len(content) > 50 else ''}'")
                        
                    except json.JSONDecodeError as e:
                        print(f"⚠️  JSON decode error in chunk #{chunks_received}: {e}")
        
        elapsed_time = (time.time() - start_time) * 1000
        
        # Results
        print("-" * 60)
        print(f"\n✅ Streaming completed successfully!")
        print(f"   Chunks received: {chunks_received}")
        print(f"   Total content length: {len(total_content)} chars")
        print(f"   Total time: {elapsed_time:.0f}ms")
        
        if chunks_received > 0:
            print(f"\n📝 Received content preview:")
            print(f"   {total_content[:200]}{'...' if len(total_content) > 200 else ''}")
            return True
        else:
            print(f"❌ No chunks received")
            return False
            
    except requests.exceptions.Timeout:
        print(f"❌ Timeout: Agent did not respond within 30 seconds")
        return False
    except requests.exceptions.ConnectionError:
        print(f"❌ Connection Error: Cannot reach agent")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_gateway_streaming(model, question):
    """Test streaming through the gateway"""
    print(f"\n{'='*60}")
    print(f"Testing Gateway Streaming: {model}")
    print(f"{'='*60}")
    
    url = "http://localhost:8001/v1/chat/completions"
    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": question}
        ],
        "stream": True
    }
    
    try:
        start_time = time.time()
        
        response = requests.post(
            url,
            json=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer zombiecoder-gateway-token"
            },
            stream=True,
            timeout=30
        )
        
        if response.status_code != 200:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
        
        print(f"✅ Content-Type: {response.headers.get('Content-Type', 'unknown')}")
        
        chunks_received = 0
        total_content = ""
        first_chunk_time = None
        
        print(f"\n📡 Receiving stream chunks:")
        print("-" * 60)
        
        for line in response.iter_lines():
            if line:
                line_text = line.decode('utf-8')
                
                if line_text.startswith('data: '):
                    chunks_received += 1
                    
                    if first_chunk_time is None:
                        first_chunk_time = time.time()
                        ttfb = (first_chunk_time - start_time) * 1000
                        print(f"⚡ First chunk received: {ttfb:.0f}ms (TTFB)")
                    
                    if line_text == 'data: [DONE]':
                        print(f"✅ Stream completed with [DONE] marker")
                        break
                    
                    try:
                        data_str = line_text[6:]
                        chunk_data = json.loads(data_str)
                        
                        if 'choices' in chunk_data and len(chunk_data['choices']) > 0:
                            choice = chunk_data['choices'][0]
                            if 'delta' in choice and 'content' in choice['delta']:
                                content = choice['delta']['content']
                                total_content += content
                                
                                if chunks_received <= 3:
                                    print(f"   Chunk #{chunks_received}: '{content[:50]}{'...' if len(content) > 50 else ''}'")
                        
                    except json.JSONDecodeError:
                        pass
        
        elapsed_time = (time.time() - start_time) * 1000
        
        print("-" * 60)
        print(f"\n✅ Gateway streaming completed!")
        print(f"   Chunks received: {chunks_received}")
        print(f"   Total content length: {len(total_content)} chars")
        print(f"   Total time: {elapsed_time:.0f}ms")
        
        if chunks_received > 0:
            print(f"\n📝 Received content preview:")
            print(f"   {total_content[:200]}{'...' if len(total_content) > 200 else ''}")
            return True
        else:
            print(f"❌ No chunks received")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("\n" + "="*60)
    print("ZombieCoder Streaming Response Testing")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    results = {}
    
    # Test individual agents
    print("\n" + "="*60)
    print("PART 1: Testing Individual Agents")
    print("="*60)
    
    agent_tests = [
        ("Bengali NLP", 8002, "বাংলা ভাষা সম্পর্কে একটি ছোট প্যারাগ্রাফ লিখুন"),
        ("Code Generation", 8003, "Write a Python function to sort a list"),
        ("Code Review", 8004, "Review this code: def func(): pass"),
    ]
    
    for agent_name, port, question in agent_tests:
        success = test_agent_streaming(agent_name, port, question)
        results[f"{agent_name} (Direct)"] = success
        time.sleep(1)
    
    # Test gateway routing
    print("\n" + "="*60)
    print("PART 2: Testing Gateway Routing")
    print("="*60)
    
    gateway_tests = [
        ("gpt-3.5-turbo", "Tell me about artificial intelligence"),
        ("codex", "Write a hello world program"),
    ]
    
    for model, question in gateway_tests:
        success = test_gateway_streaming(model, question)
        results[f"Gateway ({model})"] = success
        time.sleep(1)
    
    # Summary
    print("\n" + "="*60)
    print("Streaming Test Summary")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total = len(results)
    passed_count = sum(1 for v in results.values() if v)
    
    print(f"\n📊 Results: {passed_count}/{total} tests passed")
    
    if passed_count == total:
        print("🎉 All streaming tests passed!")
    else:
        print("⚠️  Some streaming features need attention")
    
    print(f"\nCompleted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

if __name__ == "__main__":
    main()
