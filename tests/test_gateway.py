#!/usr/bin/env python3
"""
OpenAI Gateway Testing - Test routing to agents
"""

import requests
import json
import time

GATEWAY_URL = "http://localhost:8001"

def test_gateway_health():
    """Test gateway health endpoint"""
    print("\n" + "="*60)
    print("Testing Gateway Health")
    print("="*60)
    
    try:
        response = requests.get(f"{GATEWAY_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Gateway is healthy")
            return True
        else:
            print(f"❌ Gateway health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot reach gateway: {e}")
        return False

def test_list_models():
    """Test listing available models"""
    print("\n" + "="*60)
    print("Testing Model Listing")
    print("="*60)
    
    try:
        response = requests.get(f"{GATEWAY_URL}/v1/models", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Models endpoint works")
            print(f"   Available models: {len(data.get('data', []))}")
            for model in data.get('data', []):
                print(f"   - {model.get('id')}")
            return True
        else:
            print(f"❌ Models endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_gateway_routing():
    """Test that gateway routes to agents"""
    print("\n" + "="*60)
    print("Testing Gateway Routing to Agents")
    print("="*60)
    
    # Test different models that should route to different agents
    tests = [
        {
            "model": "gpt-3.5-turbo",
            "question": "বাংলা ভাষা কী?",
            "agent": "Bengali NLP"
        },
        {
            "model": "codex",
            "question": "Write hello world in Python",
            "agent": "Code Generation"
        },
        {
            "model": "claude",
            "question": "Document this API",
            "agent": "Documentation"
        }
    ]
    
    passed = 0
    for test in tests:
        print(f"\nTesting: {test['model']} → {test['agent']}")
        
        payload = {
            "model": test["model"],
            "messages": [
                {"role": "user", "content": test["question"]}
            ]
        }
        
        try:
            start_time = time.time()
            response = requests.post(
                f"{GATEWAY_URL}/v1/chat/completions",
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": "Bearer zombiecoder-gateway-token"
                },
                timeout=30
            )
            elapsed = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                content = data['choices'][0]['message']['content']
                print(f"✅ Routing successful ({elapsed:.0f}ms)")
                print(f"   Response: {content[:100]}...")
                passed += 1
            else:
                print(f"❌ Failed: {response.status_code}")
                print(f"   {response.text}")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print(f"\n📊 Routing Tests: {passed}/{len(tests)} passed")
    return passed == len(tests)

def main():
    print("\n" + "="*60)
    print("OpenAI Gateway Testing")
    print("="*60)
    
    results = []
    
    # Run tests
    results.append(("Health Check", test_gateway_health()))
    results.append(("Model Listing", test_list_models()))
    results.append(("Agent Routing", test_gateway_routing()))
    
    # Summary
    print("\n" + "="*60)
    print("Gateway Test Summary")
    print("="*60)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total = len(results)
    passed_count = sum(1 for _, p in results if p)
    
    print(f"\n📊 Overall: {passed_count}/{total} tests passed")
    
    if passed_count == total:
        print("🎉 OpenAI Gateway is working perfectly!")
    else:
        print("⚠️  Some gateway features need attention")

if __name__ == "__main__":
    main()
