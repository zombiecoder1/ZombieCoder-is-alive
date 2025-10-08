#!/usr/bin/env python3
"""
Enhanced System Test with Cache Optimization
Tests the optimized cache system and overall performance
"""

import asyncio
import json
import time
import logging
import httpx
import psutil
from datetime import datetime
from typing import Dict, List, Any
import subprocess
import signal
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnhancedSystemTester:
    def __init__(self):
        self.gateway_url = "http://localhost:8001"
        self.test_results = {
            "test_timestamp": datetime.now().isoformat(),
            "gateway_status": {},
            "cache_optimization": {},
            "agent_routing": {},
            "performance_metrics": {},
            "streaming_tests": {},
            "concurrent_tests": {},
            "overall_status": "pending"
        }
        
        # Test queries for cache testing
        self.cache_test_queries = [
            {"query": "Test cache performance", "model": "gpt-3.5-turbo", "expected_agent": "bengali_nlp"},
            {"query": "Review this code for bugs", "model": "gpt-4", "expected_agent": "code_review"},
            {"query": "Write unit tests", "model": "gpt-4-turbo", "expected_agent": "testing"},
            {"query": "Create documentation", "model": "claude-instant", "expected_agent": "documentation"},
            {"query": "Deploy this application", "model": "davinci-codex", "expected_agent": "deployment"}
        ]

    def test_gateway_status(self):
        """Test gateway health and optimization status"""
        logger.info("🌐 Testing gateway status...")
        
        try:
            response = httpx.get(f"{self.gateway_url}/health", timeout=10)
            if response.status_code == 200:
                health_data = response.json()
                self.test_results["gateway_status"] = {
                    "status": "healthy",
                    "timestamp": health_data.get("timestamp"),
                    "optimizations": health_data.get("optimizations", {}),
                    "streaming_supported": health_data.get("optimizations", {}).get("streaming", {}).get("supported", False)
                }
                logger.info("✅ Gateway is healthy with optimizations")
            else:
                self.test_results["gateway_status"] = {"status": "unhealthy", "error": f"Status code: {response.status_code}"}
                logger.error(f"❌ Gateway returned status {response.status_code}")
        except Exception as e:
            self.test_results["gateway_status"] = {"status": "error", "error": str(e)}
            logger.error(f"❌ Gateway test failed: {str(e)}")

    async def test_cache_optimization(self):
        """Test cache optimization system"""
        logger.info("💾 Testing cache optimization...")
        
        cache_results = {
            "warmup_test": {},
            "performance_test": {},
            "hit_rate_test": {}
        }
        
        async with httpx.AsyncClient(timeout=60) as client:
            # Test 1: Cache warmup
            logger.info("🔥 Testing cache warmup...")
            try:
                warmup_response = await client.post(f"{self.gateway_url}/monitoring/cache/warmup")
                if warmup_response.status_code == 200:
                    warmup_data = warmup_response.json()
                    cache_results["warmup_test"] = {
                        "status": "success",
                        "results": warmup_data.get("results", {})
                    }
                    logger.info("✅ Cache warmup successful")
                else:
                    cache_results["warmup_test"] = {"status": "failed", "error": f"HTTP {warmup_response.status_code}"}
            except Exception as e:
                cache_results["warmup_test"] = {"status": "error", "error": str(e)}
            
            # Test 2: Cache performance (duplicate requests)
            logger.info("⚡ Testing cache performance...")
            test_query = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": "Test cache performance optimization"}],
                "stream": False
            }
            
            try:
                # First request
                start_time = time.time()
                response1 = await client.post(
                    f"{self.gateway_url}/v1/chat/completions",
                    json=test_query,
                    headers={"Authorization": "Bearer cache-test-token"}
                )
                time1 = time.time() - start_time
                
                if response1.status_code == 200:
                    data1 = response1.json()
                    
                    # Second request (should hit cache)
                    start_time = time.time()
                    response2 = await client.post(
                        f"{self.gateway_url}/v1/chat/completions",
                        json=test_query,
                        headers={"Authorization": "Bearer cache-test-token"}
                    )
                    time2 = time.time() - start_time
                    
                    if response2.status_code == 200:
                        data2 = response2.json()
                        
                        cache_results["performance_test"] = {
                            "first_request": {
                                "cache_hit": data1.get("meta", {}).get("cache_hit", False),
                                "response_time": time1,
                                "routed_to": data1.get("meta", {}).get("routed_to")
                            },
                            "second_request": {
                                "cache_hit": data2.get("meta", {}).get("cache_hit", False),
                                "response_time": time2,
                                "routed_to": data2.get("meta", {}).get("routed_to")
                            },
                            "performance_improvement": ((time1 - time2) / time1 * 100) if time1 > 0 else 0
                        }
                        
                        logger.info(f"✅ Cache performance test: {time1:.3f}s -> {time2:.3f}s ({cache_results['performance_test']['performance_improvement']:.1f}% improvement)")
                    else:
                        cache_results["performance_test"] = {"status": "failed", "error": f"Second request failed: HTTP {response2.status_code}"}
                else:
                    cache_results["performance_test"] = {"status": "failed", "error": f"First request failed: HTTP {response1.status_code}"}
                    
            except Exception as e:
                cache_results["performance_test"] = {"status": "error", "error": str(e)}
            
            # Test 3: Cache hit rate
            logger.info("🎯 Testing cache hit rate...")
            try:
                cache_stats_response = await client.get(f"{self.gateway_url}/monitoring/cache")
                if cache_stats_response.status_code == 200:
                    cache_stats = cache_stats_response.json()
                    cache_results["hit_rate_test"] = {
                        "status": "success",
                        "stats": cache_stats
                    }
                    logger.info(f"✅ Cache stats retrieved: {cache_stats.get('hit_rate', 'N/A')} hit rate")
                else:
                    cache_results["hit_rate_test"] = {"status": "failed", "error": f"HTTP {cache_stats_response.status_code}"}
            except Exception as e:
                cache_results["hit_rate_test"] = {"status": "error", "error": str(e)}
        
        self.test_results["cache_optimization"] = cache_results

    async def test_agent_routing_accuracy(self):
        """Test agent routing accuracy with cache optimization"""
        logger.info("🎯 Testing agent routing accuracy...")
        
        routing_results = {}
        
        async with httpx.AsyncClient(timeout=60) as client:
            for query_data in self.cache_test_queries:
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
                        headers={"Authorization": "Bearer routing-test-token"}
                    )
                    response_time = time.time() - start_time
                    
                    if response.status_code == 200:
                        data = response.json()
                        routed_to = data.get("meta", {}).get("routed_to")
                        expected = query_data["expected_agent"]
                        
                        routing_results[query_data["query"][:30]] = {
                            "query": query_data["query"],
                            "model": query_data["model"],
                            "expected_agent": expected,
                            "actual_agent": routed_to,
                            "routing_accurate": routed_to == expected,
                            "response_time": response_time,
                            "cached": data.get("meta", {}).get("cached", False),
                            "cache_hit": data.get("meta", {}).get("cache_hit", False),
                            "status": "success"
                        }
                        
                        accuracy = "✅" if routed_to == expected else "❌"
                        cache_status = "🎯" if data.get("meta", {}).get("cache_hit") else "💾"
                        logger.info(f"{accuracy} {cache_status} {query_data['query'][:30]}... -> {routed_to} ({response_time:.3f}s)")
                    else:
                        routing_results[query_data["query"][:30]] = {
                            "query": query_data["query"],
                            "model": query_data["model"],
                            "status": "error",
                            "error": f"HTTP {response.status_code}",
                            "response_time": response_time
                        }
                        logger.error(f"❌ {query_data['query'][:30]}... -> HTTP {response.status_code}")
                        
                except Exception as e:
                    routing_results[query_data["query"][:30]] = {
                        "query": query_data["query"],
                        "model": query_data["model"],
                        "status": "error",
                        "error": str(e)
                    }
                    logger.error(f"❌ {query_data['query'][:30]}... -> {str(e)}")
        
        # Calculate routing accuracy
        total_queries = len(routing_results)
        accurate_routes = sum(1 for r in routing_results.values() if r.get("routing_accurate", False))
        routing_accuracy = (accurate_routes / total_queries * 100) if total_queries > 0 else 0
        
        self.test_results["agent_routing"] = {
            "results": routing_results,
            "accuracy": routing_accuracy,
            "total_queries": total_queries,
            "accurate_routes": accurate_routes
        }

    async def test_streaming_with_cache(self):
        """Test streaming functionality with cache optimization"""
        logger.info("🔄 Testing streaming with cache...")
        
        streaming_results = []
        
        async with httpx.AsyncClient(timeout=60) as client:
            # Test streaming request
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": "Test streaming with cache optimization"}],
                "stream": True
            }
            
            try:
                start_time = time.time()
                response = await client.post(
                    f"{self.gateway_url}/v1/chat/completions",
                    json=payload,
                    headers={"Authorization": "Bearer streaming-test-token"}
                )
                
                if response.status_code == 200:
                    chunks_received = 0
                    content_received = ""
                    
                    async for chunk in response.aiter_text():
                        if chunk.strip():
                            chunks_received += 1
                            if "content" in chunk:
                                content_received += chunk
                    
                    streaming_results.append({
                        "test": "streaming_with_cache",
                        "status": "success",
                        "chunks_received": chunks_received,
                        "has_content": bool(content_received.strip()),
                        "response_time": time.time() - start_time
                    })
                    logger.info(f"✅ Streaming test: {chunks_received} chunks received")
                else:
                    streaming_results.append({
                        "test": "streaming_with_cache",
                        "status": "error",
                        "error": f"HTTP {response.status_code}"
                    })
                    logger.error(f"❌ Streaming test failed: HTTP {response.status_code}")
                    
            except Exception as e:
                streaming_results.append({
                    "test": "streaming_with_cache",
                    "status": "error",
                    "error": str(e)
                })
                logger.error(f"❌ Streaming test failed: {str(e)}")
        
        self.test_results["streaming_tests"] = {
            "streaming_working": any(r.get("status") == "success" for r in streaming_results),
            "results": streaming_results
        }

    async def test_concurrent_requests_optimized(self):
        """Test concurrent requests with cache optimization"""
        logger.info("⚡ Testing concurrent requests with cache...")
        
        async def make_request(query_id):
            try:
                async with httpx.AsyncClient(timeout=30) as client:
                    payload = {
                        "model": "gpt-3.5-turbo",
                        "messages": [{"role": "user", "content": f"Concurrent test query {query_id}"}],
                        "stream": False
                    }
                    
                    start_time = time.time()
                    response = await client.post(
                        f"{self.gateway_url}/v1/chat/completions",
                        json=payload,
                        headers={"Authorization": "Bearer concurrent-test-token"}
                    )
                    response_time = time.time() - start_time
                    
                    data = response.json() if response.status_code == 200 else {}
                    
                    return {
                        "query_id": query_id,
                        "status_code": response.status_code,
                        "response_time": response_time,
                        "success": response.status_code == 200,
                        "cached": data.get("meta", {}).get("cached", False),
                        "cache_hit": data.get("meta", {}).get("cache_hit", False)
                    }
            except Exception as e:
                return {
                    "query_id": query_id,
                    "error": str(e),
                    "success": False
                }
        
        # Test with 15 concurrent requests (some should hit cache)
        logger.info("Sending 15 concurrent requests...")
        start_time = time.time()
        
        tasks = [make_request(i) for i in range(15)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        total_time = time.time() - start_time
        
        successful_requests = sum(1 for r in results if isinstance(r, dict) and r.get("success"))
        failed_requests = len(results) - successful_requests
        cache_hits = sum(1 for r in results if isinstance(r, dict) and r.get("cache_hit"))
        
        self.test_results["concurrent_tests"] = {
            "total_requests": len(results),
            "successful_requests": successful_requests,
            "failed_requests": failed_requests,
            "cache_hits": cache_hits,
            "total_time": total_time,
            "requests_per_second": len(results) / total_time if total_time > 0 else 0,
            "cache_hit_rate": (cache_hits / successful_requests * 100) if successful_requests > 0 else 0,
            "server_stable": successful_requests >= 12,  # At least 80% success rate
            "status": "stable" if successful_requests >= 12 else "unstable"
        }
        
        logger.info(f"✅ Concurrent test: {successful_requests}/15 successful, {cache_hits} cache hits in {total_time:.2f}s")

    def calculate_performance_metrics(self):
        """Calculate overall performance metrics"""
        logger.info("📊 Calculating enhanced performance metrics...")
        
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "gateway_healthy": self.test_results["gateway_status"].get("status") == "healthy",
            "cache_optimization_working": any(
                test.get("status") == "success" 
                for test in self.test_results["cache_optimization"].values()
            ),
            "routing_accuracy": self.test_results["agent_routing"].get("accuracy", 0),
            "streaming_working": self.test_results["streaming_tests"].get("streaming_working", False),
            "concurrent_stable": self.test_results["concurrent_tests"].get("server_stable", False),
            "cache_hit_rate": self.test_results["concurrent_tests"].get("cache_hit_rate", 0)
        }
        
        # Calculate overall health score
        health_checks = [
            metrics["gateway_healthy"],
            metrics["cache_optimization_working"],
            metrics["routing_accuracy"] >= 80,  # At least 80% routing accuracy
            metrics["streaming_working"],
            metrics["concurrent_stable"]
        ]
        
        metrics["overall_health_score"] = (sum(health_checks) / len(health_checks)) * 100
        metrics["overall_status"] = "excellent" if metrics["overall_health_score"] >= 90 else \
                                  "good" if metrics["overall_health_score"] >= 70 else \
                                  "fair" if metrics["overall_health_score"] >= 50 else "poor"
        
        self.test_results["performance_metrics"] = metrics
        logger.info(f"✅ Enhanced performance metrics calculated - Health Score: {metrics['overall_health_score']:.1f}%")

    async def run_enhanced_test(self):
        """Run all enhanced tests"""
        logger.info("🧪 Starting enhanced system test with cache optimization...")
        logger.info("=" * 70)
        
        try:
            # Run tests
            self.test_gateway_status()
            await self.test_cache_optimization()
            await self.test_agent_routing_accuracy()
            await self.test_streaming_with_cache()
            await self.test_concurrent_requests_optimized()
            
            # Calculate metrics
            self.calculate_performance_metrics()
            
            # Set overall status
            self.test_results["overall_status"] = self.test_results["performance_metrics"]["overall_status"]
            
            logger.info("=" * 70)
            logger.info(f"🎉 Enhanced test completed - Status: {self.test_results['overall_status']}")
            
        except Exception as e:
            logger.error(f"❌ Enhanced test failed: {str(e)}")
            self.test_results["overall_status"] = "failed"
            self.test_results["error"] = str(e)
        
        finally:
            # Save results
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = f"/home/sahon/Desktop/Open-AI-Gateway/reports/enhanced_test_report_{timestamp}.json"
            
            os.makedirs("/home/sahon/Desktop/Open-AI-Gateway/reports", exist_ok=True)
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(self.test_results, f, indent=2, ensure_ascii=False)
            
            logger.info(f"📄 Enhanced test report saved: {report_file}")
            
            # Print summary
            self.print_enhanced_summary()
            
            return self.test_results

    def print_enhanced_summary(self):
        """Print enhanced test summary"""
        logger.info("📊 ENHANCED TEST SUMMARY")
        logger.info("=" * 50)
        
        metrics = self.test_results["performance_metrics"]
        
        logger.info(f"Gateway Status: {'✅ Healthy' if metrics['gateway_healthy'] else '❌ Unhealthy'}")
        logger.info(f"Cache Optimization: {'✅ Working' if metrics['cache_optimization_working'] else '❌ Not Working'}")
        logger.info(f"Routing Accuracy: {metrics['routing_accuracy']:.1f}%")
        logger.info(f"Streaming: {'✅ Working' if metrics['streaming_working'] else '❌ Not Working'}")
        logger.info(f"Concurrent Requests: {'✅ Stable' if metrics['concurrent_stable'] else '❌ Unstable'}")
        logger.info(f"Cache Hit Rate: {metrics['cache_hit_rate']:.1f}%")
        logger.info(f"Overall Health Score: {metrics['overall_health_score']:.1f}%")
        logger.info(f"Overall Status: {metrics['overall_status'].upper()}")
        logger.info("=" * 50)

async def main():
    tester = EnhancedSystemTester()
    results = await tester.run_enhanced_test()
    return results

if __name__ == "__main__":
    asyncio.run(main())
