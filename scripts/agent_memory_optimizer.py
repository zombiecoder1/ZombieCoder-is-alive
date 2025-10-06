#!/usr/bin/env python3
"""
Agent Memory Optimizer
Optimizes individual agent memory usage
"""

import psutil
import logging
import asyncio
import aiohttp
from typing import Dict, Any
import gc

logger = logging.getLogger(__name__)

class AgentMemoryOptimizer:
    def __init__(self):
        self.agent_configs = {
            "bengali_nlp": {
                "port": 8002,
                "max_memory_mb": 512,  # 512MB limit
                "worker_processes": 1,  # Single worker
                "timeout": 10
            },
            "code_generation": {
                "port": 8003,
                "max_memory_mb": 512,
                "worker_processes": 1,
                "timeout": 10
            },
            "code_review": {
                "port": 8004,
                "max_memory_mb": 256,  # Smaller limit
                "worker_processes": 1,
                "timeout": 8
            },
            "documentation": {
                "port": 8005,
                "max_memory_mb": 256,
                "worker_processes": 1,
                "timeout": 8
            },
            "testing": {
                "port": 8006,
                "max_memory_mb": 256,
                "worker_processes": 1,
                "timeout": 8
            },
            "deployment": {
                "port": 8007,
                "max_memory_mb": 256,
                "worker_processes": 1,
                "timeout": 8
            },
            "voice_processor": {
                "port": 8014,
                "max_memory_mb": 256,
                "worker_processes": 1,
                "timeout": 8
            }
        }
        
    async def check_agent_memory(self, agent_name: str) -> Dict[str, Any]:
        """Check memory usage of specific agent"""
        config = self.agent_configs[agent_name]
        port = config["port"]
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"http://localhost:{port}/health", timeout=5) as response:
                    if response.status == 200:
                        # Get process memory usage
                        for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
                            try:
                                if proc.info['name'] == 'python':
                                    # Check if this process is using the port
                                    connections = proc.connections()
                                    for conn in connections:
                                        if conn.laddr.port == port:
                                            memory_mb = proc.info['memory_info'].rss / 1024 / 1024
                                            return {
                                                "agent": agent_name,
                                                "port": port,
                                                "memory_mb": round(memory_mb, 2),
                                                "max_memory_mb": config["max_memory_mb"],
                                                "status": "healthy" if memory_mb < config["max_memory_mb"] else "overloaded",
                                                "pid": proc.info['pid']
                                            }
                            except (psutil.NoSuchProcess, psutil.AccessDenied):
                                continue
                        
                        return {
                            "agent": agent_name,
                            "port": port,
                            "memory_mb": 0,
                            "max_memory_mb": config["max_memory_mb"],
                            "status": "not_found",
                            "pid": None
                        }
                    else:
                        return {
                            "agent": agent_name,
                            "port": port,
                            "memory_mb": 0,
                            "max_memory_mb": config["max_memory_mb"],
                            "status": "unhealthy",
                            "pid": None
                        }
        except Exception as e:
            return {
                "agent": agent_name,
                "port": port,
                "memory_mb": 0,
                "max_memory_mb": config["max_memory_mb"],
                "status": f"error: {str(e)}",
                "pid": None
            }
    
    async def get_all_agents_memory(self) -> Dict[str, Any]:
        """Get memory usage of all agents"""
        results = {}
        total_memory = 0
        
        for agent_name in self.agent_configs.keys():
            result = await self.check_agent_memory(agent_name)
            results[agent_name] = result
            if result["memory_mb"] > 0:
                total_memory += result["memory_mb"]
        
        return {
            "agents": results,
            "total_memory_mb": round(total_memory, 2),
            "system_memory_mb": round(psutil.virtual_memory().used / 1024 / 1024, 2),
            "system_memory_percent": psutil.virtual_memory().percent
        }
    
    async def optimize_agent_memory(self, agent_name: str) -> bool:
        """Optimize memory for specific agent"""
        config = self.agent_configs[agent_name]
        
        # Force garbage collection
        gc.collect()
        
        # Check if agent is overloaded
        memory_info = await self.check_agent_memory(agent_name)
        
        if memory_info["status"] == "overloaded":
            logger.warning(f"Agent {agent_name} is overloaded: {memory_info['memory_mb']}MB")
            return False
        
        return True

# Global instance
memory_optimizer = AgentMemoryOptimizer()

