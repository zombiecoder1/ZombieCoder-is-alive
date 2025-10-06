#!/usr/bin/env python3
"""
ZombieCoder Load Testing Script (Synchronous Version)
Tests server capacity with concurrent requests to all agents
"""

import requests
import json
import time
import statistics
import threading
from datetime import datetime
from typing import List, Dict, Any
import random
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configuration
GATEWAY_URL = "http://127.0.0.1:8001/v1/chat/completions"
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": "Bearer zombiecoder-gateway-token"
}

# Test questions for each agent
TEST_QUESTIONS = {
    "bengali_nlp": [
        "আমি একটি Python function লিখতে চাই যা দুটি সংখ্যা যোগ করে।",
        "বাংলায় একটি hello world program লিখুন।",
        "আমার জন্য একটি calculator function তৈরি করুন।",
        "বাংলায় একটি simple loop example দিন।",
        "আমি একটি database connection function চাই।",
        "বাংলায় একটি file reading function লিখুন।",
        "আমার জন্য একটি JSON parser function তৈরি করুন।",
        "বাংলায় একটি API call function লিখুন।"
    ],
    "code_generation": [
        "Create a React component for a todo list with add, edit, delete functionality",
        "Write a Python function to calculate fibonacci numbers",
        "Create a Node.js API endpoint for user registration",
        "Build a JavaScript function to validate email addresses",
        "Generate a Python class for handling file operations",
        "Create a React hook for managing form state",
        "Write a Python function to parse CSV files",
        "Build a JavaScript utility for date formatting"
    ],
    "code_review": [
        "Review this Python code for bugs: def calculate(a, b): return a + b",
        "Check this JavaScript function for security issues: function login(user, pass) { return true; }",
        "Analyze this code for performance improvements: for i in range(1000000): print(i)",
        "Review this SQL query for optimization: SELECT * FROM users WHERE name LIKE '%john%'",
        "Check this React component for best practices and potential issues",
        "Review this Python function for error handling: def divide(a, b): return a/b",
        "Analyze this JavaScript code for memory leaks",
        "Check this API endpoint for security vulnerabilities"
    ],
    "documentation": [
        "Generate API documentation for a user authentication system",
        "Create a README file for a Python web scraping project",
        "Write documentation for a REST API with CRUD operations",
        "Generate user guide for a mobile app with login and profile features",
        "Create technical documentation for a microservices architecture",
        "Write API documentation for a payment processing system",
        "Generate developer guide for a React component library",
        "Create deployment documentation for a Docker application"
    ],
    "testing": [
        "Write unit tests for a function that validates email addresses",
        "Create integration tests for a user registration API",
        "Generate test cases for a calculator application",
        "Write performance tests for a database query function",
        "Create mock tests for an external API integration",
        "Write unit tests for a password hashing function",
        "Generate test cases for a file upload feature",
        "Create integration tests for a user authentication flow"
    ],
    "deployment": [
        "Create a Docker deployment configuration for a Node.js application",
        "Generate Kubernetes manifests for a microservices application",
        "Create CI/CD pipeline configuration for a Python project",
        "Generate AWS deployment scripts for a web application",
        "Create Docker Compose setup for a full-stack application",
        "Generate Azure deployment configuration for a .NET application",
        "Create Kubernetes deployment for a microservices architecture",
        "Generate GitHub Actions workflow for automated testing and deployment"
    ]
}

class LoadTestResult:
    def __init__(self):
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        self.response_times = []
        self.errors = []
        self.agent_results = {}
        self.start_time = None
        self.end_time = None
        self.lock = threading.Lock()

    def add_result(self, success: bool, response_time: float, agent: str = None, confidence: float = 0, error: str = None):
        with self.lock:
            self.total_requests += 1
            if success:
                self.successful_requests += 1
                self.response_times.append(response_time)
                
                if agent:
                    if agent not in self.agent_results:
                        self.agent_results[agent] = {
                            "total": 0,
                            "successful": 0,
                            "failed": 0,
                            "response_times": [],
                            "confidences": []
                        }
                    
                    self.agent_results[agent]["total"] += 1
                    self.agent_results[agent]["successful"] += 1
                    self.agent_results[agent]["response_times"].append(response_time)
                    self.agent_results[agent]["confidences"].append(confidence)
            else:
                self.failed_requests += 1
                if error:
                    self.errors.append(error)

def make_request(model: str, question: str, agent_name: str) -> Dict[str, Any]:
    """Make a single request to the gateway"""
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ],
        "max_tokens": 100
    }
    
    start_time = time.time()
    try:
        response = requests.post(GATEWAY_URL, json=payload, headers=HEADERS, timeout=30)
        end_time = time.time()
        response_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "response_time": response_time,
                "agent": data.get("meta", {}).get("routed_to", "unknown"),
                "confidence": data.get("meta", {}).get("confidence", 0),
                "question": question[:50] + "..." if len(question) > 50 else question,
                "response_preview": data.get("choices", [{}])[0].get("message", {}).get("content", "")[:100]
            }
        else:
            return {
                "success": False,
                "response_time": response_time,
                "error": f"HTTP {response.status_code}",
                "question": question[:50] + "..." if len(question) > 50 else question
            }
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "response_time": 30000,  # 30 second timeout
            "error": "Timeout",
            "question": question[:50] + "..." if len(question) > 50 else question
        }
    except Exception as e:
        return {
            "success": False,
            "response_time": 0,
            "error": str(e),
            "question": question[:50] + "..." if len(question) > 50 else question
        }

def get_model_for_agent(agent_name: str) -> str:
    """Get appropriate model for agent"""
    model_mapping = {
        "bengali_nlp": "gpt-3.5-turbo",
        "code_generation": "codex",
        "code_review": "gpt-4",
        "documentation": "claude",
        "testing": "gpt-4-turbo",
        "deployment": "davinci-codex"
    }
    return model_mapping.get(agent_name, "gpt-3.5-turbo")

def run_load_test(concurrent_requests: int = 10, requests_per_agent: int = 5) -> LoadTestResult:
    """Run load test with specified concurrent requests"""
    result = LoadTestResult()
    result.start_time = time.time()
    
    print(f"🚀 Starting Load Test...")
    print(f"📊 Concurrent Requests: {concurrent_requests}")
    print(f"📋 Requests per Agent: {requests_per_agent}")
    print(f"📈 Total Requests: {concurrent_requests * requests_per_agent * len(TEST_QUESTIONS)}")
    
    # Prepare all requests
    all_requests = []
    for agent_name, questions in TEST_QUESTIONS.items():
        for i in range(requests_per_agent):
            question = random.choice(questions)
            model = get_model_for_agent(agent_name)
            all_requests.append((model, question, agent_name))
    
    # Shuffle requests for realistic load distribution
    random.shuffle(all_requests)
    
    # Execute requests with ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=concurrent_requests) as executor:
        # Submit all tasks
        future_to_request = {
            executor.submit(make_request, model, question, agent_name): (model, question, agent_name)
            for model, question, agent_name in all_requests
        }
        
        # Process completed tasks
        for future in as_completed(future_to_request):
            try:
                response = future.result()
                if response["success"]:
                    result.add_result(
                        success=True,
                        response_time=response["response_time"],
                        agent=response["agent"],
                        confidence=response["confidence"]
                    )
                else:
                    result.add_result(
                        success=False,
                        response_time=response["response_time"],
                        error=response["error"]
                    )
            except Exception as e:
                result.add_result(success=False, response_time=0, error=str(e))
    
    result.end_time = time.time()
    return result

def print_results(result: LoadTestResult):
    """Print detailed test results"""
    duration = result.end_time - result.start_time
    
    print(f"\n{'='*80}")
    print(f"📊 LOAD TEST RESULTS")
    print(f"{'='*80}")
    
    print(f"⏱️  Test Duration: {duration:.2f} seconds")
    print(f"📈 Total Requests: {result.total_requests}")
    print(f"✅ Successful: {result.successful_requests}")
    print(f"❌ Failed: {result.failed_requests}")
    print(f"📊 Success Rate: {(result.successful_requests/result.total_requests)*100:.1f}%")
    
    if result.response_times:
        print(f"\n⏱️  RESPONSE TIME STATISTICS:")
        print(f"   Average: {statistics.mean(result.response_times):.2f}ms")
        print(f"   Median: {statistics.median(result.response_times):.2f}ms")
        print(f"   Min: {min(result.response_times):.2f}ms")
        print(f"   Max: {max(result.response_times):.2f}ms")
        if len(result.response_times) > 1:
            print(f"   Std Dev: {statistics.stdev(result.response_times):.2f}ms")
        
        # Percentiles
        sorted_times = sorted(result.response_times)
        p95 = sorted_times[int(len(sorted_times) * 0.95)]
        p99 = sorted_times[int(len(sorted_times) * 0.99)]
        print(f"   95th Percentile: {p95:.2f}ms")
        print(f"   99th Percentile: {p99:.2f}ms")
    
    print(f"\n🤖 AGENT PERFORMANCE:")
    for agent, stats in result.agent_results.items():
        success_rate = (stats["successful"] / stats["total"]) * 100
        avg_response_time = statistics.mean(stats["response_times"]) if stats["response_times"] else 0
        avg_confidence = statistics.mean(stats["confidences"]) if stats["confidences"] else 0
        
        print(f"   {agent}:")
        print(f"     Requests: {stats['total']}")
        print(f"     Success Rate: {success_rate:.1f}%")
        print(f"     Avg Response Time: {avg_response_time:.2f}ms")
        print(f"     Avg Confidence: {avg_confidence:.3f}")
    
    if result.errors:
        print(f"\n❌ ERRORS ({len(result.errors)}):")
        error_counts = {}
        for error in result.errors:
            error_counts[error] = error_counts.get(error, 0) + 1
        
        for error, count in error_counts.items():
            print(f"   {error}: {count} times")
    
    # Performance assessment
    print(f"\n🎯 PERFORMANCE ASSESSMENT:")
    if result.successful_requests / result.total_requests >= 0.95:
        print("   ✅ EXCELLENT - System handling load very well")
    elif result.successful_requests / result.total_requests >= 0.90:
        print("   ✅ GOOD - System handling load well")
    elif result.successful_requests / result.total_requests >= 0.80:
        print("   ⚠️  FAIR - System handling load but some issues")
    else:
        print("   ❌ POOR - System struggling with load")
    
    avg_response_time = statistics.mean(result.response_times) if result.response_times else 0
    if avg_response_time < 500:
        print("   ✅ EXCELLENT - Response times are very fast")
    elif avg_response_time < 1000:
        print("   ✅ GOOD - Response times are acceptable")
    elif avg_response_time < 2000:
        print("   ⚠️  FAIR - Response times are slow")
    else:
        print("   ❌ POOR - Response times are too slow")

def run_progressive_load_test():
    """Run progressive load test with increasing concurrent requests"""
    print("🚀 Starting Progressive Load Test...")
    print("This will test system capacity with increasing load")
    
    test_scenarios = [
        {"concurrent": 5, "requests_per_agent": 3, "name": "Light Load"},
        {"concurrent": 10, "requests_per_agent": 5, "name": "Medium Load"},
        {"concurrent": 20, "requests_per_agent": 8, "name": "Heavy Load"},
        {"concurrent": 30, "requests_per_agent": 10, "name": "Very Heavy Load"},
        {"concurrent": 50, "requests_per_agent": 15, "name": "Extreme Load"}
    ]
    
    results = []
    
    for scenario in test_scenarios:
        print(f"\n{'='*60}")
        print(f"🧪 Testing: {scenario['name']}")
        print(f"   Concurrent: {scenario['concurrent']}")
        print(f"   Requests per Agent: {scenario['requests_per_agent']}")
        print(f"{'='*60}")
        
        result = run_load_test(
            concurrent_requests=scenario["concurrent"],
            requests_per_agent=scenario["requests_per_agent"]
        )
        
        results.append({
            "scenario": scenario["name"],
            "concurrent": scenario["concurrent"],
            "success_rate": (result.successful_requests / result.total_requests) * 100,
            "avg_response_time": statistics.mean(result.response_times) if result.response_times else 0,
            "total_requests": result.total_requests,
            "duration": result.end_time - result.start_time
        })
        
        print_results(result)
        
        # Wait between tests
        print(f"\n⏳ Waiting 5 seconds before next test...")
        time.sleep(5)
    
    # Summary
    print(f"\n{'='*80}")
    print(f"📊 PROGRESSIVE LOAD TEST SUMMARY")
    print(f"{'='*80}")
    
    for result in results:
        print(f"{result['scenario']:15} | "
              f"Concurrent: {result['concurrent']:2} | "
              f"Success: {result['success_rate']:5.1f}% | "
              f"Avg Time: {result['avg_response_time']:6.1f}ms | "
              f"Total: {result['total_requests']:3} | "
              f"Duration: {result['duration']:5.1f}s")

def main():
    """Main function"""
    print("🧠 ZombieCoder Load Testing Suite (Synchronous)")
    print(f"📅 Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Target: {GATEWAY_URL}")
    
    # Check if gateway is available
    try:
        response = requests.get("http://127.0.0.1:8001/health", timeout=5)
        if response.status_code == 200:
            print("✅ Gateway is healthy and ready for testing")
        else:
            print("❌ Gateway health check failed")
            return
    except Exception as e:
        print(f"❌ Cannot connect to gateway: {e}")
        return
    
    # Run progressive load test
    run_progressive_load_test()
    
    print(f"\n🎉 Load testing completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
