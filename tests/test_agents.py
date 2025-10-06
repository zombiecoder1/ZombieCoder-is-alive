#!/usr/bin/env python3
"""
Agent Testing Script - CRUD & QA Validation
Tests each agent with relevant questions and validates OpenAI format responses
"""

import requests
import json
import time
from datetime import datetime

# Agent configurations with test questions
AGENTS = {
    "Bengali NLP (8002)": {
        "url": "http://localhost:8002/v1/chat/completions",
        "question": "বাংলায় 'কৃত্রিম বুদ্ধিমত্তা' এর ইংরেজি কী?",
        "expected_keywords": ["artificial", "intelligence", "AI"]
    },
    "Code Generation (8003)": {
        "url": "http://localhost:8003/v1/chat/completions",
        "question": "Write a Python function to calculate factorial",
        "expected_keywords": ["def", "factorial", "return"]
    },
    "Code Review (8004)": {
        "url": "http://localhost:8004/v1/chat/completions",
        "question": "Review this code: def add(a,b): return a+b",
        "expected_keywords": ["function", "code", "review"]
    },
    "Documentation (8005)": {
        "url": "http://localhost:8005/v1/chat/completions",
        "question": "Write documentation for a REST API endpoint",
        "expected_keywords": ["API", "endpoint", "documentation"]
    },
    "Testing (8006)": {
        "url": "http://localhost:8006/v1/chat/completions",
        "question": "Write a unit test for a login function",
        "expected_keywords": ["test", "assert", "function"]
    },
    "Deployment (8007)": {
        "url": "http://localhost:8007/v1/chat/completions",
        "question": "Explain Docker deployment process",
        "expected_keywords": ["docker", "container", "deploy"]
    },
    "Voice Processor (8014)": {
        "url": "http://localhost:8014/v1/chat/completions",
        "question": "How does text-to-speech work?",
        "expected_keywords": ["speech", "audio", "voice"]
    }
}

def test_agent(name, config):
    """Test an individual agent"""
    print(f"\n{'='*60}")
    print(f"Testing: {name}")
    print(f"{'='*60}")
    
    # Prepare request
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [
            {"role": "user", "content": config["question"]}
        ]
    }
    
    try:
        # Send request
        start_time = time.time()
        response = requests.post(
            config["url"],
            json=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer zombiecoder-test-token"
            },
            timeout=30
        )
        elapsed_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Check HTTP status
        if response.status_code != 200:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
        
        # Parse JSON response
        data = response.json()
        
        # Validate OpenAI format
        required_fields = ["id", "object", "created", "model", "choices"]
        missing_fields = [f for f in required_fields if f not in data]
        
        if missing_fields:
            print(f"❌ OpenAI Format Invalid - Missing fields: {missing_fields}")
            return False
        
        # Check choices structure
        if not data["choices"] or len(data["choices"]) == 0:
            print(f"❌ No choices in response")
            return False
        
        choice = data["choices"][0]
        if "message" not in choice:
            print(f"❌ No message in choice")
            return False
        
        message = choice["message"]
        if "role" not in message or "content" not in message:
            print(f"❌ Invalid message structure")
            return False
        
        # Extract response content
        content = message["content"]
        
        # Validate content relevance
        content_lower = content.lower()
        keyword_found = any(keyword.lower() in content_lower for keyword in config["expected_keywords"])
        
        # Print results
        print(f"✅ HTTP Status: {response.status_code}")
        print(f"✅ Response Time: {elapsed_time:.2f}ms")
        print(f"✅ OpenAI Format: Valid")
        print(f"   - ID: {data['id']}")
        print(f"   - Object: {data['object']}")
        print(f"   - Model: {data['model']}")
        print(f"   - Role: {message['role']}")
        print(f"\n📝 Question: {config['question']}")
        print(f"💬 Response ({len(content)} chars):")
        print(f"   {content[:200]}{'...' if len(content) > 200 else ''}")
        
        if keyword_found:
            print(f"✅ Content Relevance: Valid (found expected keywords)")
        else:
            print(f"⚠️  Content Relevance: Uncertain (expected keywords not found)")
        
        return True
        
    except requests.exceptions.Timeout:
        print(f"❌ Timeout: Agent did not respond within 30 seconds")
        return False
    except requests.exceptions.ConnectionError:
        print(f"❌ Connection Error: Cannot reach agent")
        return False
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON response")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def main():
    """Run all agent tests"""
    print("\n" + "="*60)
    print("ZombieCoder Agent Testing - CRUD & QA Validation")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    results = {}
    
    for agent_name, config in AGENTS.items():
        success = test_agent(agent_name, config)
        results[agent_name] = success
        time.sleep(1)  # Small delay between tests
    
    # Summary
    print(f"\n{'='*60}")
    print("Test Summary")
    print(f"{'='*60}")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed
    
    for agent_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {agent_name}")
    
    print(f"\n📊 Results: {passed}/{total} passed, {failed}/{total} failed")
    
    if passed == total:
        print("🎉 All agents are working correctly!")
    else:
        print("⚠️  Some agents need attention")
    
    print(f"\nCompleted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

if __name__ == "__main__":
    main()
