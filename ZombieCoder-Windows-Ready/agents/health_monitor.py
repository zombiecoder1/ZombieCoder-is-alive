#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🏥 ZombieCoder Health Monitor System
প্রতিটি এজেন্ট নিজে নিজে health check করবে এবং Gateway-এর সাথে সমন্বয় রাখবে
"""

import os
import sys
import time
import json
import logging
import requests
import threading
from datetime import datetime
from typing import Dict, Any, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class HealthMonitor:
    """Health monitoring system for all agents"""
    
    def __init__(self, agent_name: str, agent_port: int, gateway_url: str = "http://localhost:9000"):
        self.agent_name = agent_name
        self.agent_port = agent_port
        self.gateway_url = gateway_url
        self.check_interval = 120  # 2 minutes
        self.is_running = False
        self.monitor_thread = None
        self.last_check_time = None
        self.health_status = {
            "status": "starting",
            "agent": agent_name,
            "port": agent_port,
            "last_check": None,
            "uptime": 0,
            "errors": []
        }
        
        logger.info(f"🏥 Health Monitor initialized for {agent_name} on port {agent_port}")
    
    def start_monitoring(self):
        """Start health monitoring in background thread"""
        if self.is_running:
            logger.warning("⚠️ Health monitor already running")
            return
        
        self.is_running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info(f"✅ Health monitoring started for {self.agent_name}")
    
    def stop_monitoring(self):
        """Stop health monitoring"""
        self.is_running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info(f"🛑 Health monitoring stopped for {self.agent_name}")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        start_time = time.time()
        
        while self.is_running:
            try:
                # Update uptime
                self.health_status["uptime"] = int(time.time() - start_time)
                
                # Check own health
                self_health = self._check_self_health()
                
                # Report to gateway
                self._report_to_gateway(self_health)
                
                # Update status
                self.health_status["status"] = "healthy"
                self.health_status["last_check"] = datetime.now().isoformat()
                self.last_check_time = time.time()
                
                logger.info(f"✅ Health check completed for {self.agent_name}")
                
            except Exception as e:
                logger.error(f"❌ Health check error: {e}")
                self.health_status["errors"].append({
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                })
            
            # Sleep until next check
            time.sleep(self.check_interval)
    
    def _check_self_health(self) -> Dict[str, Any]:
        """Check own health status"""
        try:
            response = requests.get(
                f"http://localhost:{self.agent_port}/health",
                timeout=5
            )
            
            if response.status_code == 200:
                return {
                    "agent": self.agent_name,
                    "status": "healthy",
                    "port": self.agent_port,
                    "response_time": response.elapsed.total_seconds(),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "agent": self.agent_name,
                    "status": "unhealthy",
                    "port": self.agent_port,
                    "error": f"HTTP {response.status_code}",
                    "timestamp": datetime.now().isoformat()
                }
        
        except Exception as e:
            logger.error(f"❌ Self health check failed: {e}")
            return {
                "agent": self.agent_name,
                "status": "error",
                "port": self.agent_port,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _report_to_gateway(self, self_health: Dict[str, Any]):
        """Report health status to gateway"""
        try:
            report = {
                "reporter": self.agent_name,
                "self_health": self_health,
                "timestamp": datetime.now().isoformat(),
                "uptime": self.health_status["uptime"]
            }
            
            # Try to send to gateway
            response = requests.post(
                f"{self.gateway_url}/api/health-report",
                json=report,
                timeout=5
            )
            
            if response.status_code == 200:
                logger.info(f"✅ Health report sent to gateway")
            else:
                logger.warning(f"⚠️ Gateway returned {response.status_code}")
        
        except requests.exceptions.ConnectionError:
            logger.warning(f"⚠️ Gateway not available at {self.gateway_url}")
        except Exception as e:
            logger.error(f"❌ Failed to report to gateway: {e}")
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get current health status"""
        return self.health_status
    
    def force_check(self) -> Dict[str, Any]:
        """Force immediate health check"""
        logger.info(f"🔄 Forcing health check for {self.agent_name}")
        
        self_health = self._check_self_health()
        
        return {
            "self_health": self_health,
            "timestamp": datetime.now().isoformat()
        }


# Global instance
health_monitor = None


def initialize_health_monitor(agent_name: str, agent_port: int, gateway_url: str = "http://localhost:9000"):
    """Initialize and start health monitor"""
    global health_monitor
    
    health_monitor = HealthMonitor(agent_name, agent_port, gateway_url)
    health_monitor.start_monitoring()
    
    return health_monitor


def get_health_monitor() -> Optional[HealthMonitor]:
    """Get health monitor instance"""
    return health_monitor


if __name__ == "__main__":
    # Test health monitor
    print("🏥 Testing Health Monitor System...")
    
    monitor = initialize_health_monitor("test_agent", 8000)
    
    print("\n✅ Health monitor started. Press Ctrl+C to stop...")
    
    try:
        while True:
            time.sleep(10)
            status = monitor.get_health_status()
            print(f"\n📊 Current Status: {json.dumps(status, indent=2)}")
    
    except KeyboardInterrupt:
        print("\n🛑 Stopping health monitor...")
        monitor.stop_monitoring()
        print("✅ Health monitor stopped")

