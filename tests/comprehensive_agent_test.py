#!/usr/bin/env python3
"""
ZombieCoder Comprehensive Agent Testing Suite
প্রতিটি এজেন্টে multiple requests পাঠিয়ে performance যাচাই করে
"""

import asyncio
import aiohttp
import time
import json
import statistics
from datetime import datetime
from typing import Dict, List, Tuple, Any
import sys

class AgentTester:
    def __init__(self):
        self.agents = {
            'bengali_nlp': {
                'port': 8002,
                'model': 'gpt-3.5-turbo',
                'test_prompts': [
                    'বাংলা ভাষায় একটি Python function লিখুন যা দুটি সংখ্যা যোগ করে',
                    'আমার কোডে কি সমস্যা আছে? def add(a, b): return a + b',
                    'বাংলায় একটি hello world প্রোগ্রাম লিখুন',
                    'Python এ list comprehension কিভাবে ব্যবহার করব?',
                    'বাংলা ভাষায় variable কি?'
                ]
            },
            'code_generation': {
                'port': 8003,
                'model': 'codex',
                'test_prompts': [
                    'Write a Python function to calculate factorial',
                    'Create a React component for user login',
                    'Generate a SQL query to find top 10 users',
                    'Write a JavaScript function to validate email',
                    'Create a Python class for a bank account'
                ]
            },
            'code_review': {
                'port': 8004,
                'model': 'gpt-4',
                'test_prompts': [
                    'Review this code: def add(a, b): return a + b',
                    'Check this function: def divide(a, b): return a/b',
                    'Analyze this code: for i in range(10): print(i)',
                    'Review this class: class User: pass',
                    'Check this loop: while True: pass'
                ]
            },
            'testing': {
                'port': 8006,
                'model': 'gpt-4-turbo',
                'test_prompts': [
                    'Write unit tests for a calculator function',
                    'Create test cases for user authentication',
                    'Generate integration tests for API endpoints',
                    'Write performance tests for database queries',
                    'Create test scenarios for error handling'
                ]
            },
            'documentation': {
                'port': 8005,
                'model': 'claude',
                'test_prompts': [
                    'Document this API: POST /api/users',
                    'Create documentation for a Python function',
                    'Write user guide for login feature',
                    'Document database schema for users table',
                    'Create API documentation for authentication'
                ]
            },
            'deployment': {
                'port': 8007,
                'model': 'davinci-codex',
                'test_prompts': [
                    'Create Dockerfile for Python Flask app',
                    'Generate Kubernetes deployment config',
                    'Create CI/CD pipeline for Node.js app',
                    'Write deployment script for production',
                    'Create monitoring setup for web application'
                ]
            },
            'voice_processor': {
                'port': 8014,
                'model': 'whisper-1',
                'test_prompts': [
                    'Convert this text to speech: Hello World',
                    'Generate audio for: Welcome to our application',
                    'Create voice response for: Thank you for using our service',
                    'Convert Bengali text to speech: ধন্যবাদ',
                    'Generate audio greeting: Good morning'
                ]
            }
        }
        
        self.gateway_port = 8001
        self.results = {}
        self.session = None

    async def create_session(self):
        """HTTP session তৈরি করুন"""
        timeout = aiohttp.ClientTimeout(total=30)
        self.session = aiohttp.ClientSession(timeout=timeout)

    async def close_session(self):
        """HTTP session বন্ধ করুন"""
        if self.session:
            await self.session.close()

    async def test_agent_direct(self, agent_name: str, agent_config: Dict) -> Dict:
        """একটি এজেন্টে direct request পাঠান"""
        port = agent_config['port']
        model = agent_config['model']
        prompts = agent_config['test_prompts']
        
        print(f"\nTesting {agent_name.upper()} Agent (Direct - Port {port})")
        print("=" * 60)
        
        results = {
            'agent': agent_name,
            'port': port,
            'model': model,
            'direct_tests': [],
            'success_count': 0,
            'failure_count': 0,
            'response_times': [],
            'avg_response_time': 0,
            'success_rate': 0
        }
        
        for i, prompt in enumerate(prompts, 1):
            print(f"Test {i}/{len(prompts)}: {prompt[:50].encode('ascii', 'ignore').decode('ascii')}...")
            
            start_time = time.time()
            try:
                payload = {
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 500,
                    "temperature": 0.7
                }
                
                url = f"http://127.0.0.1:{port}/v1/chat/completions"
                async with self.session.post(url, json=payload) as response:
                    response_time = time.time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        content = data.get('choices', [{}])[0].get('message', {}).get('content', '')
                        
                        test_result = {
                            'prompt': prompt,
                            'response_time': response_time,
                            'status': 'success',
                            'response_length': len(content),
                            'response_preview': content[:100] + "..." if len(content) > 100 else content
                        }
                        
                        results['success_count'] += 1
                        results['response_times'].append(response_time)
                        
                        print(f"   SUCCESS - {response_time:.2f}s - {len(content)} chars")
                        
                    else:
                        error_text = await response.text()
                        test_result = {
                            'prompt': prompt,
                            'response_time': response_time,
                            'status': 'failed',
                            'error': f"HTTP {response.status}: {error_text}"
                        }
                        
                        results['failure_count'] += 1
                        print(f"   FAILED - HTTP {response.status}")
                        
            except Exception as e:
                response_time = time.time() - start_time
                test_result = {
                    'prompt': prompt,
                    'response_time': response_time,
                    'status': 'error',
                    'error': str(e)
                }
                
                results['failure_count'] += 1
                print(f"   ERROR - {str(e)}")
            
            results['direct_tests'].append(test_result)
            await asyncio.sleep(0.5)  # Rate limiting
        
        # Calculate statistics
        if results['response_times']:
            results['avg_response_time'] = statistics.mean(results['response_times'])
        
        total_tests = results['success_count'] + results['failure_count']
        if total_tests > 0:
            results['success_rate'] = (results['success_count'] / total_tests) * 100
        
        return results

    async def test_agent_via_gateway(self, agent_name: str, agent_config: Dict) -> Dict:
        """Gateway এর মাধ্যমে এজেন্ট test করুন"""
        model = agent_config['model']
        prompts = agent_config['test_prompts']
        
        print(f"\nTesting {agent_name.upper()} via Gateway")
        print("=" * 60)
        
        results = {
            'agent': agent_name,
            'gateway_tests': [],
            'success_count': 0,
            'failure_count': 0,
            'response_times': [],
            'avg_response_time': 0,
            'success_rate': 0,
            'routing_accuracy': 0
        }
        
        for i, prompt in enumerate(prompts, 1):
            print(f"Gateway Test {i}/{len(prompts)}: {prompt[:50].encode('ascii', 'ignore').decode('ascii')}...")
            
            start_time = time.time()
            try:
                payload = {
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 500,
                    "temperature": 0.7
                }
                
                url = f"http://127.0.0.1:{self.gateway_port}/v1/chat/completions"
                async with self.session.post(url, json=payload) as response:
                    response_time = time.time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        content = data.get('choices', [{}])[0].get('message', {}).get('content', '')
                        routing_info = data.get('routing_info', {})
                        routed_to = routing_info.get('agent', 'unknown')
                        
                        test_result = {
                            'prompt': prompt,
                            'response_time': response_time,
                            'status': 'success',
                            'response_length': len(content),
                            'routed_to': routed_to,
                            'routing_correct': routed_to == agent_name,
                            'response_preview': content[:100] + "..." if len(content) > 100 else content
                        }
                        
                        results['success_count'] += 1
                        results['response_times'].append(response_time)
                        
                        routing_status = "OK" if routed_to == agent_name else "WRONG"
                        print(f"   SUCCESS - {response_time:.2f}s - Routed to: {routed_to} {routing_status}")
                        
                    else:
                        error_text = await response.text()
                        test_result = {
                            'prompt': prompt,
                            'response_time': response_time,
                            'status': 'failed',
                            'error': f"HTTP {response.status}: {error_text}"
                        }
                        
                        results['failure_count'] += 1
                        print(f"   FAILED - HTTP {response.status}")
                        
            except Exception as e:
                response_time = time.time() - start_time
                test_result = {
                    'prompt': prompt,
                    'response_time': response_time,
                    'status': 'error',
                    'error': str(e)
                }
                
                results['failure_count'] += 1
                print(f"   ERROR - {str(e)}")
            
            results['gateway_tests'].append(test_result)
            await asyncio.sleep(0.5)  # Rate limiting
        
        # Calculate statistics
        if results['response_times']:
            results['avg_response_time'] = statistics.mean(results['response_times'])
        
        total_tests = results['success_count'] + results['failure_count']
        if total_tests > 0:
            results['success_rate'] = (results['success_count'] / total_tests) * 100
            
            # Calculate routing accuracy
            correct_routings = sum(1 for test in results['gateway_tests'] 
                                 if test.get('routing_correct', False))
            results['routing_accuracy'] = (correct_routings / total_tests) * 100
        
        return results

    async def test_gateway_health(self) -> Dict:
        """Gateway health check করুন"""
        print(f"\nTesting Gateway Health")
        print("=" * 60)
        
        health_results = {
            'gateway_accessible': False,
            'models_endpoint': False,
            'available_models': [],
            'response_time': 0
        }
        
        try:
            # Test models endpoint
            start_time = time.time()
            url = f"http://127.0.0.1:{self.gateway_port}/v1/models"
            async with self.session.get(url) as response:
                response_time = time.time() - start_time
                health_results['response_time'] = response_time
                
                if response.status == 200:
                    data = await response.json()
                    health_results['gateway_accessible'] = True
                    health_results['models_endpoint'] = True
                    health_results['available_models'] = [model['id'] for model in data.get('data', [])]
                    print(f"Gateway accessible - {response_time:.2f}s")
                    print(f"Available models: {len(health_results['available_models'])}")
                else:
                    print(f"Gateway models endpoint failed - HTTP {response.status}")
                    
        except Exception as e:
            print(f"Gateway health check failed: {str(e)}")
        
        return health_results

    async def run_comprehensive_test(self):
        """সম্পূর্ণ test suite চালান"""
        print("ZombieCoder Comprehensive Agent Testing Suite")
        print("=" * 80)
        print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Testing {len(self.agents)} agents with multiple requests each")
        
        await self.create_session()
        
        try:
            # Gateway health check
            gateway_health = await self.test_gateway_health()
            
            # Test each agent
            for agent_name, agent_config in self.agents.items():
                print(f"\n{'='*80}")
                print(f"TESTING AGENT: {agent_name.upper()}")
                print(f"{'='*80}")
                
                # Direct agent test
                direct_results = await self.test_agent_direct(agent_name, agent_config)
                
                # Gateway test
                gateway_results = await self.test_agent_via_gateway(agent_name, agent_config)
                
                # Combine results
                self.results[agent_name] = {
                    'direct': direct_results,
                    'gateway': gateway_results,
                    'overall_success_rate': 0,
                    'overall_avg_response_time': 0
                }
                
                # Calculate overall metrics
                total_success = direct_results['success_count'] + gateway_results['success_count']
                total_tests = (direct_results['success_count'] + direct_results['failure_count'] + 
                             gateway_results['success_count'] + gateway_results['failure_count'])
                
                if total_tests > 0:
                    self.results[agent_name]['overall_success_rate'] = (total_success / total_tests) * 100
                
                all_response_times = (direct_results['response_times'] + 
                                    gateway_results['response_times'])
                if all_response_times:
                    self.results[agent_name]['overall_avg_response_time'] = statistics.mean(all_response_times)
            
            # Generate comprehensive report
            await self.generate_report(gateway_health)
            
        finally:
            await self.close_session()

    async def generate_report(self, gateway_health: Dict):
        """বিস্তারিত report তৈরি করুন"""
        print(f"\n{'='*80}")
        print("COMPREHENSIVE TEST REPORT")
        print(f"{'='*80}")
        
        # Overall statistics
        total_agents = len(self.agents)
        working_agents = 0
        total_tests = 0
        total_success = 0
        all_response_times = []
        
        print(f"\nAGENT PERFORMANCE SUMMARY:")
        print("-" * 60)
        
        for agent_name, results in self.results.items():
            direct = results['direct']
            gateway = results['gateway']
            
            success_rate = results['overall_success_rate']
            avg_time = results['overall_avg_response_time']
            
            if success_rate > 0:
                working_agents += 1
                status = "WORKING" if success_rate >= 80 else "PARTIAL"
            else:
                status = "FAILED"
            
            print(f"{agent_name.upper():<20} | {status:<12} | {success_rate:5.1f}% | {avg_time:6.2f}s")
            
            total_tests += (direct['success_count'] + direct['failure_count'] + 
                          gateway['success_count'] + gateway['failure_count'])
            total_success += (direct['success_count'] + gateway['success_count'])
            
            all_response_times.extend(direct['response_times'] + gateway['response_times'])
        
        # Gateway status
        print(f"\nGATEWAY STATUS:")
        print("-" * 60)
        gateway_status = "WORKING" if gateway_health['gateway_accessible'] else "FAILED"
        print(f"Gateway Accessible: {gateway_status}")
        print(f"Models Endpoint: {'OK' if gateway_health['models_endpoint'] else 'FAILED'}")
        print(f"Available Models: {len(gateway_health['available_models'])}")
        print(f"Gateway Response Time: {gateway_health['response_time']:.2f}s")
        
        # Overall statistics
        print(f"\nOVERALL STATISTICS:")
        print("-" * 60)
        print(f"Total Agents: {total_agents}")
        print(f"Working Agents: {working_agents}")
        print(f"Success Rate: {(working_agents/total_agents)*100:.1f}%")
        print(f"Total Tests: {total_tests}")
        print(f"Successful Tests: {total_success}")
        if total_tests > 0:
            print(f"Test Success Rate: {(total_success/total_tests)*100:.1f}%")
        
        if all_response_times:
            print(f"Average Response Time: {statistics.mean(all_response_times):.2f}s")
            print(f"Min Response Time: {min(all_response_times):.2f}s")
            print(f"Max Response Time: {max(all_response_times):.2f}s")
        
        # Detailed agent analysis
        print(f"\nDETAILED AGENT ANALYSIS:")
        print("-" * 60)
        
        for agent_name, results in self.results.items():
            direct = results['direct']
            gateway = results['gateway']
            
            print(f"\n{agent_name.upper()}:")
            print(f"  Direct Tests: {direct['success_count']}/{direct['success_count'] + direct['failure_count']} successful")
            print(f"  Gateway Tests: {gateway['success_count']}/{gateway['success_count'] + gateway['failure_count']} successful")
            print(f"  Routing Accuracy: {gateway.get('routing_accuracy', 0):.1f}%")
            
            if direct['response_times']:
                print(f"  Direct Avg Time: {statistics.mean(direct['response_times']):.2f}s")
            if gateway['response_times']:
                print(f"  Gateway Avg Time: {statistics.mean(gateway['response_times']):.2f}s")
        
        # Save detailed report
        report_data = {
            'test_date': datetime.now().isoformat(),
            'gateway_health': gateway_health,
            'agent_results': self.results,
            'summary': {
                'total_agents': total_agents,
                'working_agents': working_agents,
                'total_tests': total_tests,
                'total_success': total_success,
                'overall_success_rate': (working_agents/total_agents)*100 if total_agents > 0 else 0,
                'test_success_rate': (total_success/total_tests)*100 if total_tests > 0 else 0,
                'avg_response_time': statistics.mean(all_response_times) if all_response_times else 0
            }
        }
        
        with open('comprehensive_test_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"\nDetailed report saved to: comprehensive_test_report.json")
        print(f"Comprehensive testing completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

async def main():
    """Main function"""
    tester = AgentTester()
    await tester.run_comprehensive_test()

if __name__ == "__main__":
    asyncio.run(main())
