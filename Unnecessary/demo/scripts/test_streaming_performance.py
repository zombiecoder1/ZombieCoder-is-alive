#!/usr/bin/env python3
"""
🌊 ZombieCoder Streaming vs Non-Streaming Performance Test
Compares performance between streaming and non-streaming modes
"""

import json
import time
import requests
from datetime import datetime

# Gateway endpoint
GATEWAY_URL = "http://127.0.0.1:8001/v1/chat/completions"
API_KEY = "sk-sahon-personal-2024"

# Test questions
TEST_QUESTIONS = [
    "What is Python in one sentence?",
    "Explain AI briefly.",
    "বাংলা ভাষা কী?",
]

def test_non_streaming(question):
    """Test non-streaming mode"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": question}],
        "max_tokens": 100,
        "stream": False
    }
    
    start = time.time()
    try:
        r = requests.post(GATEWAY_URL, json=payload, headers=headers, timeout=30)
        latency = round((time.time() - start) * 1000, 2)
        
        if r.status_code == 200:
            data = r.json()
            response = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            tokens = data.get("usage", {}).get("total_tokens", 0)
            
            return {
                "mode": "non-streaming",
                "question": question,
                "status": "success",
                "status_code": r.status_code,
                "latency_ms": latency,
                "response_length": len(response),
                "tokens": tokens,
                "response_preview": response[:100]
            }
        else:
            return {
                "mode": "non-streaming",
                "question": question,
                "status": "error",
                "status_code": r.status_code,
                "latency_ms": latency,
                "error": r.text[:200]
            }
    except Exception as e:
        return {
            "mode": "non-streaming",
            "question": question,
            "status": "exception",
            "error": str(e)
        }

def test_streaming(question):
    """Test streaming mode"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": question}],
        "max_tokens": 100,
        "stream": True
    }
    
    start = time.time()
    first_chunk_time = None
    chunks_received = 0
    total_content = ""
    
    try:
        r = requests.post(GATEWAY_URL, json=payload, headers=headers, timeout=30, stream=True)
        
        if r.status_code == 200:
            for line in r.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    if line_str.startswith('data: '):
                        if first_chunk_time is None:
                            first_chunk_time = round((time.time() - start) * 1000, 2)
                        
                        data_str = line_str[6:]  # Remove 'data: ' prefix
                        if data_str.strip() == '[DONE]':
                            break
                        
                        try:
                            chunk_data = json.loads(data_str)
                            chunk_content = chunk_data.get("choices", [{}])[0].get("delta", {}).get("content", "")
                            if chunk_content:
                                total_content += chunk_content
                                chunks_received += 1
                        except json.JSONDecodeError:
                            continue
            
            total_latency = round((time.time() - start) * 1000, 2)
            
            return {
                "mode": "streaming",
                "question": question,
                "status": "success",
                "status_code": r.status_code,
                "first_chunk_ms": first_chunk_time,
                "total_latency_ms": total_latency,
                "chunks_received": chunks_received,
                "response_length": len(total_content),
                "response_preview": total_content[:100]
            }
        else:
            return {
                "mode": "streaming",
                "question": question,
                "status": "error",
                "status_code": r.status_code,
                "error": r.text[:200]
            }
    except Exception as e:
        return {
            "mode": "streaming",
            "question": question,
            "status": "exception",
            "error": str(e)
        }

def main():
    print("🌊 Starting Streaming vs Non-Streaming Performance Test")
    print("=" * 60)
    
    non_streaming_results = []
    streaming_results = []
    
    # Test non-streaming
    print("\n📊 Phase 1: Non-Streaming Tests")
    for i, question in enumerate(TEST_QUESTIONS, 1):
        print(f"  Test {i}/{len(TEST_QUESTIONS)}: ", end="")
        result = test_non_streaming(question)
        non_streaming_results.append(result)
        print(f"{'✅' if result['status'] == 'success' else '❌'} {result['status']} ({result.get('latency_ms', 0)}ms)")
        time.sleep(1)  # Rate limit protection
    
    # Test streaming
    print("\n🌊 Phase 2: Streaming Tests")
    for i, question in enumerate(TEST_QUESTIONS, 1):
        print(f"  Test {i}/{len(TEST_QUESTIONS)}: ", end="")
        result = test_streaming(question)
        streaming_results.append(result)
        
        if result['status'] == 'success':
            print(f"✅ {result['status']} (first: {result.get('first_chunk_ms', 0)}ms, total: {result.get('total_latency_ms', 0)}ms)")
        else:
            print(f"❌ {result['status']}")
        time.sleep(1)  # Rate limit protection
    
    # Calculate averages
    successful_non_streaming = [r for r in non_streaming_results if r['status'] == 'success']
    successful_streaming = [r for r in streaming_results if r['status'] == 'success']
    
    avg_non_streaming_latency = round(
        sum(r['latency_ms'] for r in successful_non_streaming) / len(successful_non_streaming), 2
    ) if successful_non_streaming else 0
    
    avg_streaming_first_chunk = round(
        sum(r['first_chunk_ms'] for r in successful_streaming) / len(successful_streaming), 2
    ) if successful_streaming else 0
    
    avg_streaming_total = round(
        sum(r['total_latency_ms'] for r in successful_streaming) / len(successful_streaming), 2
    ) if successful_streaming else 0
    
    # Compile report
    report = {
        "test_suite": "Streaming vs Non-Streaming Performance",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "summary": {
            "total_tests": len(TEST_QUESTIONS),
            "non_streaming": {
                "success": len(successful_non_streaming),
                "failed": len(non_streaming_results) - len(successful_non_streaming),
                "avg_latency_ms": avg_non_streaming_latency
            },
            "streaming": {
                "success": len(successful_streaming),
                "failed": len(streaming_results) - len(successful_streaming),
                "avg_first_chunk_ms": avg_streaming_first_chunk,
                "avg_total_latency_ms": avg_streaming_total
            },
            "comparison": {
                "streaming_faster_by_ms": round(avg_non_streaming_latency - avg_streaming_first_chunk, 2),
                "streaming_faster_percentage": round(
                    ((avg_non_streaming_latency - avg_streaming_first_chunk) / avg_non_streaming_latency * 100), 2
                ) if avg_non_streaming_latency > 0 else 0
            }
        },
        "non_streaming_results": non_streaming_results,
        "streaming_results": streaming_results
    }
    
    # Save to file
    output_file = "../results/stream_vs_nonstream_report.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print("\n" + "=" * 60)
    print("📊 Performance Comparison:")
    print(f"  Non-Streaming Avg: {avg_non_streaming_latency}ms")
    print(f"  Streaming First Chunk: {avg_streaming_first_chunk}ms")
    print(f"  Streaming Total: {avg_streaming_total}ms")
    print(f"  Streaming Faster By: {report['summary']['comparison']['streaming_faster_by_ms']}ms ({report['summary']['comparison']['streaming_faster_percentage']}%)")
    print(f"\n✅ Report saved to: {output_file}")
    
    return report

if __name__ == "__main__":
    try:
        report = main()
        # Print JSON to stdout
        print("\n📄 JSON Report:")
        print(json.dumps(report, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

