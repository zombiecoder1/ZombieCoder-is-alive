#!/usr/bin/env python3
"""
Real-time Memory Monitor for ZombieCoder Agents
Monitors individual agent memory usage
"""

import psutil
import time
import logging
import asyncio
import aiohttp
from typing import Dict, List, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class AgentMemoryMonitor:
    def __init__(self):
        self.agents = {
            "bengali_nlp": {"port": 8002, "max_memory": 512},
            "code_generation": {"port": 8003, "max_memory": 512},
            "code_review": {"port": 8004, "max_memory": 256},
            "documentation": {"port": 8005, "max_memory": 256},
            "testing": {"port": 8006, "max_memory": 256},
            "deployment": {"port": 8007, "max_memory": 256},
            "voice_processor": {"port": 8014, "max_memory": 256}
        }
        
        self.monitoring = False
        self.memory_history = []
        
    def get_agent_process(self, agent_name: str) -> psutil.Process:
        """Get process for specific agent"""
        port = self.agents[agent_name]["port"]
        
        for proc in psutil.process_iter(['pid', 'name', 'connections']):
            try:
                if proc.info['name'] == 'python':
                    connections = proc.connections()
                    for conn in connections:
                        if hasattr(conn, 'laddr') and conn.laddr.port == port:
                            return proc
            except (psutil.NoSuchProcess, psutil.AccessDenied, AttributeError):
                continue
        return None
    
    def get_agent_memory(self, agent_name: str) -> Dict[str, Any]:
        """Get memory info for specific agent"""
        proc = self.get_agent_process(agent_name)
        if proc:
            try:
                memory_info = proc.memory_info()
                memory_mb = memory_info.rss / 1024 / 1024
                max_memory = self.agents[agent_name]["max_memory"]
                
                return {
                    "agent": agent_name,
                    "pid": proc.pid,
                    "memory_mb": round(memory_mb, 2),
                    "max_memory_mb": max_memory,
                    "memory_percent": round((memory_mb / max_memory) * 100, 2),
                    "status": "healthy" if memory_mb < max_memory else "overloaded",
                    "timestamp": datetime.now().isoformat()
                }
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        return {
            "agent": agent_name,
            "pid": None,
            "memory_mb": 0,
            "max_memory_mb": self.agents[agent_name]["max_memory"],
            "memory_percent": 0,
            "status": "not_found",
            "timestamp": datetime.now().isoformat()
        }
    
    def get_all_agents_memory(self) -> Dict[str, Any]:
        """Get memory info for all agents"""
        agents_memory = {}
        total_memory = 0
        healthy_agents = 0
        
        for agent_name in self.agents.keys():
            memory_info = self.get_agent_memory(agent_name)
            agents_memory[agent_name] = memory_info
            
            if memory_info["memory_mb"] > 0:
                total_memory += memory_info["memory_mb"]
                if memory_info["status"] == "healthy":
                    healthy_agents += 1
        
        system_memory = psutil.virtual_memory()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "agents": agents_memory,
            "summary": {
                "total_agents": len(self.agents),
                "healthy_agents": healthy_agents,
                "total_memory_mb": round(total_memory, 2),
                "system_memory_mb": round(system_memory.used / 1024 / 1024, 2),
                "system_memory_percent": system_memory.percent,
                "system_available_mb": round(system_memory.available / 1024 / 1024, 2)
            }
        }
    
    def check_memory_alerts(self) -> List[str]:
        """Check for memory alerts"""
        alerts = []
        memory_info = self.get_all_agents_memory()
        
        # Check individual agents
        for agent_name, agent_info in memory_info["agents"].items():
            if agent_info["status"] == "overloaded":
                alerts.append(f"⚠️ {agent_name}: {agent_info['memory_mb']}MB (Limit: {agent_info['max_memory_mb']}MB)")
            elif agent_info["memory_percent"] > 80:
                alerts.append(f"🔶 {agent_name}: {agent_info['memory_percent']}% memory usage")
        
        # Check system memory
        system_percent = memory_info["summary"]["system_memory_percent"]
        if system_percent > 90:
            alerts.append(f"🚨 System memory: {system_percent}% (Critical)")
        elif system_percent > 80:
            alerts.append(f"⚠️ System memory: {system_percent}% (High)")
        
        return alerts
    
    async def start_monitoring(self, interval: int = 30):
        """Start continuous monitoring"""
        self.monitoring = True
        logger.info("🔍 Starting agent memory monitoring...")
        
        while self.monitoring:
            try:
                memory_info = self.get_all_agents_memory()
                alerts = self.check_memory_alerts()
                
                # Log summary
                summary = memory_info["summary"]
                logger.info(f"📊 Memory Status: {summary['healthy_agents']}/{summary['total_agents']} agents healthy, "
                           f"Total: {summary['total_memory_mb']}MB, System: {summary['system_memory_percent']}%")
                
                # Log alerts
                if alerts:
                    for alert in alerts:
                        logger.warning(alert)
                
                # Store history (keep last 10 entries)
                self.memory_history.append(memory_info)
                if len(self.memory_history) > 10:
                    self.memory_history.pop(0)
                
                await asyncio.sleep(interval)
                
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                await asyncio.sleep(interval)
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        logger.info("🛑 Memory monitoring stopped")
    
    def get_memory_report(self) -> Dict[str, Any]:
        """Get comprehensive memory report"""
        current = self.get_all_agents_memory()
        alerts = self.check_memory_alerts()
        
        return {
            "current_status": current,
            "alerts": alerts,
            "history": self.memory_history[-5:] if self.memory_history else [],
            "monitoring_active": self.monitoring
        }

# Global instance
memory_monitor = AgentMemoryMonitor()

async def main():
    """Main monitoring function"""
    monitor = AgentMemoryMonitor()
    
    # Get initial status
    print("🔍 ZombieCoder Agent Memory Monitor")
    print("=" * 50)
    
    memory_info = monitor.get_all_agents_memory()
    summary = memory_info["summary"]
    
    print(f"📊 System Status:")
    print(f"   Total Agents: {summary['total_agents']}")
    print(f"   Healthy Agents: {summary['healthy_agents']}")
    print(f"   Total Memory: {summary['total_memory_mb']}MB")
    print(f"   System Memory: {summary['system_memory_percent']}%")
    print()
    
    print("🤖 Individual Agent Status:")
    for agent_name, agent_info in memory_info["agents"].items():
        status_icon = "✅" if agent_info["status"] == "healthy" else "❌" if agent_info["status"] == "overloaded" else "❓"
        print(f"   {status_icon} {agent_name}: {agent_info['memory_mb']}MB ({agent_info['memory_percent']}%)")
    
    # Check alerts
    alerts = monitor.check_memory_alerts()
    if alerts:
        print("\n⚠️ Alerts:")
        for alert in alerts:
            print(f"   {alert}")
    else:
        print("\n✅ No memory alerts")
    
    # Start continuous monitoring
    print(f"\n🔄 Starting continuous monitoring (30s intervals)...")
    await monitor.start_monitoring(30)

if __name__ == "__main__":
    asyncio.run(main())

