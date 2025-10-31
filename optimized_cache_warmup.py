#!/usr/bin/env python3
"""
Optimized Cache Warmup System for ZombieCoder Gateway
Warms up cache through the gateway instead of direct agent calls
"""

import asyncio
import json
import time
import logging
from typing import Dict, List, Any
from datetime import datetime
import httpx

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OptimizedCacheWarmup:
    def __init__(self, gateway_url: str = "http://localhost:8001"):
        self.gateway_url = gateway_url
        self.cache_stats = {
            "warmed_queries": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "last_warmup": None,
            "warmup_duration": 0,
            "gateway_warmup": True
        }
        
        # Test queries for different models/agents
        self.test_queries = {
            "bengali_nlp": [
                {"query": "আমার কোডে কি সমস্যা আছে?", "model": "gpt-3.5-turbo"},
                {"query": "এই ফাংশনটি কিভাবে কাজ করে?", "model": "gpt-3.5-turbo"},
                {"query": "বাংলায় comment যোগ করো", "model": "gpt-3.5-turbo"}
            ],
            "code_generation": [
                {"query": "Create a Python function to read CSV file", "model": "codex"},
                {"query": "Generate a REST API endpoint for user management", "model": "codex"},
                {"query": "Write a JavaScript function to validate email", "model": "codex"}
            ],
            "code_review": [
                {"query": "Review this code for security issues", "model": "gpt-4"},
                {"query": "Check this function for bugs", "model": "gpt-4"},
                {"query": "Analyze this code for performance improvements", "model": "gpt-4"}
            ],
            "testing": [
                {"query": "Write unit tests for this function", "model": "gpt-4-turbo"},
                {"query": "Create test cases for user login", "model": "gpt-4-turbo"},
                {"query": "Generate integration tests for API", "model": "gpt-4-turbo"}
            ],
            "documentation": [
                {"query": "Write README for this project", "model": "claude-instant"},
                {"query": "Create API documentation", "model": "claude-instant"},
                {"query": "Generate user manual for this feature", "model": "claude-instant"}
            ],
            "deployment": [
                {"query": "Create Docker configuration for this app", "model": "davinci-codex"},
                {"query": "Set up CI/CD pipeline", "model": "davinci-codex"},
                {"query": "Configure production deployment", "model": "davinci-codex"}
            ]
        }

    async def warmup_cache_via_gateway(self):
        """Warm up cache through the gateway"""
        start_time = time.time()
        logger.info("🔥 Starting optimized cache warmup via gateway...")
        
        total_warmed = 0
        warmup_results = {}
        
        # Check if gateway is available (with retry mechanism)
        logger.info("🔍 Checking gateway health before cache warmup...")
        if not await self._check_gateway_health():
            logger.error("❌ Gateway is not available for cache warmup after retries")
            logger.info("💡 Cache warmup will be skipped. Gateway will continue to work normally.")
            return {
                "error": "Gateway unavailable",
                "message": "Gateway health check failed after retries. Cache warmup skipped.",
                "gateway_url": self.gateway_url
            }
        
        # Warm up each agent type
        for agent_type, queries in self.test_queries.items():
            logger.info(f"🔥 Warming up {agent_type} queries...")
            agent_results = await self._warmup_agent_queries(queries, agent_type)
            warmup_results[agent_type] = agent_results
            total_warmed += len([r for r in agent_results if r.get("success")])
            logger.info(f"✅ {agent_type}: {len([r for r in agent_results if r.get('success')])}/{len(queries)} queries warmed")
        
        # Update stats
        self.cache_stats["warmed_queries"] = total_warmed
        self.cache_stats["last_warmup"] = datetime.now().isoformat()
        self.cache_stats["warmup_duration"] = time.time() - start_time
        
        logger.info(f"✅ Optimized cache warmup completed in {self.cache_stats['warmup_duration']:.2f}s")
        logger.info(f"📊 Total queries warmed: {total_warmed}")
        
        return {
            "total_warmed": total_warmed,
            "duration": self.cache_stats["warmup_duration"],
            "timestamp": self.cache_stats["last_warmup"],
            "results": warmup_results
        }

    async def _check_gateway_health(self, max_retries: int = 3, retry_delay: float = 2.0) -> bool:
        """Check if gateway is healthy with retry mechanism"""
        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    response = await client.get(f"{self.gateway_url}/health")
                    if response.status_code == 200:
                        logger.info(f"✅ Gateway health check passed (attempt {attempt + 1}/{max_retries})")
                        return True
                    else:
                        logger.warning(f"⚠️ Gateway health check returned {response.status_code} (attempt {attempt + 1}/{max_retries})")
            except httpx.ConnectError as e:
                logger.warning(f"⚠️ Gateway connection error (attempt {attempt + 1}/{max_retries}): {str(e)}")
            except Exception as e:
                logger.warning(f"⚠️ Gateway health check failed (attempt {attempt + 1}/{max_retries}): {str(e)}")
            
            # Wait before retry (except for last attempt)
            if attempt < max_retries - 1:
                await asyncio.sleep(retry_delay)
        
        logger.error(f"❌ Gateway health check failed after {max_retries} attempts")
        return False

    async def _warmup_agent_queries(self, queries: List[Dict], agent_type: str) -> List[Dict]:
        """Warm up queries for a specific agent type"""
        results = []
        
        # Use personal API key for cache warmup (unlimited access)
        # Import at runtime to ensure it's loaded after gateway startup
        try:
            import sys
            if 'personal_user_config' in sys.modules:
                from personal_user_config import PERSONAL_USER_CONFIG
                api_key = PERSONAL_USER_CONFIG.get("api_key", "sk-sahon-personal-2024")
            else:
                # Try importing fresh
                from personal_user_config import PERSONAL_USER_CONFIG
                api_key = PERSONAL_USER_CONFIG.get("api_key", "sk-sahon-personal-2024")
        except Exception as e:
            logger.warning(f"⚠️ Could not load personal config: {str(e)}")
            # Fallback to default key
            api_key = "sk-sahon-personal-2024"
        
        logger.info(f"🔑 Using API key for warmup: {api_key[:15]}...")
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            for query_data in queries:
                try:
                    payload = {
                        "model": query_data["model"],
                        "messages": [{"role": "user", "content": query_data["query"]}],
                        "stream": False
                    }
                    
                    start_time = time.time()
                    response = await client.post(
                        f"{self.gateway_url}/v1/chat/completions",
                        json=payload,
                        headers={"Authorization": f"Bearer {api_key}"}
                    )
                    response_time = time.time() - start_time
                    
                    if response.status_code == 200:
                        data = response.json()
                        results.append({
                            "query": query_data["query"],
                            "model": query_data["model"],
                            "routed_to": data.get("meta", {}).get("routed_to"),
                            "response_time": response_time,
                            "success": True,
                            "cached": data.get("meta", {}).get("cached", False),
                            "cache_hit": data.get("meta", {}).get("cache_hit", False)
                        })
                        
                        if data.get("meta", {}).get("cache_hit"):
                            self.cache_stats["cache_hits"] += 1
                        else:
                            self.cache_stats["cache_misses"] += 1
                    else:
                        results.append({
                            "query": query_data["query"],
                            "model": query_data["model"],
                            "success": False,
                            "error": f"HTTP {response.status_code}",
                            "response_time": response_time
                        })
                        
                except Exception as e:
                    results.append({
                        "query": query_data["query"],
                        "model": query_data["model"],
                        "success": False,
                        "error": str(e)
                    })
        
        return results

    async def test_cache_performance(self):
        """Test cache performance by making duplicate requests"""
        logger.info("🧪 Testing cache performance...")
        
        # Use personal API key for cache test (unlimited access)
        try:
            from personal_user_config import PERSONAL_USER_CONFIG
            api_key = PERSONAL_USER_CONFIG.get("api_key", "sk-sahon-personal-2024")
        except:
            # Fallback to default key if personal config not available
            api_key = "sk-sahon-personal-2024"
        
        test_query = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role": "user", "content": "Test cache performance"}],
            "stream": False
        }
        
        results = []
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # First request (should miss cache)
            start_time = time.time()
            response1 = await client.post(
                f"{self.gateway_url}/v1/chat/completions",
                json=test_query,
                headers={"Authorization": f"Bearer {api_key}"}
            )
            time1 = time.time() - start_time
            
            if response1.status_code == 200:
                data1 = response1.json()
                results.append({
                    "request": "first",
                    "cache_hit": data1.get("meta", {}).get("cache_hit", False),
                    "response_time": time1,
                    "success": True
                })
                
                # Second request (should hit cache)
                start_time = time.time()
                response2 = await client.post(
                    f"{self.gateway_url}/v1/chat/completions",
                    json=test_query,
                    headers={"Authorization": f"Bearer {api_key}"}
                )
                time2 = time.time() - start_time
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    results.append({
                        "request": "second",
                        "cache_hit": data2.get("meta", {}).get("cache_hit", False),
                        "response_time": time2,
                        "success": True
                    })
                    
                    # Performance improvement
                    if time1 > 0 and time2 > 0:
                        improvement = ((time1 - time2) / time1) * 100
                        results.append({
                            "performance_improvement": f"{improvement:.1f}%",
                            "time_saved": f"{time1 - time2:.3f}s"
                        })
        
        return results

    def get_cache_stats(self):
        """Get cache statistics"""
        return {
            **self.cache_stats,
            "hit_rate": f"{(self.cache_stats['cache_hits'] / max(1, self.cache_stats['cache_hits'] + self.cache_stats['cache_misses'])) * 100:.1f}%"
        }

    def clear_cache_stats(self):
        """Clear cache statistics"""
        self.cache_stats = {
            "warmed_queries": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "last_warmup": None,
            "warmup_duration": 0,
            "gateway_warmup": True
        }

# Global instance
cache_warmup = OptimizedCacheWarmup()

async def main():
    """Main function for standalone execution"""
    print("🚀 Starting Optimized Cache Warmup System")
    print("=" * 50)
    
    # Warm up cache
    results = await cache_warmup.warmup_cache_via_gateway()
    
    if "error" not in results:
        print(f"\n📊 Cache Warmup Results:")
        print(f"Total Queries Warmed: {results['total_warmed']}")
        print(f"Duration: {results['duration']:.2f}s")
        
        # Test cache performance
        print(f"\n🧪 Testing Cache Performance...")
        perf_results = await cache_warmup.test_cache_performance()
        
        if perf_results:
            print(f"Cache Performance Test Results:")
            for result in perf_results:
                if "performance_improvement" in result:
                    print(f"Performance Improvement: {result['performance_improvement']}")
                    print(f"Time Saved: {result['time_saved']}")
        
        # Show cache stats
        stats = cache_warmup.get_cache_stats()
        print(f"\n📈 Cache Statistics:")
        print(f"Hit Rate: {stats['hit_rate']}")
        print(f"Cache Hits: {stats['cache_hits']}")
        print(f"Cache Misses: {stats['cache_misses']}")
        
        print(f"\n✅ Optimized cache warmup completed successfully!")
    else:
        print(f"❌ Cache warmup failed: {results['error']}")

if __name__ == "__main__":
    asyncio.run(main())
