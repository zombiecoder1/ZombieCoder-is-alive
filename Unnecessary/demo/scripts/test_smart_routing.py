#!/usr/bin/env python3
"""
🧠 ZombieCoder Smart Routing Test Suite
Tests all agents individually with specific queries
"""

import json
import time
import requests
from datetime import datetime

# Agent endpoints
AGENTS = {
    "gateway": {
        "url": "http://127.0.0.1:8001/v1/chat/completions",
        "port": 8001,
        "type": "core"
    },
    "dashboard": {
        "url": "http://127.0.0.1:8200/monitor/chat",
        "port": 8200,
        "type": "core"
    },
    "bengali_nlp": {
        "url": "http://127.0.0.1:8002/process",
        "port": 8002,
        "type": "agent"
    },
}

# Test questions for each agent
QUESTIONS = {
    "gateway": "What is Python?",
    "dashboard": "আমি কে?",
    "bengali_nlp": "বাংলা বাক্যটি ইংরেজিতে অনুবাদ করো: আমি তোমাকে ভালোবাসি।",
}

# API Key
API_KEY = "sk-sahon-personal-2024"

def test_gateway(question):
    """Test gateway with OpenAI-compatible endpoint"""
    url = "http://127.0.0.1:8001/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": question}],
        "max_tokens": 100
    }
    
    start = time.time()
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=30)
        latency = round((time.time() - start) * 1000, 2)
        
        if r.status_code == 200:
            data = r.json()
            response = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            agent_used = data.get("meta", {}).get("routed_to", "unknown")
            
            return {
                "agent": "gateway",
                "url": url,
                "question": question,
                "status_code": r.status_code,
                "status": "success",
                "latency_ms": latency,
                "routed_to": agent_used,
                "response": response,
                "response_length": len(response),
                "model": data.get("model", "unknown")
            }
        else:
            return {
                "agent": "gateway",
                "url": url,
                "question": question,
                "status_code": r.status_code,
                "status": "error",
                "latency_ms": latency,
                "error": r.text[:200]
            }
    except Exception as e:
        return {
            "agent": "gateway",
            "url": url,
            "question": question,
            "status": "exception",
            "error": str(e)
        }

def test_dashboard(question):
    """Test dashboard chat endpoint"""
    url = "http://127.0.0.1:8200/monitor/chat"
    headers = {"Content-Type": "application/json"}
    payload = {"content": question}
    
    start = time.time()
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=30)
        latency = round((time.time() - start) * 1000, 2)
        
        if r.status_code == 200:
            data = r.json()
            return {
                "agent": "dashboard",
                "url": url,
                "question": question,
                "status_code": r.status_code,
                "status": "success",
                "latency_ms": latency,
                "response": data.get("reply", ""),
                "model": data.get("model", "unknown"),
                "source": data.get("source", "unknown")
            }
        else:
            return {
                "agent": "dashboard",
                "url": url,
                "question": question,
                "status_code": r.status_code,
                "status": "error",
                "latency_ms": latency,
                "error": r.text[:200]
            }
    except Exception as e:
        return {
            "agent": "dashboard",
            "url": url,
            "question": question,
            "status": "exception",
            "error": str(e)
        }

def test_health_check(name, url, port):
    """Test service health endpoint"""
    health_url = url.replace("/v1/chat/completions", "/health").replace("/monitor/chat", "/").replace("/process", "/health")
    
    start = time.time()
    try:
        r = requests.get(health_url, timeout=5)
        latency = round((time.time() - start) * 1000, 2)
        
        return {
            "service": name,
            "port": port,
            "status": "healthy" if r.status_code == 200 else "unhealthy",
            "latency_ms": latency,
            "response": r.json() if r.status_code == 200 else None
        }
    except Exception as e:
        return {
            "service": name,
            "port": port,
            "status": "down",
            "error": str(e)
        }

def main():
    print("🚀 Starting ZombieCoder Smart Routing Test Suite")
    print("=" * 60)
    
    # Health checks
    print("\n📊 Phase 1: Health Checks")
    health_results = []
    for name, config in AGENTS.items():
        print(f"  Testing {name} ({config['port']})...", end=" ")
        result = test_health_check(name, config['url'], config['port'])
        health_results.append(result)
        print(f"{'✅' if result['status'] == 'healthy' else '❌'} {result['status']}")
    
    # Smart routing tests
    print("\n🧪 Phase 2: Smart Routing Tests")
    routing_results = []
    
    # Test Gateway
    print("  Testing Gateway...", end=" ")
    gateway_result = test_gateway(QUESTIONS["gateway"])
    routing_results.append(gateway_result)
    print(f"{'✅' if gateway_result['status'] == 'success' else '❌'} {gateway_result['status']} ({gateway_result.get('latency_ms', 0)}ms)")
    
    # Test Dashboard
    print("  Testing Dashboard...", end=" ")
    dashboard_result = test_dashboard(QUESTIONS["dashboard"])
    routing_results.append(dashboard_result)
    print(f"{'✅' if dashboard_result['status'] == 'success' else '❌'} {dashboard_result['status']} ({dashboard_result.get('latency_ms', 0)}ms)")
    
    # Compile final report
    report = {
        "test_suite": "ZombieCoder Smart Routing Test",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "summary": {
            "total_services": len(health_results),
            "healthy_services": sum(1 for h in health_results if h['status'] == 'healthy'),
            "total_tests": len(routing_results),
            "passed_tests": sum(1 for r in routing_results if r['status'] == 'success'),
            "failed_tests": sum(1 for r in routing_results if r['status'] != 'success'),
            "avg_latency_ms": round(sum(r.get('latency_ms', 0) for r in routing_results) / len(routing_results), 2) if routing_results else 0
        },
        "health_checks": health_results,
        "routing_tests": routing_results
    }
    
    # Save to file
    output_file = "../results/system_full_report.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print("\n" + "=" * 60)
    print("📊 Summary:")
    print(f"  Services Healthy: {report['summary']['healthy_services']}/{report['summary']['total_services']}")
    print(f"  Tests Passed: {report['summary']['passed_tests']}/{report['summary']['total_tests']}")
    print(f"  Average Latency: {report['summary']['avg_latency_ms']}ms")
    print(f"\n✅ Report saved to: {output_file}")
    
    return report

if __name__ == "__main__":
    try:
        report = main()
        # Print JSON to stdout for capture
        print("\n📄 JSON Report:")
        print(json.dumps(report, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

