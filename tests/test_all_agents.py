#!/usr/bin/env python3
"""
ZombieCoder All Agents Test Script
Tests each agent with specific questions and analyzes responses
"""

import requests
import json
import time
from datetime import datetime

# Gateway configuration
GATEWAY_URL = "http://127.0.0.1:8001/v1/chat/completions"
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": "Bearer zombiecoder-gateway-token"
}

def test_agent(model, question, agent_name, expected_agent):
    """Test a specific agent with a question"""
    print(f"\n{'='*60}")
    print(f"Testing {agent_name} Agent (Model: {model})")
    print(f"{'='*60}")
    
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ],
        "max_tokens": 200
    }
    
    try:
        start_time = time.time()
        response = requests.post(GATEWAY_URL, headers=HEADERS, json=payload, timeout=30)
        end_time = time.time()
        
        if response.status_code == 200:
            data = response.json()
            response_time = round((end_time - start_time) * 1000, 2)
            
            print(f"✅ SUCCESS - Response Time: {response_time}ms")
            print(f"📝 Response: {data['choices'][0]['message']['content'][:200]}...")
            
            # Check routing
            if 'meta' in data:
                routed_to = data['meta'].get('routed_to', 'unknown')
                confidence = data['meta'].get('confidence', 0)
                processing_time = data['meta'].get('processing_time', 'unknown')
                
                print(f"🎯 Routed to: {routed_to}")
                print(f"📊 Confidence: {confidence}")
                print(f"⏱️ Processing Time: {processing_time}")
                
                # Check if routing is correct
                if expected_agent.lower() in routed_to.lower():
                    print(f"✅ ROUTING CORRECT - Expected: {expected_agent}, Got: {routed_to}")
                else:
                    print(f"⚠️ ROUTING MISMATCH - Expected: {expected_agent}, Got: {routed_to}")
            else:
                print("⚠️ No meta information available")
                
            return {
                'success': True,
                'response_time': response_time,
                'routed_to': data.get('meta', {}).get('routed_to', 'unknown'),
                'confidence': data.get('meta', {}).get('confidence', 0),
                'response_preview': data['choices'][0]['message']['content'][:100]
            }
        else:
            print(f"❌ FAILED - Status Code: {response.status_code}")
            print(f"Error: {response.text}")
            return {'success': False, 'error': response.text}
            
    except Exception as e:
        print(f"❌ EXCEPTION - {str(e)}")
        return {'success': False, 'error': str(e)}

def main():
    """Run all agent tests"""
    print("🚀 ZombieCoder All Agents Test")
    print(f"📅 Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test cases for each agent
    test_cases = [
        {
            'model': 'gpt-3.5-turbo',
            'question': 'আমি একটি Python function লিখতে চাই যা দুটি সংখ্যা যোগ করে। বাংলায় উত্তর দিন।',
            'agent_name': 'Bengali NLP',
            'expected_agent': 'bengali_nlp'
        },
        {
            'model': 'codex',
            'question': 'Create a React component for a todo list with add, edit, delete functionality',
            'agent_name': 'Code Generation',
            'expected_agent': 'code_generation'
        },
        {
            'model': 'gpt-4',
            'question': 'Review this Python code for bugs and improvements: def calculate(a, b): return a + b',
            'agent_name': 'Code Review',
            'expected_agent': 'code_review'
        },
        {
            'model': 'claude',
            'question': 'Generate API documentation for a user authentication system with login, register, and logout endpoints',
            'agent_name': 'Documentation',
            'expected_agent': 'documentation'
        },
        {
            'model': 'gpt-4-turbo',
            'question': 'Write unit tests for a function that validates email addresses',
            'agent_name': 'Testing',
            'expected_agent': 'testing'
        },
        {
            'model': 'davinci-codex',
            'question': 'Create a Docker deployment configuration for a Node.js application',
            'agent_name': 'Deployment',
            'expected_agent': 'deployment'
        }
    ]
    
    results = []
    
    # Run all tests
    for test_case in test_cases:
        result = test_agent(
            test_case['model'],
            test_case['question'],
            test_case['agent_name'],
            test_case['expected_agent']
        )
        result['agent_name'] = test_case['agent_name']
        result['model'] = test_case['model']
        results.append(result)
        time.sleep(1)  # Small delay between tests
    
    # Summary
    print(f"\n{'='*60}")
    print("📊 TEST SUMMARY")
    print(f"{'='*60}")
    
    successful_tests = [r for r in results if r['success']]
    failed_tests = [r for r in results if not r['success']]
    
    print(f"✅ Successful Tests: {len(successful_tests)}/{len(results)}")
    print(f"❌ Failed Tests: {len(failed_tests)}/{len(results)}")
    
    if successful_tests:
        avg_response_time = sum(r['response_time'] for r in successful_tests) / len(successful_tests)
        print(f"⏱️ Average Response Time: {avg_response_time:.2f}ms")
        
        print(f"\n📋 Agent Performance:")
        for result in successful_tests:
            print(f"  • {result['agent_name']}: {result['response_time']}ms (Confidence: {result['confidence']})")
    
    if failed_tests:
        print(f"\n❌ Failed Tests:")
        for result in failed_tests:
            print(f"  • {result['agent_name']}: {result.get('error', 'Unknown error')}")
    
    # Routing analysis
    print(f"\n🎯 Routing Analysis:")
    correct_routing = 0
    for result in successful_tests:
        expected = next(tc['expected_agent'] for tc in test_cases if tc['agent_name'] == result['agent_name'])
        if expected.lower() in result['routed_to'].lower():
            correct_routing += 1
            print(f"  ✅ {result['agent_name']}: Correctly routed to {result['routed_to']}")
        else:
            print(f"  ⚠️ {result['agent_name']}: Expected {expected}, got {result['routed_to']}")
    
    print(f"\n🎯 Routing Accuracy: {correct_routing}/{len(successful_tests)} ({correct_routing/len(successful_tests)*100:.1f}%)")
    
    print(f"\n🎉 Test completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
