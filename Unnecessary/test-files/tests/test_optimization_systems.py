"""
Test script for ZombieCoder Gateway Optimization Systems
Tests Cache Warmup, Task Queue, and Connection Pool Monitoring
"""

import asyncio
import json
import time
import aiohttp
from typing import Dict, List, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OptimizationTester:
    def __init__(self, gateway_url: str = "http://localhost:8001"):
        self.gateway_url = gateway_url
        self.test_results = {
            "cache_tests": [],
            "task_queue_tests": [],
            "connection_pool_tests": [],
            "performance_tests": [],
            "overall_score": 0
        }
    
    async def run_all_tests(self):
        """Run all optimization system tests"""
        print("🚀 Starting ZombieCoder Optimization Systems Test Suite")
        print("=" * 60)
        
        # Test 1: Cache Warmup System
        await self.test_cache_warmup()
        
        # Test 2: Task Queue System
        await self.test_task_queue()
        
        # Test 3: Connection Pool Monitoring
        await self.test_connection_pool_monitoring()
        
        # Test 4: Performance Tests
        await self.test_performance()
        
        # Generate final report
        self.generate_final_report()
    
    async def test_cache_warmup(self):
        """Test cache warmup system"""
        print("\n🔥 Testing Cache Warmup System...")
        print("-" * 40)
        
        try:
            # Test cache warmup endpoint
            async with aiohttp.ClientSession() as session:
                response = await session.post(f"{self.gateway_url}/monitoring/cache/warmup")
                if response.status == 200:
                    result = await response.json()
                    print(f"✅ Cache warmup successful: {result['message']}")
                    self.test_results["cache_tests"].append({
                        "test": "cache_warmup",
                        "status": "passed",
                        "message": "Cache warmup completed successfully"
                    })
                else:
                    print(f"❌ Cache warmup failed: {response.status}")
                    self.test_results["cache_tests"].append({
                        "test": "cache_warmup",
                        "status": "failed",
                        "message": f"HTTP {response.status}"
                    })
                
                # Test cache stats
                response = await session.get(f"{self.gateway_url}/monitoring/cache")
                if response.status == 200:
                    stats = await response.json()
                    print(f"📊 Cache Stats: {stats['cache_size']} items, {stats['hit_rate']} hit rate")
                    self.test_results["cache_tests"].append({
                        "test": "cache_stats",
                        "status": "passed",
                        "stats": stats
                    })
                else:
                    print(f"❌ Cache stats failed: {response.status}")
                    self.test_results["cache_tests"].append({
                        "test": "cache_stats",
                        "status": "failed",
                        "message": f"HTTP {response.status}"
                    })
                
        except Exception as e:
            print(f"❌ Cache warmup test error: {str(e)}")
            self.test_results["cache_tests"].append({
                "test": "cache_warmup",
                "status": "error",
                "message": str(e)
            })
    
    async def test_task_queue(self):
        """Test task queue system"""
        print("\n📋 Testing Task Queue System...")
        print("-" * 40)
        
        try:
            async with aiohttp.ClientSession() as session:
                # Test task queue stats
                response = await session.get(f"{self.gateway_url}/monitoring/task-queue")
                if response.status == 200:
                    stats = await response.json()
                    print(f"✅ Task Queue Stats: {stats['total_queues']} queues, {stats['active_workers']} workers")
                    self.test_results["task_queue_tests"].append({
                        "test": "task_queue_stats",
                        "status": "passed",
                        "stats": stats
                    })
                else:
                    print(f"❌ Task queue stats failed: {response.status}")
                    self.test_results["task_queue_tests"].append({
                        "test": "task_queue_stats",
                        "status": "failed",
                        "message": f"HTTP {response.status}"
                    })
                
                # Test task processing with different priorities
                test_queries = [
                    ("আমার কোডে কি সমস্যা আছে?", "bengali_nlp", "high"),
                    ("Create a React component", "code_generation", "normal"),
                    ("কোড review করো", "bengali_nlp", "low")
                ]
                
                for query, expected_agent, priority in test_queries:
                    payload = {
                        "model": "gpt-3.5-turbo",
                        "messages": [{"role": "user", "content": query}],
                        "max_tokens": 100
                    }
                    
                    start_time = time.time()
                    response = await session.post(
                        f"{self.gateway_url}/v1/chat/completions",
                        json=payload,
                        headers={"Authorization": "Bearer test-token"}
                    )
                    response_time = time.time() - start_time
                    
                    if response.status == 200:
                        result = await response.json()
                        print(f"✅ Task processed: {query[:30]}... ({response_time:.2f}s)")
                        self.test_results["task_queue_tests"].append({
                            "test": f"task_processing_{priority}",
                            "status": "passed",
                            "response_time": response_time,
                            "query": query,
                            "agent": result.get("meta", {}).get("routed_to", "unknown")
                        })
                    else:
                        print(f"❌ Task processing failed: {response.status}")
                        self.test_results["task_queue_tests"].append({
                            "test": f"task_processing_{priority}",
                            "status": "failed",
                            "message": f"HTTP {response.status}"
                        })
                
        except Exception as e:
            print(f"❌ Task queue test error: {str(e)}")
            self.test_results["task_queue_tests"].append({
                "test": "task_queue",
                "status": "error",
                "message": str(e)
            })
    
    async def test_connection_pool_monitoring(self):
        """Test connection pool monitoring"""
        print("\n🔍 Testing Connection Pool Monitoring...")
        print("-" * 40)
        
        try:
            async with aiohttp.ClientSession() as session:
                # Test connection pool stats
                response = await session.get(f"{self.gateway_url}/monitoring/connection-pool")
                if response.status == 200:
                    stats = await response.json()
                    print(f"✅ Connection Pool Stats: {stats['connection_pool']['total_connections']} connections")
                    self.test_results["connection_pool_tests"].append({
                        "test": "connection_pool_stats",
                        "status": "passed",
                        "stats": stats
                    })
                else:
                    print(f"❌ Connection pool stats failed: {response.status}")
                    self.test_results["connection_pool_tests"].append({
                        "test": "connection_pool_stats",
                        "status": "failed",
                        "message": f"HTTP {response.status}"
                    })
                
                # Test performance report
                response = await session.get(f"{self.gateway_url}/monitoring/performance")
                if response.status == 200:
                    report = await response.json()
                    print(f"📊 Performance Report: {report['overall_metrics']['success_rate']} success rate")
                    self.test_results["connection_pool_tests"].append({
                        "test": "performance_report",
                        "status": "passed",
                        "report": report
                    })
                else:
                    print(f"❌ Performance report failed: {response.status}")
                    self.test_results["connection_pool_tests"].append({
                        "test": "performance_report",
                        "status": "failed",
                        "message": f"HTTP {response.status}"
                    })
                
                # Test health status
                response = await session.get(f"{self.gateway_url}/monitoring/health")
                if response.status == 200:
                    health = await response.json()
                    print(f"🏥 Health Status: {health['status']} ({health['health_score']}/100)")
                    self.test_results["connection_pool_tests"].append({
                        "test": "health_status",
                        "status": "passed",
                        "health": health
                    })
                else:
                    print(f"❌ Health status failed: {response.status}")
                    self.test_results["connection_pool_tests"].append({
                        "test": "health_status",
                        "status": "failed",
                        "message": f"HTTP {response.status}"
                    })
                
        except Exception as e:
            print(f"❌ Connection pool test error: {str(e)}")
            self.test_results["connection_pool_tests"].append({
                "test": "connection_pool",
                "status": "error",
                "message": str(e)
            })
    
    async def test_performance(self):
        """Test overall performance"""
        print("\n⚡ Testing Performance...")
        print("-" * 40)
        
        try:
            # Test concurrent requests
            async with aiohttp.ClientSession() as session:
                concurrent_requests = 10
                test_queries = [
                    "আমার কোডে কি সমস্যা আছে?",
                    "Create a React component",
                    "কোড review করো",
                    "Write a Python function",
                    "বাংলা comment যোগ করো",
                    "Generate API documentation",
                    "Test this function",
                    "Deploy to production",
                    "Fix this bug",
                    "Optimize performance"
                ]
                
                print(f"🚀 Testing {concurrent_requests} concurrent requests...")
                
                start_time = time.time()
                tasks = []
                
                for i in range(concurrent_requests):
                    query = test_queries[i % len(test_queries)]
                    payload = {
                        "model": "gpt-3.5-turbo",
                        "messages": [{"role": "user", "content": query}],
                        "max_tokens": 50
                    }
                    
                    task = session.post(
                        f"{self.gateway_url}/v1/chat/completions",
                        json=payload,
                        headers={"Authorization": "Bearer test-token"}
                    )
                    tasks.append(task)
                
                # Wait for all requests to complete
                responses = await asyncio.gather(*tasks, return_exceptions=True)
                total_time = time.time() - start_time
                
                # Analyze results
                successful_requests = sum(1 for r in responses if not isinstance(r, Exception) and r.status == 200)
                failed_requests = len(responses) - successful_requests
                
                print(f"✅ Performance Test Results:")
                print(f"   Total Requests: {len(responses)}")
                print(f"   Successful: {successful_requests}")
                print(f"   Failed: {failed_requests}")
                print(f"   Total Time: {total_time:.2f}s")
                print(f"   Requests/Second: {len(responses) / total_time:.2f}")
                print(f"   Success Rate: {successful_requests / len(responses) * 100:.1f}%")
                
                self.test_results["performance_tests"].append({
                    "test": "concurrent_requests",
                    "status": "passed" if successful_requests > len(responses) * 0.8 else "failed",
                    "total_requests": len(responses),
                    "successful_requests": successful_requests,
                    "failed_requests": failed_requests,
                    "total_time": total_time,
                    "requests_per_second": len(responses) / total_time,
                    "success_rate": successful_requests / len(responses) * 100
                })
                
        except Exception as e:
            print(f"❌ Performance test error: {str(e)}")
            self.test_results["performance_tests"].append({
                "test": "performance",
                "status": "error",
                "message": str(e)
            })
    
    def generate_final_report(self):
        """Generate final test report"""
        print("\n📊 Final Test Report")
        print("=" * 60)
        
        # Calculate overall score
        total_tests = 0
        passed_tests = 0
        
        for category, tests in self.test_results.items():
            if category == "overall_score":
                continue
            
            for test in tests:
                total_tests += 1
                if test["status"] == "passed":
                    passed_tests += 1
        
        overall_score = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        self.test_results["overall_score"] = overall_score
        
        # Display results by category
        categories = {
            "cache_tests": "🔥 Cache Warmup System",
            "task_queue_tests": "📋 Task Queue System", 
            "connection_pool_tests": "🔍 Connection Pool Monitoring",
            "performance_tests": "⚡ Performance Tests"
        }
        
        for category, title in categories.items():
            tests = self.test_results[category]
            passed = sum(1 for t in tests if t["status"] == "passed")
            total = len(tests)
            
            print(f"\n{title}:")
            print(f"   Tests: {passed}/{total} passed ({passed/total*100:.1f}%)")
            
            for test in tests:
                status_icon = "✅" if test["status"] == "passed" else "❌" if test["status"] == "failed" else "⚠️"
                print(f"   {status_icon} {test['test']}: {test['status']}")
        
        # Overall score
        print(f"\n🎯 Overall Score: {overall_score:.1f}/100")
        
        if overall_score >= 90:
            print("🏆 EXCELLENT: All optimization systems working perfectly!")
        elif overall_score >= 70:
            print("✅ GOOD: Most optimization systems working well")
        elif overall_score >= 50:
            print("⚠️ FAIR: Some optimization systems need attention")
        else:
            print("❌ POOR: Multiple optimization systems need fixing")
        
        # Save detailed report
        with open("optimization_test_report.json", "w") as f:
            json.dump(self.test_results, f, indent=2, default=str)
        
        print(f"\n📄 Detailed report saved to: optimization_test_report.json")

async def main():
    """Main test function"""
    tester = OptimizationTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
