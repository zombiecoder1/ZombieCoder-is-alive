#!/usr/bin/env python3
"""
Comprehensive System Test for ZombieCoder Gateway
Tests all agents, routing, caching, memory, concurrent requests, and streaming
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
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ComprehensiveSystemTester:
    def __init__(self):
        self.gateway_url = "http://localhost:8001"
        self.test_results = {
            "test_timestamp": datetime.now().isoformat(),
            "gateway_status": {},
            "agent_routing": {},
            "cache_system": {},
            "memory_usage": {},
            "concurrent_requests": {},
            "streaming_tests": {},
            "performance_metrics": {},
            "overall_status": "pending"
        }
        self.agent_processes = {}
        
        # Test queries for different agents
        self.test_queries = {
            "bengali_nlp": [
                "আমার কোডে কি সমস্যা আছে?",
                "এই ফাংশনটি কিভাবে কাজ করে?",
                "বাংলায় comment যোগ করো"
            ],
            "code_generation": [
                "Create a Python function to read CSV file",
                "Generate a REST API endpoint for user management",
                "Write a JavaScript function to validate email"
            ],
            "code_review": [
                "Review this code for security issues",
                "Check this function for bugs",
                "Analyze this code for performance improvements"
            ],
            "testing": [
                "Write unit tests for this function",
                "Create test cases for user login",
                "Generate integration tests for API"
            ],
            "documentation": [
                "Write README for this project",
                "Create API documentation",
                "Generate user manual for this feature"
            ],
            "deployment": [
                "Create Docker configuration for this app",
                "Set up CI/CD pipeline",
                "Configure production deployment"
            ]
        }

    def start_agents(self):
        """Start all agent services"""
        logger.info("🚀 Starting all agent services...")
        
        agents = [
            {"name": "bengali-nlp", "port": 8002, "script": "agents/bengali-nlp/main.py"},
            {"name": "code-generation", "port": 8003, "script": "agents/code-generation/main.py"},
            {"name": "code-review", "port": 8004, "script": "agents/code-review/main.py"},
            {"name": "documentation", "port": 8005, "script": "agents/documentation/main.py"},
            {"name": "testing", "port": 8006, "script": "agents/testing/main.py"},
            {"name": "deployment", "port": 8007, "script": "agents/deployment/main.py"}
        ]
        
        for agent in agents:
            try:
                logger.info(f"Starting {agent['name']} on port {agent['port']}...")
                process = subprocess.Popen(
                    ["python", agent["script"]],
                    cwd="/home/sahon/Desktop/Open-AI-Gateway",
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                self.agent_processes[agent["name"]] = process
                
                # Wait a bit for agent to start
                time.sleep(3)
                
                # Check if agent is responding
                try:
                    response = httpx.get(f"http://localhost:{agent['port']}/health", timeout=5)
                    if response.status_code == 200:
                        logger.info(f"✅ {agent['name']} started successfully")
                        self.test_results["agent_routing"][agent["name"]] = "healthy"
                    else:
                        logger.warning(f"⚠️ {agent['name']} responded with status {response.status_code}")
                        self.test_results["agent_routing"][agent["name"]] = f"status_{response.status_code}"
                except Exception as e:
                    logger.error(f"❌ {agent['name']} failed to start: {str(e)}")
                    self.test_results["agent_routing"][agent["name"]] = "unhealthy"
                    
            except Exception as e:
                logger.error(f"❌ Failed to start {agent['name']}: {str(e)}")
                self.test_results["agent_routing"][agent["name"]] = "failed"
        
        # Wait for all agents to be ready
        logger.info("⏳ Waiting for all agents to be ready...")
        time.sleep(10)

    def test_gateway_status(self):
        """Test gateway health and status"""
        logger.info("🌐 Testing gateway status...")
        
        try:
            response = httpx.get(f"{self.gateway_url}/health", timeout=10)
            if response.status_code == 200:
                health_data = response.json()
                self.test_results["gateway_status"] = {
                    "status": "healthy",
                    "timestamp": health_data.get("timestamp"),
                    "optimizations": health_data.get("optimizations", {}),
                    "agents_status": {k: v for k, v in health_data.items() if k in ["bengali_nlp", "code_generation", "code_review", "documentation", "testing", "deployment"]}
                }
                logger.info("✅ Gateway is healthy")
            else:
                self.test_results["gateway_status"] = {"status": "unhealthy", "error": f"Status code: {response.status_code}"}
                logger.error(f"❌ Gateway returned status {response.status_code}")
        except Exception as e:
            self.test_results["gateway_status"] = {"status": "error", "error": str(e)}
            logger.error(f"❌ Gateway test failed: {str(e)}")

    async def test_agent_routing(self):
        """Test routing to different agents"""
        logger.info("🎯 Testing agent routing...")
        
        async with httpx.AsyncClient(timeout=30) as client:
            for agent_type, queries in self.test_queries.items():
                logger.info(f"Testing {agent_type} routing...")
                agent_results = []
                
                for query in queries[:2]:  # Test first 2 queries per agent
                    try:
                        payload = {
                            "model": "gpt-3.5-turbo",
                            "messages": [{"role": "user", "content": query}],
                            "stream": False
                        }
                        
                        start_time = time.time()
                        response = await client.post(
                            f"{self.gateway_url}/v1/chat/completions",
                            json=payload,
                            headers={"Authorization": "Bearer test-token"}
                        )
                        response_time = time.time() - start_time
                        
                        if response.status_code == 200:
                            data = response.json()
                            agent_results.append({
                                "query": query,
                                "routed_to": data.get("meta", {}).get("routed_to"),
                                "response_time": response_time,
                                "status": "success",
                                "has_content": bool(data.get("choices", [{}])[0].get("message", {}).get("content"))
                            })
                            logger.info(f"✅ {agent_type}: {query[:30]}... -> {data.get('meta', {}).get('routed_to')}")
                        else:
                            agent_results.append({
                                "query": query,
                                "status": "error",
                                "error": f"HTTP {response.status_code}",
                                "response_time": response_time
                            })
                            logger.error(f"❌ {agent_type}: {query[:30]}... -> HTTP {response.status_code}")
                            
                    except Exception as e:
                        agent_results.append({
                            "query": query,
                            "status": "error",
                            "error": str(e)
                        })
                        logger.error(f"❌ {agent_type}: {query[:30]}... -> {str(e)}")
                
                self.test_results["agent_routing"][agent_type] = agent_results

    async def test_cache_system(self):
        """Test caching functionality"""
        logger.info("💾 Testing cache system...")
        
        test_query = "Test cache functionality"
        cache_results = []
        
        async with httpx.AsyncClient(timeout=30) as client:
            # First request (should miss cache)
            try:
                payload = {
                    "model": "gpt-3.5-turbo",
                    "messages": [{"role": "user", "content": test_query}],
                    "stream": False
                }
                
                start_time = time.time()
                response1 = await client.post(
                    f"{self.gateway_url}/v1/chat/completions",
                    json=payload,
                    headers={"Authorization": "Bearer test-token"}
                )
                time1 = time.time() - start_time
                
                if response1.status_code == 200:
                    data1 = response1.json()
                    cache_results.append({
                        "request": "first",
                        "cache_hit": data1.get("meta", {}).get("cache_hit", False),
                        "response_time": time1,
                        "status": "success"
                    })
                    
                    # Second request (should hit cache if working)
                    start_time = time.time()
                    response2 = await client.post(
                        f"{self.gateway_url}/v1/chat/completions",
                        json=payload,
                        headers={"Authorization": "Bearer test-token"}
                    )
                    time2 = time.time() - start_time
                    
                    if response2.status_code == 200:
                        data2 = response2.json()
                        cache_results.append({
                            "request": "second",
                            "cache_hit": data2.get("meta", {}).get("cache_hit", False),
                            "response_time": time2,
                            "status": "success"
                        })
                        
                        # Check cache stats
                        try:
                            cache_response = await client.get(f"{self.gateway_url}/monitoring/cache")
                            if cache_response.status_code == 200:
                                cache_stats = cache_response.json()
                                self.test_results["cache_system"] = {
                                    "test_results": cache_results,
                                    "cache_stats": cache_stats,
                                    "cache_working": any(r["cache_hit"] for r in cache_results)
                                }
                            else:
                                self.test_results["cache_system"] = {"test_results": cache_results, "error": "Could not get cache stats"}
                        except Exception as e:
                            self.test_results["cache_system"] = {"test_results": cache_results, "error": f"Cache stats error: {str(e)}"}
                    else:
                        self.test_results["cache_system"] = {"test_results": cache_results, "error": f"Second request failed: {response2.status_code}"}
                else:
                    self.test_results["cache_system"] = {"error": f"First request failed: {response1.status_code}"}
                    
            except Exception as e:
                self.test_results["cache_system"] = {"error": str(e)}
                logger.error(f"❌ Cache test failed: {str(e)}")

    def test_memory_usage(self):
        """Test memory usage and monitoring"""
        logger.info("🧠 Testing memory usage...")
        
        try:
            # Get initial memory
            initial_memory = psutil.virtual_memory()
            
            # Make some requests to increase memory usage
            import requests
            for i in range(5):
                try:
                    response = requests.post(
                        f"{self.gateway_url}/v1/chat/completions",
                        json={
                            "model": "gpt-3.5-turbo",
                            "messages": [{"role": "user", "content": f"Test memory usage {i}"}],
                            "stream": False
                        },
                        headers={"Authorization": "Bearer test-token"},
                        timeout=10
                    )
                except:
                    pass
            
            time.sleep(2)
            
            # Get final memory
            final_memory = psutil.virtual_memory()
            
            self.test_results["memory_usage"] = {
                "initial_memory_percent": initial_memory.percent,
                "final_memory_percent": final_memory.percent,
                "memory_change": final_memory.percent - initial_memory.percent,
                "available_memory_mb": final_memory.available // (1024 * 1024),
                "total_memory_mb": final_memory.total // (1024 * 1024),
                "status": "healthy" if final_memory.percent < 90 else "high_usage"
            }
            
            logger.info(f"✅ Memory test completed - Usage: {final_memory.percent:.1f}%")
            
        except Exception as e:
            self.test_results["memory_usage"] = {"error": str(e)}
            logger.error(f"❌ Memory test failed: {str(e)}")

    async def test_concurrent_requests(self):
        """Test concurrent requests handling"""
        logger.info("⚡ Testing concurrent requests...")
        
        async def make_request(query_id):
            try:
                async with httpx.AsyncClient(timeout=30) as client:
                    start_time = time.time()
                    response = await client.post(
                        f"{self.gateway_url}/v1/chat/completions",
                        json={
                            "model": "gpt-3.5-turbo",
                            "messages": [{"role": "user", "content": f"Concurrent test query {query_id}"}],
                            "stream": False
                        },
                        headers={"Authorization": "Bearer test-token"}
                    )
                    response_time = time.time() - start_time
                    
                    return {
                        "query_id": query_id,
                        "status_code": response.status_code,
                        "response_time": response_time,
                        "success": response.status_code == 200
                    }
            except Exception as e:
                return {
                    "query_id": query_id,
                    "error": str(e),
                    "success": False
                }
        
        # Test with 10 concurrent requests
        logger.info("Sending 10 concurrent requests...")
        start_time = time.time()
        
        tasks = [make_request(i) for i in range(10)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        total_time = time.time() - start_time
        
        successful_requests = sum(1 for r in results if isinstance(r, dict) and r.get("success"))
        failed_requests = len(results) - successful_requests
        
        self.test_results["concurrent_requests"] = {
            "total_requests": len(results),
            "successful_requests": successful_requests,
            "failed_requests": failed_requests,
            "total_time": total_time,
            "requests_per_second": len(results) / total_time if total_time > 0 else 0,
            "results": results,
            "server_stable": successful_requests >= 8,  # At least 80% success rate
            "status": "stable" if successful_requests >= 8 else "unstable"
        }
        
        logger.info(f"✅ Concurrent test: {successful_requests}/10 successful in {total_time:.2f}s")

    async def test_streaming_capability(self):
        """Test streaming functionality"""
        logger.info("🔄 Testing streaming capability...")
        
        streaming_results = []
        
        async with httpx.AsyncClient(timeout=60) as client:
            # Test streaming request
            try:
                payload = {
                    "model": "gpt-3.5-turbo",
                    "messages": [{"role": "user", "content": "Test streaming response"}],
                    "stream": True
                }
                
                start_time = time.time()
                response = await client.post(
                    f"{self.gateway_url}/v1/chat/completions",
                    json=payload,
                    headers={"Authorization": "Bearer test-token"}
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
                        "test": "streaming_request",
                        "status": "success",
                        "chunks_received": chunks_received,
                        "has_content": bool(content_received.strip()),
                        "response_time": time.time() - start_time
                    })
                    logger.info(f"✅ Streaming test: {chunks_received} chunks received")
                else:
                    streaming_results.append({
                        "test": "streaming_request",
                        "status": "error",
                        "error": f"HTTP {response.status_code}"
                    })
                    logger.error(f"❌ Streaming test failed: HTTP {response.status_code}")
                    
            except Exception as e:
                streaming_results.append({
                    "test": "streaming_request",
                    "status": "error",
                    "error": str(e)
                })
                logger.error(f"❌ Streaming test failed: {str(e)}")
        
        self.test_results["streaming_tests"] = {
            "streaming_working": any(r.get("status") == "success" for r in streaming_results),
            "results": streaming_results
        }

    def calculate_performance_metrics(self):
        """Calculate overall performance metrics"""
        logger.info("📊 Calculating performance metrics...")
        
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "gateway_healthy": self.test_results["gateway_status"].get("status") == "healthy",
            "agents_healthy": sum(1 for agent, result in self.test_results["agent_routing"].items() 
                                if isinstance(result, list) and any(r.get("status") == "success" for r in result)),
            "total_agents": len([k for k in self.test_results["agent_routing"].keys() if k in self.test_queries]),
            "cache_working": self.test_results["cache_system"].get("cache_working", False),
            "memory_healthy": self.test_results["memory_usage"].get("status") == "healthy",
            "concurrent_stable": self.test_results["concurrent_requests"].get("server_stable", False),
            "streaming_working": self.test_results["streaming_tests"].get("streaming_working", False)
        }
        
        # Calculate overall health score
        health_checks = [
            metrics["gateway_healthy"],
            metrics["agents_healthy"] >= 3,  # At least 3 agents working
            metrics["memory_healthy"],
            metrics["concurrent_stable"],
            metrics["streaming_working"]
        ]
        
        metrics["overall_health_score"] = (sum(health_checks) / len(health_checks)) * 100
        metrics["overall_status"] = "excellent" if metrics["overall_health_score"] >= 90 else \
                                  "good" if metrics["overall_health_score"] >= 70 else \
                                  "fair" if metrics["overall_health_score"] >= 50 else "poor"
        
        self.test_results["performance_metrics"] = metrics
        logger.info(f"✅ Performance metrics calculated - Health Score: {metrics['overall_health_score']:.1f}%")

    def stop_agents(self):
        """Stop all agent processes"""
        logger.info("🛑 Stopping all agent processes...")
        
        for name, process in self.agent_processes.items():
            try:
                process.terminate()
                process.wait(timeout=5)
                logger.info(f"✅ {name} stopped")
            except subprocess.TimeoutExpired:
                process.kill()
                logger.warning(f"⚠️ {name} killed (didn't stop gracefully)")
            except Exception as e:
                logger.error(f"❌ Error stopping {name}: {str(e)}")

    async def run_comprehensive_test(self):
        """Run all tests"""
        logger.info("🧪 Starting comprehensive system test...")
        logger.info("=" * 60)
        
        try:
            # Start agents
            self.start_agents()
            
            # Run tests
            self.test_gateway_status()
            await self.test_agent_routing()
            await self.test_cache_system()
            self.test_memory_usage()
            await self.test_concurrent_requests()
            await self.test_streaming_capability()
            
            # Calculate metrics
            self.calculate_performance_metrics()
            
            # Set overall status
            self.test_results["overall_status"] = self.test_results["performance_metrics"]["overall_status"]
            
            logger.info("=" * 60)
            logger.info(f"🎉 Comprehensive test completed - Status: {self.test_results['overall_status']}")
            
        except Exception as e:
            logger.error(f"❌ Test failed: {str(e)}")
            self.test_results["overall_status"] = "failed"
            self.test_results["error"] = str(e)
        
        finally:
            # Stop agents
            self.stop_agents()
            
            # Save results
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = f"/home/sahon/Desktop/Open-AI-Gateway/reports/comprehensive_test_report_{timestamp}.json"
            
            os.makedirs("/home/sahon/Desktop/Open-AI-Gateway/reports", exist_ok=True)
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(self.test_results, f, indent=2, ensure_ascii=False)
            
            logger.info(f"📄 Test report saved: {report_file}")
            
            # Print summary
            self.print_summary()
            
            return self.test_results

    def print_summary(self):
        """Print test summary"""
        logger.info("📊 TEST SUMMARY")
        logger.info("=" * 40)
        
        metrics = self.test_results["performance_metrics"]
        
        logger.info(f"Gateway Status: {'✅ Healthy' if metrics['gateway_healthy'] else '❌ Unhealthy'}")
        logger.info(f"Agents Working: {metrics['agents_healthy']}/{metrics['total_agents']}")
        logger.info(f"Cache System: {'✅ Working' if metrics['cache_working'] else '❌ Not Working'}")
        logger.info(f"Memory Usage: {'✅ Healthy' if metrics['memory_healthy'] else '❌ High Usage'}")
        logger.info(f"Concurrent Requests: {'✅ Stable' if metrics['concurrent_stable'] else '❌ Unstable'}")
        logger.info(f"Streaming: {'✅ Working' if metrics['streaming_working'] else '❌ Not Working'}")
        logger.info(f"Overall Health Score: {metrics['overall_health_score']:.1f}%")
        logger.info(f"Overall Status: {metrics['overall_status'].upper()}")
        logger.info("=" * 40)

async def main():
    tester = ComprehensiveSystemTester()
    results = await tester.run_comprehensive_test()
    return results

if __name__ == "__main__":
    asyncio.run(main())
