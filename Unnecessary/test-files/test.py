#!/usr/bin/env python3
"""
OpenAI Gateway - Complete System Tester
সম্পূর্ণ সিস্টেমের ধাপে ধাপে টেস্ট করার জন্য স্ক্রিপ্ট
"""

import os
import sys
import time
import requests
import asyncio
import aiohttp
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import subprocess

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_results.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class SystemTester:
    def __init__(self):
        self.base_path = Path(__file__).parent
        self.test_results: Dict[str, Any] = {
            "timestamp": datetime.now().isoformat(),
            "tests": {},
            "summary": {"passed": 0, "failed": 0, "total": 0}
        }
        self.base_url = "http://localhost:8000"
        
    def log_test_result(self, test_name: str, success: bool, details: str = "", error: str = ""):
        """টেস্ট রেজাল্ট লগ করা"""
        self.test_results["tests"][test_name] = {
            "success": success,
            "details": details,
            "error": error,
            "timestamp": datetime.now().isoformat()
        }
        
        if success:
            self.test_results["summary"]["passed"] += 1
            logger.info(f"✅ {test_name}: PASSED - {details}")
        else:
            self.test_results["summary"]["failed"] += 1
            logger.error(f"❌ {test_name}: FAILED - {error}")
        
        self.test_results["summary"]["total"] += 1
    
    def test_dependencies(self) -> bool:
        """ডিপেন্ডেন্সি টেস্ট"""
        logger.info("🔍 ডিপেন্ডেন্সি টেস্ট শুরু...")
        
        try:
            import importlib
            required_packages = [
                'fastapi', 'uvicorn', 'requests', 'pydantic',
                'asyncio', 'aiohttp', 'psutil', 'gtts'
            ]
            
            missing_packages = []
            for package in required_packages:
                try:
                    importlib.import_module(package)
                except ImportError:
                    missing_packages.append(package)
            
            if missing_packages:
                self.log_test_result(
                    "dependencies_check",
                    False,
                    error=f"Missing packages: {', '.join(missing_packages)}"
                )
                return False
            else:
                self.log_test_result(
                    "dependencies_check",
                    True,
                    details="All required packages are installed"
                )
                return True
                
        except Exception as e:
            self.log_test_result(
                "dependencies_check",
                False,
                error=f"Exception during dependency check: {e}"
            )
            return False
    
    def test_file_structure(self) -> bool:
        """ফাইল স্ট্রাকচার টেস্ট"""
        logger.info("📁 ফাইল স্ট্রাকচার টেস্ট শুরু...")
        
        required_paths = [
            "requirements.txt",
            "run.py",
            "test.py",
            "scripts/",
            "tests/",
            "docs/",
            "reports/",
            "agents/",
            "core/"
        ]
        
        missing_paths = []
        for path in required_paths:
            full_path = self.base_path / path
            if not full_path.exists():
                missing_paths.append(path)
        
        if missing_paths:
            self.log_test_result(
                "file_structure_check",
                False,
                error=f"Missing paths: {', '.join(missing_paths)}"
            )
            return False
        else:
            self.log_test_result(
                "file_structure_check",
                True,
                details="All required directories and files exist"
            )
            return True
    
    def test_script_executability(self) -> bool:
        """স্ক্রিপ্ট এক্সিকিউটেবিলিটি টেস্ট"""
        logger.info("🔧 স্ক্রিপ্ট এক্সিকিউটেবিলিটি টেস্ট শুরু...")
        
        scripts_to_test = [
            "scripts/zombie_openai_router.py",
            "scripts/memory_monitor.py",
            "scripts/cache_warmup.py"
        ]
        
        failed_scripts = []
        for script in scripts_to_test:
            script_path = self.base_path / script
            if script_path.exists():
                try:
                    # Try to import the script to check syntax
                    result = subprocess.run(
                        [sys.executable, "-m", "py_compile", str(script_path)],
                        capture_output=True,
                        text=True
                    )
                    if result.returncode != 0:
                        failed_scripts.append(f"{script}: {result.stderr}")
                except Exception as e:
                    failed_scripts.append(f"{script}: {e}")
            else:
                failed_scripts.append(f"{script}: File not found")
        
        if failed_scripts:
            self.log_test_result(
                "script_executability_check",
                False,
                error=f"Failed scripts: {', '.join(failed_scripts)}"
            )
            return False
        else:
            self.log_test_result(
                "script_executability_check",
                True,
                details="All scripts are syntactically correct"
            )
            return True
    
    async def test_api_endpoints(self) -> bool:
        """API এন্ডপয়েন্ট টেস্ট"""
        logger.info("🌐 API এন্ডপয়েন্ট টেস্ট শুরু...")
        
        endpoints_to_test = [
            {"path": "/health", "method": "GET", "expected_status": 200},
            {"path": "/", "method": "GET", "expected_status": 200},
            {"path": "/docs", "method": "GET", "expected_status": 200},
            {"path": "/openapi.json", "method": "GET", "expected_status": 200}
        ]
        
        failed_endpoints = []
        async with aiohttp.ClientSession() as session:
            for endpoint in endpoints_to_test:
                try:
                    url = f"{self.base_url}{endpoint['path']}"
                    async with session.get(url) as response:
                        if response.status == endpoint["expected_status"]:
                            logger.info(f"✅ {endpoint['path']}: {response.status}")
                        else:
                            failed_endpoints.append(f"{endpoint['path']}: Expected {endpoint['expected_status']}, got {response.status}")
                except Exception as e:
                    failed_endpoints.append(f"{endpoint['path']}: {e}")
        
        if failed_endpoints:
            self.log_test_result(
                "api_endpoints_check",
                False,
                error=f"Failed endpoints: {', '.join(failed_endpoints)}"
            )
            return False
        else:
            self.log_test_result(
                "api_endpoints_check",
                True,
                details="All API endpoints are responding correctly"
            )
            return True
    
    def test_agent_services(self) -> bool:
        """এজেন্ট সেবা টেস্ট"""
        logger.info("🤖 এজেন্ট সেবা টেস্ট শুরু...")
        
        agents_path = self.base_path / "agents"
        if not agents_path.exists():
            self.log_test_result(
                "agent_services_check",
                False,
                error="Agents directory not found"
            )
            return False
        
        agent_dirs = ["bengali-nlp", "code-generation", "code-review"]
        missing_agents = []
        
        for agent_dir in agent_dirs:
            agent_path = agents_path / agent_dir
            if agent_path.exists():
                main_py = agent_path / "main.py"
                if main_py.exists():
                    logger.info(f"✅ {agent_dir} agent found")
                else:
                    missing_agents.append(f"{agent_dir}/main.py")
            else:
                missing_agents.append(agent_dir)
        
        if missing_agents:
            self.log_test_result(
                "agent_services_check",
                False,
                error=f"Missing agent components: {', '.join(missing_agents)}"
            )
            return False
        else:
            self.log_test_result(
                "agent_services_check",
                True,
                details="All agent services are properly structured"
            )
            return True
    
    def test_memory_usage(self) -> bool:
        """মেমরি ব্যবহার টেস্ট"""
        logger.info("💾 মেমরি ব্যবহার টেস্ট শুরু...")
        
        try:
            import psutil
            
            # Check system memory
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            if memory_percent > 90:
                self.log_test_result(
                    "memory_usage_check",
                    False,
                    error=f"High memory usage: {memory_percent}%"
                )
                return False
            else:
                self.log_test_result(
                    "memory_usage_check",
                    True,
                    details=f"Memory usage is normal: {memory_percent}%"
                )
                return True
                
        except Exception as e:
            self.log_test_result(
                "memory_usage_check",
                False,
                error=f"Exception during memory check: {e}"
            )
            return False
    
    async def test_performance(self) -> bool:
        """পারফরমেন্স টেস্ট"""
        logger.info("⚡ পারফরমেন্স টেস্ট শুরু...")
        
        try:
            # Test API response time
            start_time = time.time()
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/health") as response:
                    response_time = time.time() - start_time
            
            if response_time > 5.0:  # 5 seconds threshold
                self.log_test_result(
                    "performance_check",
                    False,
                    error=f"Slow response time: {response_time:.2f}s"
                )
                return False
            else:
                self.log_test_result(
                    "performance_check",
                    True,
                    details=f"Response time is acceptable: {response_time:.2f}s"
                )
                return True
                
        except Exception as e:
            self.log_test_result(
                "performance_check",
                False,
                error=f"Exception during performance test: {e}"
            )
            return False
    
    def test_log_files(self) -> bool:
        """লগ ফাইল টেস্ট"""
        logger.info("📝 লগ ফাইল টেস্ট শুরু...")
        
        log_files = ["system.log", "test_results.log"]
        missing_logs = []
        
        for log_file in log_files:
            log_path = self.base_path / log_file
            if not log_path.exists():
                missing_logs.append(log_file)
        
        if missing_logs:
            self.log_test_result(
                "log_files_check",
                False,
                error=f"Missing log files: {', '.join(missing_logs)}"
            )
            return False
        else:
            self.log_test_result(
                "log_files_check",
                True,
                details="Log files are being created properly"
            )
            return True
    
    def save_test_results(self):
        """টেস্ট রেজাল্ট সেভ করা"""
        results_file = self.base_path / "reports" / f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        results_file.parent.mkdir(exist_ok=True)
        
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(self.test_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"📊 টেস্ট রেজাল্ট সেভ করা হয়েছে: {results_file}")
    
    async def run_all_tests(self):
        """সকল টেস্ট চালানো"""
        logger.info("🧪 সম্পূর্ণ সিস্টেম টেস্ট শুরু...")
        logger.info("=" * 60)
        
        # Basic tests
        self.test_dependencies()
        time.sleep(1)
        
        self.test_file_structure()
        time.sleep(1)
        
        self.test_script_executability()
        time.sleep(1)
        
        self.test_agent_services()
        time.sleep(1)
        
        self.test_memory_usage()
        time.sleep(1)
        
        # API tests (only if server is running)
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                logger.info("🌐 সার্ভার চালু আছে, API টেস্ট শুরু...")
                await self.test_api_endpoints()
                await self.test_performance()
            else:
                logger.warning("⚠️ সার্ভার চালু নেই, API টেস্ট স্কিপ করা হচ্ছে")
        except:
            logger.warning("⚠️ সার্ভার চালু নেই, API টেস্ট স্কিপ করা হচ্ছে")
        
        # Log file test
        self.test_log_files()
        
        # Save results
        self.save_test_results()
        
        # Print summary
        logger.info("=" * 60)
        logger.info("📊 টেস্ট সামারি:")
        logger.info(f"✅ Passed: {self.test_results['summary']['passed']}")
        logger.info(f"❌ Failed: {self.test_results['summary']['failed']}")
        logger.info(f"📊 Total: {self.test_results['summary']['total']}")
        
        success_rate = (self.test_results['summary']['passed'] / self.test_results['summary']['total']) * 100
        logger.info(f"📈 Success Rate: {success_rate:.1f}%")
        
        if self.test_results['summary']['failed'] == 0:
            logger.info("🎉 সকল টেস্ট পাস হয়েছে!")
            return True
        else:
            logger.warning("⚠️ কিছু টেস্ট ব্যর্থ হয়েছে")
            return False

def main():
    """Main entry point"""
    print("🧪 OpenAI Gateway System Tester")
    print("=" * 60)
    
    tester = SystemTester()
    
    try:
        success = asyncio.run(tester.run_all_tests())
        if success:
            print("✅ System test completed successfully")
            sys.exit(0)
        else:
            print("❌ System test found issues")
            sys.exit(1)
    except KeyboardInterrupt:
        print("🛑 Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Test error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
