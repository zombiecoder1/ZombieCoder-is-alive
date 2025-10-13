"""
Agent Client Service
Handles communication with agents including retry, timeout, circuit breaker, and fallback.
"""

import httpx
import yaml
import asyncio
import time
from typing import Dict, List, Optional, Any
from pathlib import Path
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class CircuitBreaker:
    """Circuit breaker for agent failure handling"""
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failures = defaultdict(int)
        self.last_failure_time = defaultdict(float)
        self.circuit_open = defaultdict(bool)
    
    def record_failure(self, agent_key: str):
        """Record a failure for an agent"""
        self.failures[agent_key] += 1
        self.last_failure_time[agent_key] = time.time()
        
        if self.failures[agent_key] >= self.failure_threshold:
            self.circuit_open[agent_key] = True
            logger.warning(f"Circuit breaker opened for agent: {agent_key}")
    
    def record_success(self, agent_key: str):
        """Record a success for an agent"""
        self.failures[agent_key] = 0
        self.circuit_open[agent_key] = False
    
    def is_available(self, agent_key: str) -> bool:
        """Check if agent is available (circuit not open)"""
        if not self.circuit_open[agent_key]:
            return True
        
        # Check if timeout has passed to retry
        time_since_failure = time.time() - self.last_failure_time[agent_key]
        if time_since_failure >= self.timeout:
            logger.info(f"Circuit breaker timeout passed for {agent_key}, allowing retry")
            self.failures[agent_key] = 0
            self.circuit_open[agent_key] = False
            return True
        
        return False


class AgentClient:
    """Client for communicating with agents"""
    
    def __init__(self, config_dir: str = "config/agents"):
        # Get orchestration root directory
        orchestration_root = Path(__file__).parent.parent
        self.config_dir = orchestration_root / config_dir
        self.agents = {}
        self.circuit_breaker = CircuitBreaker()
        self.load_agent_configs()
    
    def load_agent_configs(self):
        """Load all agent configurations"""
        try:
            for config_file in self.config_dir.glob("*.yaml"):
                with open(config_file, 'r', encoding='utf-8') as f:
                    agent_config = yaml.safe_load(f)
                    agent_key = agent_config['agent_key']
                    self.agents[agent_key] = agent_config
            logger.info(f"Loaded {len(self.agents)} agent configurations")
        except Exception as e:
            logger.error(f"Failed to load agent configs: {e}")
            raise
    
    def reload_configs(self):
        """Reload agent configurations (hot-reload)"""
        logger.info("Reloading agent configurations...")
        self.agents.clear()
        self.load_agent_configs()
    
    def get_agent_config(self, agent_key: str) -> Optional[Dict]:
        """Get configuration for a specific agent"""
        return self.agents.get(agent_key)
    
    def get_all_agents(self) -> Dict:
        """Get all agent configurations"""
        return self.agents
    
    async def check_health(self, agent_key: str) -> bool:
        """Check if agent is healthy"""
        agent_config = self.agents.get(agent_key)
        if not agent_config:
            return False
        
        try:
            host = agent_config['host']
            healthcheck = agent_config.get('healthcheck', '/health')
            url = f"{host}{healthcheck}"
            
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(url)
                return response.status_code == 200
        except Exception as e:
            logger.error(f"Health check failed for {agent_key}: {e}")
            return False
    
    async def call_agent(
        self,
        agent_key: str,
        payload: Dict[str, Any],
        stream: bool = False,
        retry_count: int = 2
    ) -> Dict[str, Any]:
        """
        Call an agent with retry and circuit breaker support
        
        Args:
            agent_key: Agent identifier
            payload: Request payload
            stream: Enable streaming response
            retry_count: Number of retries on failure
            
        Returns:
            Agent response dict
        """
        agent_config = self.agents.get(agent_key)
        if not agent_config:
            raise ValueError(f"Agent not found: {agent_key}")
        
        # Check circuit breaker
        if not self.circuit_breaker.is_available(agent_key):
            raise Exception(f"Circuit breaker open for agent: {agent_key}")
        
        # Get performance settings
        perf_settings = agent_config.get('performance', {})
        timeout = perf_settings.get('timeout', 30)
        max_retries = perf_settings.get('retry_count', retry_count)
        
        host = agent_config['host']
        endpoint = "/v1/chat/completions"  # OpenAI compatible
        url = f"{host}{endpoint}"
        
        # Attempt request with retries
        for attempt in range(max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    response = await client.post(
                        url,
                        json=payload,
                        headers={
                            "Content-Type": "application/json",
                            "Authorization": "Bearer orchestrator-token"
                        }
                    )
                    
                    if response.status_code == 200:
                        self.circuit_breaker.record_success(agent_key)
                        return response.json()
                    else:
                        logger.warning(
                            f"Agent {agent_key} returned {response.status_code}: {response.text}"
                        )
                        if attempt < max_retries:
                            await asyncio.sleep(1 * (attempt + 1))  # Exponential backoff
                        continue
                        
            except httpx.TimeoutException:
                logger.error(f"Timeout calling {agent_key} (attempt {attempt + 1})")
                if attempt < max_retries:
                    await asyncio.sleep(1 * (attempt + 1))
                continue
            except Exception as e:
                logger.error(f"Error calling {agent_key}: {e}")
                if attempt < max_retries:
                    await asyncio.sleep(1 * (attempt + 1))
                continue
        
        # All retries failed
        self.circuit_breaker.record_failure(agent_key)
        raise Exception(f"Failed to call agent {agent_key} after {max_retries} retries")
    
    async def call_with_fallback(
        self,
        primary_agent: str,
        fallback_agents: List[str],
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Call agent with automatic fallback to alternatives
        
        Args:
            primary_agent: Primary agent to try first
            fallback_agents: List of fallback agents in order
            payload: Request payload
            
        Returns:
            Agent response dict with metadata
        """
        agents_to_try = [primary_agent] + fallback_agents
        
        for agent_key in agents_to_try:
            if agent_key not in self.agents:
                continue
            
            try:
                logger.info(f"Attempting to call agent: {agent_key}")
                response = await self.call_agent(agent_key, payload)
                
                # Add metadata about which agent responded
                if isinstance(response, dict):
                    response['_agent_used'] = agent_key
                    response['_was_fallback'] = agent_key != primary_agent
                
                return response
                
            except Exception as e:
                logger.error(f"Agent {agent_key} failed: {e}")
                continue
        
        raise Exception(f"All agents failed: {agents_to_try}")
    
    async def get_agents_status(self) -> Dict[str, Any]:
        """Get status of all agents"""
        status = {}
        
        for agent_key, agent_config in self.agents.items():
            is_healthy = await self.check_health(agent_key)
            circuit_open = self.circuit_breaker.circuit_open[agent_key]
            failures = self.circuit_breaker.failures[agent_key]
            
            status[agent_key] = {
                'name': agent_config['name'],
                'host': agent_config['host'],
                'port': agent_config['port'],
                'healthy': is_healthy,
                'circuit_open': circuit_open,
                'failure_count': failures,
                'capabilities': agent_config.get('capabilities', [])
            }
        
        return status

    async def get_all_agent_profiles(self) -> Dict[str, Any]:
        """Fetch meta/profile info from all agent /api/status endpoints."""
        profiles = {}
        for agent_key, config in self.agents.items():
            try:
                host = config.get('host')
                url = f"{host}/api/status"
                async with httpx.AsyncClient(timeout=5.0) as client:
                    resp = await client.get(url)
                    if resp.status_code == 200 and resp.json().get("metadata"):
                        profiles[agent_key] = resp.json()["metadata"]
                    else:
                        profiles[agent_key] = {"error": "No metadata"}
            except Exception as e:
                profiles[agent_key] = {"error": str(e)}
        return profiles


# Singleton instance
_client = None

def get_agent_client() -> AgentClient:
    """Get or create agent client singleton"""
    global _client
    if _client is None:
        _client = AgentClient()
    return _client

