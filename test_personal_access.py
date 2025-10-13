#!/usr/bin/env python3
"""
Test script for Personal Admin Access
"""

import asyncio
import requests
import json
from user_rate_limiter import user_rate_limiter

async def test_personal_access():
    """Test personal admin access"""
    print("🎯 Testing Personal Admin Access...")
    
    # Your personal API key
    personal_api_key = "sk-admin-key-456"
    
    # Test 1: Check user limits
    print("\n1️⃣ Checking personal user limits...")
    stats = user_rate_limiter.get_usage_stats(personal_api_key)
    if stats:
        print(f"✅ Personal user found: {stats['user_id']}")
        print(f"✅ Tier: {stats['tier']}")
        print(f"✅ Daily tokens limit: {stats['limits']['daily_tokens']:,}")
        print(f"✅ Max tokens per request: {stats['limits']['max_tokens_per_request']:,}")
        print(f"✅ Requests per minute: {stats['limits']['requests_per_minute']:,}")
    else:
        print("❌ Personal user not found!")
        return
    
    # Test 2: Test large request validation
    print("\n2️⃣ Testing large request validation...")
    large_tokens = 30000  # 30K tokens
    validation_result = await user_rate_limiter.validate_request(personal_api_key, large_tokens)
    print(f"✅ Large request validation: {validation_result['valid']}")
    
    # Test 3: Test API endpoint
    print("\n3️⃣ Testing API endpoint...")
    base_url = "http://localhost:8001"
    
    try:
        # Test usage endpoint
        response = requests.get(f"{base_url}/usage/{personal_api_key}")
        if response.status_code == 200:
            usage_data = response.json()
            print(f"✅ Usage endpoint working")
            print(f"✅ Daily tokens used: {usage_data['usage']['tokens_used_today']:,}")
            print(f"✅ Daily tokens remaining: {usage_data['remaining']['daily_tokens']:,}")
        else:
            print(f"❌ Usage endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Usage endpoint error: {e}")
    
    # Test 4: Test chat completions with large request
    print("\n4️⃣ Testing chat completions with large request...")
    try:
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "user", "content": "Write a comprehensive Python script for web scraping with error handling, rate limiting, and data storage. Include detailed comments and best practices."}
            ],
            "max_tokens": 4000,
            "temperature": 0.7
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {personal_api_key}"
        }
        
        response = requests.post(f"{base_url}/v1/chat/completions", 
                               json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            tokens_used = result.get("usage", {}).get("total_tokens", 0)
            print(f"✅ Chat completions working with personal access")
            print(f"✅ Tokens used: {tokens_used:,}")
            print(f"✅ Response length: {len(result.get('choices', [{}])[0].get('message', {}).get('content', ''))} characters")
        elif response.status_code == 429:
            print("❌ Rate limited - check configuration")
        else:
            print(f"❌ Chat completions failed: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Chat completions error: {e}")
    
    # Test 5: Test multiple requests
    print("\n5️⃣ Testing multiple requests...")
    for i in range(3):
        try:
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": f"Test request {i+1}"}],
                "max_tokens": 100
            }
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {personal_api_key}"
            }
            
            response = requests.post(f"{base_url}/v1/chat/completions", 
                                   json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ Request {i+1} successful")
            else:
                print(f"❌ Request {i+1} failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Request {i+1} error: {e}")
    
    print("\n🎉 Personal access testing completed!")

def test_cursor_ai_config():
    """Test Cursor AI configuration"""
    print("\n🤖 Cursor AI Configuration Test:")
    
    config = {
        "endpoint": "http://127.0.0.1:8001/v1/chat/completions",
        "api_key": "sk-admin-key-456",
        "model": "gpt-3.5-turbo"
    }
    
    print("✅ Configuration ready:")
    print(f"   Endpoint: {config['endpoint']}")
    print(f"   API Key: {config['api_key']}")
    print(f"   Model: {config['model']}")
    
    print("\n📋 Next Steps:")
    print("1. Copy cursor_ai_config.json to Cursor AI settings")
    print("2. Set environment variables")
    print("3. Restart Cursor AI")
    print("4. Use Ctrl+K or Cmd+K to test")

if __name__ == "__main__":
    print("🚀 Starting Personal Access Tests...")
    
    # Run async tests
    asyncio.run(test_personal_access())
    
    # Test configuration
    test_cursor_ai_config()
    
    print("\n🎯 Ready for Cursor AI integration!")
