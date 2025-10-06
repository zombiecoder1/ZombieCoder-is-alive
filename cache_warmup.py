"""
Cache Warmup System for ZombieCoder Gateway
Pre-loads common queries to improve first-load response times
"""

import asyncio
import json
import time
from typing import Dict, List, Any
from datetime import datetime, timedelta
import aiohttp
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CacheWarmupManager:
    def __init__(self, gateway_url: str = "http://localhost:8001"):
        self.gateway_url = gateway_url
        self.cache_stats = {
            "warmed_queries": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "last_warmup": None,
            "warmup_duration": 0
        }
        
        # Common Bengali NLP queries
        self.bengali_queries = [
            "আমার কোডে কি সমস্যা আছে?",
            "এই ফাংশনটি কিভাবে কাজ করে?",
            "কোডটি optimize করতে হবে",
            "বাংলায় comment যোগ করো",
            "error fix করো",
            "কোড review করো",
            "performance improve করো",
            "security check করো",
            "documentation লেখো",
            "test case লেখো"
        ]
        
        # Common code generation prompts
        self.code_prompts = [
            "Create a React component for user login",
            "Write a Python function to read CSV file",
            "Generate a REST API endpoint for user management",
            "Create a database schema for e-commerce",
            "Write a JavaScript function to validate email",
            "Generate a Docker configuration for Node.js app",
            "Create a SQL query to get user statistics",
            "Write a Python script to process images",
            "Generate a TypeScript interface for API response",
            "Create a utility function for date formatting"
        ]
        
        # Common documentation requests
        self.doc_requests = [
            "Generate API documentation for this endpoint",
            "Write README for this project",
            "Create user manual for this feature",
            "Generate code comments and documentation",
            "Write installation guide",
            "Create troubleshooting guide",
            "Generate changelog format",
            "Write contribution guidelines",
            "Create architecture documentation",
            "Generate deployment guide"
        ]
        
        # Cache storage - Ultra optimized for memory
        self.cache = {}
        self.cache_ttl = 900  # 15 minutes TTL (further reduced)
        self.max_cache_size = 20  # Minimal cache size for memory

        # Local agent URL map (avoid calling gateway during warmup)
        self.agent_urls = {
            "bengali_nlp": "http://127.0.0.1:8002",
            "code_generation": "http://127.0.0.1:8003",
            "code_review": "http://127.0.0.1:8004",
            "documentation": "http://127.0.0.1:8005",
            "testing": "http://127.0.0.1:8006",
            "deployment": "http://127.0.0.1:8007",
            "voice_processor": "http://127.0.0.1:8014",
        }
        
    async def warmup_cache(self) -> Dict[str, Any]:
        """Warm up cache with common queries"""
        start_time = time.time()
        logger.info("🔥 Starting cache warmup...")
        
        warmup_results = {
            "bengali_queries": await self._warmup_bengali_queries(),
            "code_prompts": await self._warmup_code_prompts(),
            "doc_requests": await self._warmup_doc_requests(),
            "timestamp": datetime.now().isoformat()
        }
        
        self.cache_stats["warmed_queries"] = sum(len(queries) for queries in warmup_results.values() if isinstance(queries, list))
        self.cache_stats["last_warmup"] = datetime.now().isoformat()
        self.cache_stats["warmup_duration"] = time.time() - start_time
        
        logger.info(f"✅ Cache warmup completed in {self.cache_stats['warmup_duration']:.2f}s")
        logger.info(f"📊 Warmed {self.cache_stats['warmed_queries']} queries")
        
        return warmup_results
    
    async def _warmup_bengali_queries(self) -> List[Dict[str, Any]]:
        """Warm up Bengali NLP queries"""
        logger.info("🇧🇩 Warming up Bengali NLP queries...")
        results = []
        
        async with aiohttp.ClientSession() as session:
            tasks = []
            for query in self.bengali_queries:
                task = self._warmup_single_query(session, query, "bengali_nlp")
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions
        valid_results = [r for r in results if isinstance(r, dict)]
        logger.info(f"✅ Bengali queries warmed: {len(valid_results)}/{len(self.bengali_queries)}")
        
        return valid_results
    
    async def _warmup_code_prompts(self) -> List[Dict[str, Any]]:
        """Warm up code generation prompts"""
        logger.info("💻 Warming up code generation prompts...")
        results = []
        
        async with aiohttp.ClientSession() as session:
            tasks = []
            for prompt in self.code_prompts:
                task = self._warmup_single_query(session, prompt, "code_generation")
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
        
        valid_results = [r for r in results if isinstance(r, dict)]
        logger.info(f"✅ Code prompts warmed: {len(valid_results)}/{len(self.code_prompts)}")
        
        return valid_results
    
    async def _warmup_doc_requests(self) -> List[Dict[str, Any]]:
        """Warm up documentation requests"""
        logger.info("📚 Warming up documentation requests...")
        results = []
        
        async with aiohttp.ClientSession() as session:
            tasks = []
            for request in self.doc_requests:
                task = self._warmup_single_query(session, request, "documentation")
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
        
        valid_results = [r for r in results if isinstance(r, dict)]
        logger.info(f"✅ Doc requests warmed: {len(valid_results)}/{len(self.doc_requests)}")
        
        return valid_results
    
    async def _warmup_single_query(self, session: aiohttp.ClientSession, query: str, agent: str) -> Dict[str, Any]:
        """Warm up a single query"""
        try:
            cache_key = f"{agent}:{hash(query)}"
            
            # Check if already cached
            if cache_key in self.cache:
                cached_data = self.cache[cache_key]
                if time.time() - cached_data["timestamp"] < self.cache_ttl:
                    self.cache_stats["cache_hits"] += 1
                    return cached_data["response"]
            
            # Make request to gateway
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": query}],
                "max_tokens": 500,
                "temperature": 0.7
            }
            
            # Prefer calling the agent directly to avoid gateway circular dependency
            target_base = self.agent_urls.get(agent, self.gateway_url)
            url = f"{target_base}/v1/chat/completions"

            async with session.post(
                url,
                json=payload,
                headers={"Authorization": "Bearer test-token"},
                timeout=aiohttp.ClientTimeout(total=10)  # Reduced timeout
            ) as response:
                if response.status == 200:
                    response_data = await response.json()
                    
                    # Cache the response (with size limit)
                    if len(self.cache) < self.max_cache_size:
                        self.cache[cache_key] = {
                            "response": response_data,
                            "timestamp": time.time(),
                            "query": query,
                            "agent": agent
                        }
                    else:
                        # Remove oldest cache entry
                        oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k]["timestamp"])
                        del self.cache[oldest_key]
                        self.cache[cache_key] = {
                            "response": response_data,
                            "timestamp": time.time(),
                            "query": query,
                            "agent": agent
                        }
                    
                    self.cache_stats["cache_misses"] += 1
                    return response_data
                else:
                    logger.warning(f"Failed to warmup query: {query[:50]}... (Status: {response.status})")
                    return None
                    
        except Exception as e:
            logger.error(f"Error warming up query '{query[:50]}...': {str(e)}")
            return None
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        cache_size = len(self.cache)
        hit_rate = 0
        if self.cache_stats["cache_hits"] + self.cache_stats["cache_misses"] > 0:
            hit_rate = self.cache_stats["cache_hits"] / (self.cache_stats["cache_hits"] + self.cache_stats["cache_misses"])
        
        return {
            **self.cache_stats,
            "cache_size": cache_size,
            "hit_rate": f"{hit_rate:.2%}",
            "cache_ttl": self.cache_ttl
        }
    
    def clear_cache(self):
        """Clear the cache"""
        self.cache.clear()
        self.cache_stats["cache_hits"] = 0
        self.cache_stats["cache_misses"] = 0
        logger.info("🗑️ Cache cleared")
    
    async def get_cached_response(self, query: str, agent: str) -> Dict[str, Any] | None:
        """Get cached response if available"""
        cache_key = f"{agent}:{hash(query)}"
        
        if cache_key in self.cache:
            cached_data = self.cache[cache_key]
            if time.time() - cached_data["timestamp"] < self.cache_ttl:
                self.cache_stats["cache_hits"] += 1
                return cached_data["response"]
            else:
                # Remove expired cache
                del self.cache[cache_key]
        
        self.cache_stats["cache_misses"] += 1
        return None

# Global cache manager instance
cache_manager = CacheWarmupManager()

async def main():
    """Main function to run cache warmup"""
    print("🚀 Starting ZombieCoder Cache Warmup System")
    print("=" * 50)
    
    # Run cache warmup
    results = await cache_manager.warmup_cache()
    
    # Display results
    print("\n📊 Cache Warmup Results:")
    print(f"Bengali Queries: {len(results['bengali_queries'])}")
    print(f"Code Prompts: {len(results['code_prompts'])}")
    print(f"Doc Requests: {len(results['doc_requests'])}")
    
    # Display cache stats
    stats = cache_manager.get_cache_stats()
    print(f"\n📈 Cache Statistics:")
    print(f"Total Queries Warmed: {stats['warmed_queries']}")
    print(f"Cache Size: {stats['cache_size']}")
    print(f"Hit Rate: {stats['hit_rate']}")
    print(f"Warmup Duration: {stats['warmup_duration']:.2f}s")
    
    print("\n✅ Cache warmup completed successfully!")

if __name__ == "__main__":
    asyncio.run(main())
