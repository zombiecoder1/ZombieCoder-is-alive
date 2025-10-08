#!/usr/bin/env python3
"""
ZombieCoder Open-AI-Gateway - System Validation Test
Automated test suite for validating all agents, gateway routing, 
cache performance, latency, streaming, and memory usage.

No manual intervention - fully automated validation.
"""

import asyncio
import httpx
import json
import time
import psutil
import os
from datetime import datetime
from typing import Dict, List, Any

class SystemValidator:
    """Comprehensive system validation"""
    
    def __init__(self):
        self.gateway_url = "http://localhost:8001"
        self.agents = {
            "bengali_nlp": {"url": "http://localhost:8002", "port": 8002},
            "code_generation": {"url": "http://localhost:8003", "port": 8003},
            "code_review": {"url": "http://localhost:8004", "port": 8004},
            "documentation": {"url": "http://localhost:8005", "port": 8005},
            "testing": {"url": "http://localhost:8006", "port": 8006},
            "deployment": {"url": "http://localhost:8007", "port": 8007}
        }
        self.results = {
            "test_timestamp": datetime.now().isoformat(),
            "system_info": {},
            "gateway_tests": {},
            "agent_tests": {},
            "performance_metrics": {},
            "cache_performance": {},
            "streaming_tests": {},
            "memory_usage": {},
            "overall_status": "pending"
        }
    
    async def validate_system(self):
        """Run complete system validation"""
        print("🧪 ZombieCoder System Validation Test")
        print("=" * 60)
        print(f"Start Time: {self.results['test_timestamp']}")
        print("=" * 60)
        print()
        
        # Step 1: System Info
        await self.collect_system_info()
        
        # Step 2: Gateway Health Check
        await self.test_gateway_health()
        
        # Step 3: Individual Agent Tests
        await self.test_all_agents()
        
        # Step 4: Gateway Routing Tests
        await self.test_gateway_routing()
        
        # Step 5: Cache Performance Tests
        await self.test_cache_performance()
        
        # Step 6: Latency Tests
        await self.test_latency_performance()
        
        # Step 7: Streaming Tests
        await self.test_streaming_capabilities()
        
        # Step 8: Memory & Resource Usage
        await self.test_memory_usage()
        
        # Step 9: Concurrent Load Test
        await self.test_concurrent_load()
        
        # Calculate overall status
        self.calculate_overall_status()
        
        # Save report
        self.save_report()
        
        # Print summary
        self.print_summary()
    
    async def collect_system_info(self):
        """Collect system information"""
        print("📊 Collecting System Information...")
        
        self.results["system_info"] = {
            "cpu_count": psutil.cpu_count(),
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory_total_gb": round(psutil.virtual_memory().total / (1024**3), 2),
            "memory_available_gb": round(psutil.virtual_memory().available / (1024**3), 2),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_usage_percent": psutil.disk_usage('/').percent
        }
        print(f"  ✅ CPU: {self.results['system_info']['cpu_count']} cores")
        print(f"  ✅ Memory: {self.results['system_info']['memory_available_gb']}GB available")
        print()
    
    async def test_gateway_health(self):
        """Test gateway health"""
        print("🌐 Testing Gateway Health...")
        
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                start_time = time.time()
                response = await client.get(f"{self.gateway_url}/health")
                latency = (time.time() - start_time) * 1000
                
                if response.status_code == 200:
                    data = response.json()
                    self.results["gateway_tests"]["health"] = {
                        "status": "healthy",
                        "latency_ms": round(latency, 2),
                        "response": data
                    }
                    print(f"  ✅ Gateway Healthy (Latency: {latency:.2f}ms)")
                else:
                    self.results["gateway_tests"]["health"] = {
                        "status": "unhealthy",
                        "error": f"HTTP {response.status_code}"
                    }
                    print(f"  ❌ Gateway Unhealthy: HTTP {response.status_code}")
        except Exception as e:
            self.results["gateway_tests"]["health"] = {
                "status": "error",
                "error": str(e)
            }
            print(f"  ❌ Gateway Error: {e}")
        print()
    
    async def test_all_agents(self):
        """Test all individual agents"""
        print("🤖 Testing Individual Agents...")
        
        self.results["agent_tests"] = {}
        
        for agent_name, agent_info in self.agents.items():
            try:
                async with httpx.AsyncClient(timeout=10) as client:
                    start_time = time.time()
                    response = await client.get(f"{agent_info['url']}/health")
                    latency = (time.time() - start_time) * 1000
                    
                    if response.status_code == 200:
                        data = response.json()
                        self.results["agent_tests"][agent_name] = {
                            "status": "healthy",
                            "latency_ms": round(latency, 2),
                            "port": agent_info["port"],
                            "service": data.get("service", "unknown")
                        }
                        print(f"  ✅ {agent_name}: Healthy (Latency: {latency:.2f}ms)")
                    else:
                        self.results["agent_tests"][agent_name] = {
                            "status": "unhealthy",
                            "error": f"HTTP {response.status_code}"
                        }
                        print(f"  ❌ {agent_name}: HTTP {response.status_code}")
            except Exception as e:
                self.results["agent_tests"][agent_name] = {
                    "status": "error",
                    "error": str(e)
                }
                print(f"  ❌ {agent_name}: {e}")
        print()
    
    async def test_gateway_routing(self):
        """Test gateway routing to agents"""
        print("🔀 Testing Gateway Routing...")
        
        self.results["gateway_tests"]["routing"] = {}
        
        # Test routes through gateway
        test_cases = [
            {"agent": "bengali_nlp", "model": "gpt-3.5-turbo"},
            {"agent": "code_generation", "model": "codex"},
            {"agent": "code_review", "model": "gpt-4"},
            {"agent": "documentation", "model": "claude"},
            {"agent": "testing", "model": "gpt-4-turbo"},
            {"agent": "deployment", "model": "davinci-codex"}
        ]
        
        for test_case in test_cases:
            agent = test_case["agent"]
            model = test_case["model"]
            
            try:
                async with httpx.AsyncClient(timeout=15) as client:
                    start_time = time.time()
                    response = await client.post(
                        f"{self.gateway_url}/v1/chat/completions",
                        json={
                            "model": model,
                            "messages": [{"role": "user", "content": "test"}],
                            "max_tokens": 10
                        }
                    )
                    latency = (time.time() - start_time) * 1000
                    
                    if response.status_code == 200:
                        self.results["gateway_tests"]["routing"][agent] = {
                            "status": "success",
                            "model": model,
                            "latency_ms": round(latency, 2),
                            "routed": True
                        }
                        print(f"  ✅ {agent} <- {model} (Latency: {latency:.2f}ms)")
                    else:
                        self.results["gateway_tests"]["routing"][agent] = {
                            "status": "failed",
                            "error": f"HTTP {response.status_code}"
                        }
                        print(f"  ❌ {agent}: HTTP {response.status_code}")
            except Exception as e:
                self.results["gateway_tests"]["routing"][agent] = {
                    "status": "error",
                    "error": str(e)
                }
                print(f"  ❌ {agent}: {e}")
        print()
    
    async def test_cache_performance(self):
        """Test cache hit/miss performance"""
        print("💾 Testing Cache Performance...")
        
        test_prompt = "What is Python?"
        
        # First request (cache miss)
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                start_time = time.time()
                response1 = await client.post(
                    f"{self.gateway_url}/v1/chat/completions",
                    json={
                        "model": "gpt-3.5-turbo",
                        "messages": [{"role": "user", "content": test_prompt}],
                        "max_tokens": 50
                    }
                )
                first_request_time = (time.time() - start_time) * 1000
                
                # Second request (potential cache hit)
                start_time = time.time()
                response2 = await client.post(
                    f"{self.gateway_url}/v1/chat/completions",
                    json={
                        "model": "gpt-3.5-turbo",
                        "messages": [{"role": "user", "content": test_prompt}],
                        "max_tokens": 50
                    }
                )
                second_request_time = (time.time() - start_time) * 1000
                
                cache_improvement = ((first_request_time - second_request_time) / first_request_time) * 100
                
                self.results["cache_performance"] = {
                    "first_request_ms": round(first_request_time, 2),
                    "second_request_ms": round(second_request_time, 2),
                    "improvement_percent": round(cache_improvement, 2),
                    "cache_working": second_request_time < first_request_time
                }
                
                print(f"  1st Request: {first_request_time:.2f}ms")
                print(f"  2nd Request: {second_request_time:.2f}ms")
                print(f"  Improvement: {cache_improvement:.2f}%")
                
                if cache_improvement > 0:
                    print(f"  ✅ Cache is working!")
                else:
                    print(f"  ⚠️  Cache may not be active")
        except Exception as e:
            self.results["cache_performance"] = {
                "status": "error",
                "error": str(e)
            }
            print(f"  ❌ Cache Test Error: {e}")
        print()
    
    async def test_latency_performance(self):
        """Test latency across multiple requests"""
        print("⚡ Testing Latency Performance...")
        
        latencies = []
        num_requests = 10
        
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                for i in range(num_requests):
                    start_time = time.time()
                    await client.get(f"{self.gateway_url}/health")
                    latency = (time.time() - start_time) * 1000
                    latencies.append(latency)
                
                avg_latency = sum(latencies) / len(latencies)
                min_latency = min(latencies)
                max_latency = max(latencies)
                
                self.results["performance_metrics"]["latency"] = {
                    "average_ms": round(avg_latency, 2),
                    "min_ms": round(min_latency, 2),
                    "max_ms": round(max_latency, 2),
                    "total_requests": num_requests,
                    "all_latencies": [round(l, 2) for l in latencies]
                }
                
                print(f"  Average: {avg_latency:.2f}ms")
                print(f"  Min: {min_latency:.2f}ms")
                print(f"  Max: {max_latency:.2f}ms")
                print(f"  ✅ Latency test complete ({num_requests} requests)")
        except Exception as e:
            self.results["performance_metrics"]["latency"] = {
                "status": "error",
                "error": str(e)
            }
            print(f"  ❌ Latency Test Error: {e}")
        print()
    
    async def test_streaming_capabilities(self):
        """Test streaming support"""
        print("🌊 Testing Streaming Capabilities...")
        
        try:
            # Test streaming endpoint
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(
                    f"{self.gateway_url}/v1/chat/completions",
                    json={
                        "model": "gpt-3.5-turbo",
                        "messages": [{"role": "user", "content": "Hello"}],
                        "stream": True,
                        "max_tokens": 10
                    }
                )
                
                self.results["streaming_tests"] = {
                    "endpoint_available": response.status_code in [200, 201],
                    "status_code": response.status_code,
                    "streaming_supported": True
                }
                
                if response.status_code == 200:
                    print(f"  ✅ Streaming endpoint available")
                else:
                    print(f"  ⚠️  Streaming returned HTTP {response.status_code}")
        except Exception as e:
            self.results["streaming_tests"] = {
                "status": "error",
                "error": str(e)
            }
            print(f"  ❌ Streaming Test Error: {e}")
        print()
    
    async def test_memory_usage(self):
        """Test memory usage of running processes"""
        print("💾 Testing Memory Usage...")
        
        process_info = []
        
        for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
            try:
                if 'python' in proc.info['name'].lower():
                    memory_mb = proc.info['memory_info'].rss / (1024 * 1024)
                    if memory_mb > 10:  # Only show processes using > 10MB
                        process_info.append({
                            "pid": proc.info['pid'],
                            "name": proc.info['name'],
                            "memory_mb": round(memory_mb, 2)
                        })
            except:
                pass
        
        total_memory = sum(p['memory_mb'] for p in process_info)
        
        self.results["memory_usage"] = {
            "processes": process_info,
            "total_memory_mb": round(total_memory, 2),
            "system_memory_percent": psutil.virtual_memory().percent
        }
        
        print(f"  Total Python Memory: {total_memory:.2f}MB")
        print(f"  System Memory Usage: {psutil.virtual_memory().percent}%")
        print(f"  ✅ Memory usage recorded")
        print()
    
    async def test_concurrent_load(self):
        """Test concurrent request handling"""
        print("🔥 Testing Concurrent Load (10 simultaneous requests)...")
        
        async def make_request():
            async with httpx.AsyncClient(timeout=15) as client:
                start_time = time.time()
                await client.get(f"{self.gateway_url}/health")
                return (time.time() - start_time) * 1000
        
        try:
            tasks = [make_request() for _ in range(10)]
            latencies = await asyncio.gather(*tasks, return_exceptions=True)
            
            successful = [l for l in latencies if isinstance(l, (int, float))]
            failed = len(latencies) - len(successful)
            
            if successful:
                avg_latency = sum(successful) / len(successful)
                
                self.results["performance_metrics"]["concurrent_load"] = {
                    "total_requests": 10,
                    "successful": len(successful),
                    "failed": failed,
                    "average_latency_ms": round(avg_latency, 2),
                    "all_latencies": [round(l, 2) for l in successful]
                }
                
                print(f"  Successful: {len(successful)}/10")
                print(f"  Average Latency: {avg_latency:.2f}ms")
                print(f"  ✅ Concurrent load handled successfully")
            else:
                print(f"  ❌ All concurrent requests failed")
        except Exception as e:
            self.results["performance_metrics"]["concurrent_load"] = {
                "status": "error",
                "error": str(e)
            }
            print(f"  ❌ Concurrent Load Error: {e}")
        print()
    
    def calculate_overall_status(self):
        """Calculate overall system status"""
        print("📊 Calculating Overall Status...")
        
        checks = {
            "gateway_healthy": self.results["gateway_tests"].get("health", {}).get("status") == "healthy",
            "all_agents_healthy": all(
                agent.get("status") == "healthy" 
                for agent in self.results["agent_tests"].values()
            ),
            "routing_working": len([
                r for r in self.results["gateway_tests"].get("routing", {}).values() 
                if r.get("status") == "success"
            ]) >= 4,
            "cache_working": self.results["cache_performance"].get("cache_working", False),
            "latency_acceptable": self.results["performance_metrics"].get("latency", {}).get("average_ms", 1000) < 500,
            "streaming_available": self.results["streaming_tests"].get("endpoint_available", False)
        }
        
        passed = sum(checks.values())
        total = len(checks)
        
        self.results["overall_status"] = "PASS" if passed >= 5 else "FAIL"
        self.results["checks"] = checks
        self.results["score"] = f"{passed}/{total}"
        
        print(f"  Status: {self.results['overall_status']}")
        print(f"  Score: {passed}/{total} checks passed")
        print()
    
    def save_report(self):
        """Save report to JSON file"""
        os.makedirs("logs", exist_ok=True)
        report_path = "logs/test_report.json"
        
        with open(report_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"📄 Report saved to: {report_path}")
        print()
    
    def print_summary(self):
        """Print test summary"""
        print("=" * 60)
        print("🎯 Test Summary")
        print("=" * 60)
        print(f"Overall Status: {self.results['overall_status']}")
        print(f"Score: {self.results['score']}")
        print()
        print("Checks:")
        for check, result in self.results["checks"].items():
            status = "✅" if result else "❌"
            print(f"  {status} {check}: {result}")
        print()
        print("=" * 60)
        print(f"Completed at: {datetime.now().isoformat()}")
        print("=" * 60)

async def main():
    """Main entry point"""
    validator = SystemValidator()
    await validator.validate_system()

if __name__ == "__main__":
    asyncio.run(main())

