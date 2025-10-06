#!/usr/bin/env python3
"""
OpenAI Gateway - Complete System Runner
একসাথে সকল সার্ভার এবং সেবা চালু করার জন্য স্ক্রিপ্ট
"""

import os
import sys
import subprocess
import time
import signal
import threading
import logging
from pathlib import Path
from typing import List, Dict, Any

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('system.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class SystemRunner:
    def __init__(self):
        self.processes: List[subprocess.Popen] = []
        self.base_path = Path(__file__).parent
        self.running = True
        
        # Signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Graceful shutdown handler"""
        logger.info(f"Received signal {signum}, shutting down...")
        self.running = False
        self.stop_all_services()
        sys.exit(0)
    
    def check_dependencies(self) -> bool:
        """ডিপেন্ডেন্সি চেক করা"""
        logger.info("🔍 ডিপেন্ডেন্সি চেক করা হচ্ছে...")
        
        try:
            # Check if requirements.txt exists
            requirements_file = self.base_path / "requirements.txt"
            if not requirements_file.exists():
                logger.error("❌ requirements.txt ফাইল পাওয়া যায়নি!")
                return False
            
            # Check Python packages
            import importlib
            required_packages = [
                'fastapi', 'uvicorn', 'requests', 'pydantic',
                'asyncio', 'aiohttp', 'psutil', 'gtts'
            ]
            
            missing_packages = []
            for package in required_packages:
                try:
                    importlib.import_module(package)
                    logger.info(f"✅ {package} - OK")
                except ImportError:
                    missing_packages.append(package)
                    logger.warning(f"❌ {package} - Missing")
            
            if missing_packages:
                logger.error(f"❌ Missing packages: {', '.join(missing_packages)}")
                logger.info("💡 Run: pip install -r requirements.txt")
                return False
            
            logger.info("✅ সকল ডিপেন্ডেন্সি OK!")
            return True
            
        except Exception as e:
            logger.error(f"❌ ডিপেন্ডেন্সি চেকে ত্রুটি: {e}")
            return False
    
    def start_service(self, name: str, command: List[str], cwd: str = None) -> bool:
        """একটি সেবা চালু করা"""
        try:
            logger.info(f"🚀 {name} চালু করা হচ্ছে...")
            
            if cwd:
                process = subprocess.Popen(
                    command,
                    cwd=cwd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
            else:
                process = subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            # Check if process started successfully
            time.sleep(2)
            if process.poll() is None:
                self.processes.append(process)
                logger.info(f"✅ {name} সফলভাবে চালু হয়েছে (PID: {process.pid})")
                return True
            else:
                stdout, stderr = process.communicate()
                logger.error(f"❌ {name} চালু করতে ব্যর্থ: {stderr}")
                return False
                
        except Exception as e:
            logger.error(f"❌ {name} চালু করতে ত্রুটি: {e}")
            return False
    
    def start_core_services(self):
        """মূল সেবাগুলো চালু করা"""
        logger.info("🎯 মূল সেবাগুলো চালু করা হচ্ছে...")
        
        services = [
            {
                "name": "API Gateway",
                "command": ["python", "zombie_openai_router.py"],
                "cwd": str(self.base_path)
            }
        ]
        
        for service in services:
            if not self.start_service(service["name"], service["command"], service["cwd"]):
                logger.warning(f"⚠️ {service['name']} চালু করতে ব্যর্থ, চালিয়ে যাচ্ছি...")
    
    def start_agents(self):
        """এজেন্টগুলো চালু করা"""
        logger.info("🤖 এজেন্টগুলো চালু করা হচ্ছে...")
        
        agents_path = self.base_path / "agents"
        if not agents_path.exists():
            logger.warning("⚠️ agents ফোল্ডার পাওয়া যায়নি")
            return
        
        # Bengali NLP Agent
        bengali_nlp_path = agents_path / "bengali-nlp"
        if bengali_nlp_path.exists():
            self.start_service(
                "Bengali NLP Agent",
                ["python", "main.py"],
                str(bengali_nlp_path)
            )
        
        # Code Generation Agent
        code_gen_path = agents_path / "code-generation"
        if code_gen_path.exists():
            self.start_service(
                "Code Generation Agent",
                ["python", "main.py"],
                str(code_gen_path)
            )
        
        # Code Review Agent
        code_review_path = agents_path / "code-review"
        if code_review_path.exists():
            self.start_service(
                "Code Review Agent",
                ["python", "main.py"],
                str(code_review_path)
            )
    
    def start_monitoring(self):
        """মনিটরিং সেবা চালু করা"""
        logger.info("📊 মনিটরিং সেবা চালু করা হচ্ছে...")
        
        # Connection Pool Monitor
        self.start_service(
            "Connection Pool Monitor",
            ["python", "scripts/connection_pool_monitor.py"],
            str(self.base_path)
        )
    
    def monitor_services(self):
        """সেবাগুলো মনিটর করা"""
        logger.info("👀 সেবাগুলো মনিটর করা হচ্ছে...")
        
        while self.running:
            active_processes = []
            for process in self.processes:
                if process.poll() is None:
                    active_processes.append(process)
                else:
                    logger.warning(f"⚠️ Process {process.pid} stopped unexpectedly")
            
            self.processes = active_processes
            time.sleep(10)
    
    def stop_all_services(self):
        """সকল সেবা বন্ধ করা"""
        logger.info("🛑 সকল সেবা বন্ধ করা হচ্ছে...")
        
        for process in self.processes:
            try:
                process.terminate()
                process.wait(timeout=5)
                logger.info(f"✅ Process {process.pid} stopped")
            except subprocess.TimeoutExpired:
                process.kill()
                logger.warning(f"⚠️ Process {process.pid} killed forcefully")
            except Exception as e:
                logger.error(f"❌ Error stopping process {process.pid}: {e}")
        
        self.processes.clear()
    
    def run(self):
        """মূল রান ফাংশন"""
        logger.info("🚀 OpenAI Gateway System Starting...")
        logger.info("=" * 50)
        
        # Check dependencies
        if not self.check_dependencies():
            logger.error("❌ ডিপেন্ডেন্সি চেক ব্যর্থ, সিস্টেম বন্ধ করা হচ্ছে")
            return False
        
        try:
            # Start services in order
            self.start_core_services()
            time.sleep(3)
            
            self.start_agents()
            time.sleep(3)
            
            self.start_monitoring()
            time.sleep(2)
            
            # Start monitoring thread
            monitor_thread = threading.Thread(target=self.monitor_services, daemon=True)
            monitor_thread.start()
            
            logger.info("=" * 50)
            logger.info("✅ সকল সেবা সফলভাবে চালু হয়েছে!")
            logger.info("🌐 API Gateway: http://localhost:8000")
            logger.info("📊 Health Check: http://localhost:8000/health")
            logger.info("📖 API Docs: http://localhost:8000/docs")
            logger.info("=" * 50)
            logger.info("Press Ctrl+C to stop all services")
            
            # Keep running until interrupted
            while self.running:
                time.sleep(1)
            
            return True
            
        except KeyboardInterrupt:
            logger.info("🛑 Keyboard interrupt received")
            return True
        except Exception as e:
            logger.error(f"❌ System error: {e}")
            return False
        finally:
            self.stop_all_services()
            logger.info("👋 System shutdown complete")

def main():
    """Main entry point"""
    print("🤖 OpenAI Gateway System Runner")
    print("=" * 50)
    
    runner = SystemRunner()
    success = runner.run()
    
    if success:
        print("✅ System ran successfully")
        sys.exit(0)
    else:
        print("❌ System encountered errors")
        sys.exit(1)

if __name__ == "__main__":
    main()
