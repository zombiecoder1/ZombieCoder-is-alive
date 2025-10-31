#!/usr/bin/env python3
"""
Test script for cache reset and warmup functionality
"""

import asyncio
import httpx
import json

async def test_cache_reset():
    """Test cache reset and warmup"""
    gateway_url = "http://localhost:8001"
    
    print("=" * 60)
    print("🧪 Testing Cache Reset and Warmup Functionality")
    print("=" * 60)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Step 1: Get initial cache stats
        print("\n📊 Step 1: Getting initial cache stats...")
        try:
            response = await client.get(f"{gateway_url}/monitoring/cache")
            if response.status_code == 200:
                stats = response.json()
                print(f"✅ Initial stats: {json.dumps(stats, indent=2)}")
            else:
                print(f"❌ Failed to get cache stats: {response.status_code}")
        except Exception as e:
            print(f"❌ Error getting cache stats: {str(e)}")
            return
        
        # Step 2: Clear cache
        print("\n🔄 Step 2: Clearing cache...")
        try:
            response = await client.post(f"{gateway_url}/monitoring/cache/clear")
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Cache cleared: {json.dumps(result, indent=2)}")
            else:
                print(f"❌ Failed to clear cache: {response.status_code}")
                print(f"Response: {response.text}")
        except Exception as e:
            print(f"❌ Error clearing cache: {str(e)}")
        
        # Step 3: Get cache stats after reset
        print("\n📊 Step 3: Getting cache stats after reset...")
        try:
            response = await client.get(f"{gateway_url}/monitoring/cache")
            if response.status_code == 200:
                stats = response.json()
                print(f"✅ Stats after reset: {json.dumps(stats, indent=2)}")
            else:
                print(f"❌ Failed to get cache stats: {response.status_code}")
        except Exception as e:
            print(f"❌ Error getting cache stats: {str(e)}")
        
        # Step 4: Trigger cache warmup
        print("\n🔥 Step 4: Triggering cache warmup...")
        try:
            response = await client.post(f"{gateway_url}/monitoring/cache/warmup")
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Warmup completed: {json.dumps(result, indent=2)[:500]}...")
            else:
                print(f"❌ Failed to warmup cache: {response.status_code}")
                print(f"Response: {response.text[:200]}")
        except Exception as e:
            print(f"❌ Error warming up cache: {str(e)}")
        
        # Step 5: Get final cache stats
        print("\n📊 Step 5: Getting final cache stats...")
        try:
            response = await client.get(f"{gateway_url}/monitoring/cache")
            if response.status_code == 200:
                stats = response.json()
                print(f"✅ Final stats: {json.dumps(stats, indent=2)}")
            else:
                print(f"❌ Failed to get cache stats: {response.status_code}")
        except Exception as e:
            print(f"❌ Error getting cache stats: {str(e)}")
        
        print("\n" + "=" * 60)
        print("✅ Test completed!")
        print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_cache_reset())

