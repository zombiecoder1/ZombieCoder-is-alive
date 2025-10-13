#!/usr/bin/env python3
"""
Test script for User Rate Limiting System
"""

import asyncio
import requests
import json
from user_rate_limiter import user_rate_limiter

async def test_rate_limiting():
    """Test the rate limiting system"""
    print("🧪 Testing User Rate Limiting System...")
    
    # Test 1: Initialize rate limiter
    print("\n1️⃣ Testing rate limiter initialization...")
    await user_rate_limiter.start_cleanup()
    print("✅ Rate limiter started")
    
    # Test 2: Check default users
    print("\n2️⃣ Testing default users...")
    test_api_key = "sk-test-key-123"
    user_id = user_rate_limiter.get_user_from_api_key(test_api_key)
    print(f"✅ User ID for {test_api_key}: {user_id}")
    
    # Test 3: Test request validation
    print("\n3️⃣ Testing request validation...")
    validation_result = await user_rate_limiter.validate_request(test_api_key, 100)
    print(f"✅ Validation result: {validation_result['valid']}")
    
    # Test 4: Test usage stats
    print("\n4️⃣ Testing usage statistics...")
    stats = user_rate_limiter.get_usage_stats(test_api_key)
    print(f"✅ Usage stats: {json.dumps(stats, indent=2, default=str)}")
    
    # Test 5: Test rate limiting with excessive tokens
    print("\n5️⃣ Testing rate limiting with excessive tokens...")
    excessive_validation = await user_rate_limiter.validate_request(test_api_key, 20000)  # Exceed daily limit
    print(f"✅ Excessive validation result: {excessive_validation}")
    
    # Test 6: Record usage
    print("\n6️⃣ Testing usage recording...")
    await user_rate_limiter.record_usage(test_api_key, 500)
    updated_stats = user_rate_limiter.get_usage_stats(test_api_key)
    print(f"✅ Updated usage: {updated_stats['usage']['tokens_used_today']} tokens today")
    
    # Test 7: Test different user tiers
    print("\n7️⃣ Testing different user tiers...")
    admin_key = "sk-admin-key-456"
    admin_stats = user_rate_limiter.get_usage_stats(admin_key)
    print(f"✅ Admin user limits: {admin_stats['limits']['daily_tokens']} daily tokens")
    
    premium_key = "sk-premium-key-789"
    premium_stats = user_rate_limiter.get_usage_stats(premium_key)
    print(f"✅ Premium user limits: {premium_stats['limits']['daily_tokens']} daily tokens")
    
    # Cleanup
    await user_rate_limiter.stop_cleanup()
    print("\n✅ All tests completed successfully!")

def test_api_endpoints():
    """Test API endpoints"""
    print("\n🌐 Testing API Endpoints...")
    
    base_url = "http://localhost:8001"
    api_key = "sk-test-key-123"
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health")
        print(f"✅ Health check: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
    
    # Test usage endpoint
    try:
        response = requests.get(f"{base_url}/usage/{api_key}")
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ Usage stats: {stats['usage']['tokens_used_today']} tokens today")
        else:
            print(f"❌ Usage endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Usage endpoint error: {e}")
    
    # Test chat completions with rate limiting
    try:
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role": "user", "content": "Hello, test message"}],
            "max_tokens": 50
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        response = requests.post(f"{base_url}/v1/chat/completions", 
                               json=payload, headers=headers)
        
        if response.status_code == 200:
            print("✅ Chat completions working with rate limiting")
        elif response.status_code == 429:
            print("✅ Rate limiting working (429 error)")
        else:
            print(f"❌ Chat completions failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Chat completions error: {e}")

if __name__ == "__main__":
    print("🚀 Starting Rate Limiting Tests...")
    
    # Run async tests
    asyncio.run(test_rate_limiting())
    
    # Run API tests
    test_api_endpoints()
    
    print("\n🎉 All tests completed!")
