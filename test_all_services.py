#!/usr/bin/env python3
"""
Complete System Test - All Services Verification
Tests all services, agents, and authentic responses
"""

import asyncio
import httpx
import json
import time
from datetime import datetime
from typing import Dict, List, Any

GATEWAY_URL = "http://localhost:8001"
API_KEY = "sk-sahon-personal-2024"

test_results = {
    "timestamp": datetime.now().isoformat(),
    "tests": [],
    "summary": {}
}

async def test_service_health(service_name: str, url: str) -> Dict[str, Any]:
    """Test service health endpoint"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            start = time.time()
            response = await client.get(url)
            latency = (time.time() - start) * 1000
            
            return {
                "service": service_name,
                "url": url,
                "status": "healthy" if response.status_code == 200 else "unhealthy",
                "status_code": response.status_code,
                "latency_ms": round(latency, 2),
                "success": response.status_code == 200
            }
    except Exception as e:
        return {
            "service": service_name,
            "url": url,
            "status": "unreachable",
            "error": str(e),
            "success": False
        }

async def test_agent_response(agent_name: str, model: str, test_message: str) -> Dict[str, Any]:
    """Test agent with real API call"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            start = time.time()
            response = await client.post(
                f"{GATEWAY_URL}/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": test_message}],
                    "stream": False,
                    "temperature": 0.7,
                    "max_tokens": 200
                }
            )
            latency = (time.time() - start) * 1000
            
            if response.status_code == 200:
                data = response.json()
                reply = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                routed_to = data.get("meta", {}).get("routed_to", "unknown")
                
                return {
                    "agent": agent_name,
                    "model": model,
                    "status": "success",
                    "latency_ms": round(latency, 2),
                    "response_length": len(reply),
                    "routed_to": routed_to,
                    "response_preview": reply[:100] + "..." if len(reply) > 100 else reply,
                    "success": True,
                    "is_authentic": not reply.startswith("দুঃখিত") and not "unavailable" in reply.lower()
                }
            else:
                return {
                    "agent": agent_name,
                    "model": model,
                    "status": "error",
                    "status_code": response.status_code,
                    "error": response.text[:200],
                    "success": False
                }
    except Exception as e:
        return {
            "agent": agent_name,
            "model": model,
            "status": "error",
            "error": str(e),
            "success": False
        }

async def run_all_tests():
    """Run all system tests"""
    print("🧪 Starting Complete System Test...")
    print("=" * 60)
    
    # Test 1: Service Health Checks
    print("\n1️⃣ Testing Service Health...")
    services = [
        ("Gateway", f"{GATEWAY_URL}/health"),
        ("Ollama Service", "http://localhost:5252/health"),
        ("Bengali NLP", "http://localhost:8002/health"),
        ("Code Generation", "http://localhost:8003/health"),
        ("Code Review", "http://localhost:8004/health"),
        ("Documentation", "http://localhost:8005/health"),
        ("Testing Agent", "http://localhost:8006/health"),
        ("Deployment", "http://localhost:8007/health"),
        ("Orchestrator", "http://localhost:8100/health")
    ]
    
    health_results = []
    for name, url in services:
        result = await test_service_health(name, url)
        health_results.append(result)
        status_icon = "✅" if result["success"] else "❌"
        print(f"   {status_icon} {name}: {result.get('status', 'unknown')} ({result.get('latency_ms', 0):.2f}ms)")
    
    test_results["tests"].append({
        "category": "Service Health",
        "results": health_results
    })
    
    # Test 2: Agent Responses (Authentic)
    print("\n2️⃣ Testing Agent Responses (Authentic)...")
    agent_tests = [
        ("Bengali NLP", "gpt-3.5-turbo", "হ্যালো, তুমি কে?"),
        ("Code Generation", "codex", "Write a Python function to calculate factorial"),
        ("Code Review", "gpt-4", "Review this code: def add(a,b): return a+b"),
        ("Documentation", "claude-instant", "Generate documentation for a REST API"),
        ("Testing", "gpt-4-turbo", "Write unit tests for a login function"),
        ("Deployment", "davinci-codex", "Create a Dockerfile for a Python Flask app")
    ]
    
    agent_results = []
    for agent, model, message in agent_tests:
        print(f"   Testing {agent}...")
        result = await test_agent_response(agent, model, message)
        agent_results.append(result)
        status_icon = "✅" if result["success"] else "❌"
        auth_icon = "🎯" if result.get("is_authentic") else "⚠️"
        print(f"   {status_icon} {auth_icon} {agent}: {result.get('status', 'unknown')} ({result.get('latency_ms', 0):.2f}ms)")
    
    test_results["tests"].append({
        "category": "Agent Responses",
        "results": agent_results
    })
    
    # Test 3: Bengali Proficiency
    print("\n3️⃣ Testing Bengali Language Support...")
    bengali_result = await test_agent_response(
        "Bengali NLP",
        "gpt-3.5-turbo",
        "আমার নাম সোহন। তুমি কি বাংলায় কথা বলতে পারো?"
    )
    test_results["tests"].append({
        "category": "Bengali Proficiency",
        "results": [bengali_result]
    })
    print(f"   Bengali Test: {'✅' if bengali_result.get('is_authentic') else '❌'}")
    
    # Calculate Summary
    total_health_tests = len(health_results)
    passed_health = sum(1 for r in health_results if r["success"])
    
    total_agent_tests = len(agent_results)
    passed_agents = sum(1 for r in agent_results if r["success"])
    authentic_responses = sum(1 for r in agent_results if r.get("is_authentic", False))
    
    test_results["summary"] = {
        "total_tests": total_health_tests + total_agent_tests + 1,
        "passed": passed_health + passed_agents + (1 if bengali_result.get("success") else 0),
        "failed": (total_health_tests - passed_health) + (total_agent_tests - passed_agents) + (0 if bengali_result.get("success") else 1),
        "services_healthy": f"{passed_health}/{total_health_tests}",
        "agents_working": f"{passed_agents}/{total_agent_tests}",
        "authentic_responses": f"{authentic_responses}/{total_agent_tests}",
        "bengali_support": "✅" if bengali_result.get("is_authentic") else "❌"
    }
    
    return test_results

async def main():
    results = await run_all_tests()
    
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    print(f"Total Tests: {results['summary']['total_tests']}")
    print(f"Passed: {results['summary']['passed']}")
    print(f"Failed: {results['summary']['failed']}")
    print(f"Services Healthy: {results['summary']['services_healthy']}")
    print(f"Agents Working: {results['summary']['agents_working']}")
    print(f"Authentic Responses: {results['summary']['authentic_responses']}")
    print(f"Bengali Support: {results['summary']['bengali_support']}")
    
    # Save results
    with open("logs/test_results_complete.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n📄 Full results saved to: logs/test_results_complete.json")
    
    return results

if __name__ == "__main__":
    asyncio.run(main())

