"""
Connection Pool Monitoring System for ZombieCoder Gateway
Monitors HTTP connection pools, keep-alive status, and performance metrics
"""

import asyncio
import time
import json
import psutil
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import aiohttp
import logging
from collections import defaultdict, deque
import threading
import gc

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.setLevel(logging.ERROR)

@dataclass
class ConnectionStats:
    """Connection statistics for monitoring"""
    total_connections: int = 0
    active_connections: int = 0
    idle_connections: int = 0
    closed_connections: int = 0
    connection_errors: int = 0
    keep_alive_connections: int = 0
    max_connections: int = 100
    connection_timeout: float = 30.0
    keep_alive_timeout: float = 60.0
    last_activity: Optional[datetime] = None
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

@dataclass
class PoolMetrics:
    """Pool performance metrics"""
    requests_per_second: float = 0.0
    avg_response_time: float = 0.0
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    timeout_requests: int = 0
    connection_errors: int = 0
    memory_usage_mb: float = 0.0
    memory_percent: float = 0.0
    cpu_usage_percent: float = 0.0
    last_updated: datetime = None
    
    def __post_init__(self):
        if self.last_updated is None:
            self.last_updated = datetime.now()

class ConnectionPoolMonitor:
    """Monitor HTTP connection pools and performance"""
    
    def __init__(self, gateway_url: str = "http://localhost:8001"):
        self.gateway_url = gateway_url
        self.connection_stats = ConnectionStats()
        self.pool_metrics = PoolMetrics()
        self.request_history = deque(maxlen=1000)  # Keep last 1000 requests
        self.connection_history = deque(maxlen=500)  # Keep last 500 connection events
        self.monitoring = False
        self.monitor_task: Optional[asyncio.Task] = None
        
        # Performance tracking
        self.response_times = deque(maxlen=100)  # Keep last 100 response times
        self.error_counts = defaultdict(int)
        self.agent_performance = defaultdict(lambda: {
            "requests": 0,
            "avg_response_time": 0.0,
            "errors": 0,
            "last_request": None
        })
        
        # Connection pool configuration - Ultra optimized for memory
        self.connector_config = {
            "limit": 10,  # Minimal total connection limit
            "limit_per_host": 3,  # Minimal per-host connection limit
            "ttl_dns_cache": 30,  # Minimal DNS cache TTL
            "use_dns_cache": False,  # Disable DNS cache to save memory
            "enable_cleanup_closed": True,
            "force_close": True,  # Force close to save memory
            "ssl": False  # Disable SSL for local connections
        }
        
        # Create connector with monitoring (will be created in start_monitoring)
        self.connector: Optional[aiohttp.TCPConnector] = None
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def start_monitoring(self):
        """Start connection pool monitoring"""
        if self.monitoring:
            return
        
        self.monitoring = True
        logger.info("🔍 Starting connection pool monitoring...")
        
        # Create connector and session
        self.connector = aiohttp.TCPConnector(**self.connector_config)
        self.session = aiohttp.ClientSession(
            connector=self.connector,
            timeout=aiohttp.ClientTimeout(total=30)
        )
        
        # Start monitoring task
        self.monitor_task = asyncio.create_task(self._monitoring_loop())
        logger.info("✅ Connection pool monitoring started")
    
    async def stop_monitoring(self):
        """Stop connection pool monitoring"""
        if not self.monitoring:
            return
        
        self.monitoring = False
        logger.info("🛑 Stopping connection pool monitoring...")
        
        if self.monitor_task:
            self.monitor_task.cancel()
            try:
                await self.monitor_task
            except asyncio.CancelledError:
                pass
        
        if self.session:
            await self.session.close()
        
        logger.info("✅ Connection pool monitoring stopped")
    
    async def _monitoring_loop(self):
        """Main monitoring loop"""
        logger.info("🔄 Monitoring loop started")
        
        while self.monitoring:
            try:
                await self._collect_metrics()
                await self._update_connection_stats()
                await self._check_pool_health()
                await asyncio.sleep(5)  # Monitor every 5 seconds
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in monitoring loop: {str(e)}")
                await asyncio.sleep(5)
        
        logger.info("🛑 Monitoring loop stopped")
    
    async def _collect_metrics(self):
        """Collect system and connection metrics"""
        try:
            # System metrics
            memory_info = psutil.virtual_memory()
            cpu_percent = psutil.cpu_percent(interval=1)
            
            self.pool_metrics.memory_usage_mb = memory_info.used / 1024 / 1024
            # also store memory percent to make threshold machine-independent
            self.pool_metrics.memory_percent = memory_info.percent
            self.pool_metrics.cpu_usage_percent = cpu_percent
            
            # Connection pool metrics
            if self.connector:
                # Get connection pool size (approximate)
                self.connection_stats.total_connections = len(self.connector._conns)
                self.connection_stats.active_connections = sum(
                    len(conns) for conns in self.connector._conns.values()
                )
            
            # Calculate requests per second
            now = datetime.now()
            recent_requests = [
                req for req in self.request_history
                if now - req["timestamp"] < timedelta(seconds=60)
            ]
            self.pool_metrics.requests_per_second = len(recent_requests) / 60.0
            
            # Calculate average response time
            if self.response_times:
                self.pool_metrics.avg_response_time = sum(self.response_times) / len(self.response_times)
            
            self.pool_metrics.last_updated = now
            
        except Exception as e:
            logger.error(f"Error collecting metrics: {str(e)}")
    
    async def _update_connection_stats(self):
        """Update connection statistics"""
        try:
            # Update keep-alive connections
            if self.connector:
                keep_alive_count = 0
                for host_conns in self.connector._conns.values():
                    for conn in host_conns:
                        if hasattr(conn, '_keepalive') and conn._keepalive:
                            keep_alive_count += 1
                
                self.connection_stats.keep_alive_connections = keep_alive_count
                self.connection_stats.idle_connections = self.connection_stats.total_connections - self.connection_stats.active_connections
            
            self.connection_stats.last_activity = datetime.now()
            
        except Exception as e:
            logger.error(f"Error updating connection stats: {str(e)}")
    
    async def _check_pool_health(self):
        """Check connection pool health and detect issues"""
        try:
            # Check for connection leaks
            if self.connection_stats.total_connections > self.connection_stats.max_connections * 0.9:
                logger.debug(f"⚠️ High connection count: {self.connection_stats.total_connections}/{self.connection_stats.max_connections}")
            
            # Check for high error rate
            total_requests = self.pool_metrics.total_requests
            if total_requests > 0:
                error_rate = (self.pool_metrics.failed_requests + self.pool_metrics.connection_errors) / total_requests
                if error_rate > 0.1:  # 10% error rate
                    logger.debug(f"⚠️ High error rate: {error_rate:.2%}")
            
            # Check for memory leaks using percent (avoid machine-specific MB thresholds)
            if self.pool_metrics.memory_percent > 85.0:  # warn only if >85% used
                logger.debug(f"⚠️ High memory usage: {self.pool_metrics.memory_usage_mb:.1f}MB ({self.pool_metrics.memory_percent:.1f}%)")
            
            # Check for slow responses
            if self.pool_metrics.avg_response_time > 5.0:  # 5 second threshold
                logger.debug(f"⚠️ Slow average response time: {self.pool_metrics.avg_response_time:.2f}s")
            
        except Exception as e:
            logger.error(f"Error checking pool health: {str(e)}")
    
    async def make_request(self, endpoint: str, payload: Dict[str, Any], agent: str = "unknown", headers: Dict[str, str] | None = None) -> Dict[str, Any]:
        """Make a monitored request"""
        start_time = time.time()
        request_id = f"req_{int(time.time() * 1000)}"
        
        try:
            if not self.session:
                raise Exception("Session not initialized")
            
            # Build target URL (endpoint can be full URL or path)
            if isinstance(endpoint, str) and endpoint.startswith("http://") or (isinstance(endpoint, str) and endpoint.startswith("https://")):
                url = endpoint
            else:
                url = f"{self.gateway_url}{endpoint}"

            # Default headers if not provided
            if headers is None:
                headers = {"Authorization": "Bearer test-token"}

            # Record request start
            request_record = {
                "id": request_id,
                "agent": agent,
                "endpoint": endpoint,
                "timestamp": datetime.now(),
                "start_time": start_time
            }
            self.request_history.append(request_record)
            self.pool_metrics.total_requests += 1
            
            # Make the request
            async with self.session.post(
                url,
                json=payload,
                headers=headers
            ) as response:
                response_time = time.time() - start_time
                self.response_times.append(response_time)
                
                # Update agent performance
                agent_perf = self.agent_performance[agent]
                agent_perf["requests"] += 1
                agent_perf["last_request"] = datetime.now()
                
                if agent_perf["avg_response_time"] == 0:
                    agent_perf["avg_response_time"] = response_time
                else:
                    agent_perf["avg_response_time"] = (agent_perf["avg_response_time"] + response_time) / 2
                
                if response.status == 200:
                    self.pool_metrics.successful_requests += 1
                    result = await response.json()
                    
                    # Update request record
                    request_record["status"] = "success"
                    request_record["response_time"] = response_time
                    request_record["response_size"] = len(str(result))
                    
                    return result
                else:
                    self.pool_metrics.failed_requests += 1
                    agent_perf["errors"] += 1
                    self.error_counts[f"http_{response.status}"] += 1
                    
                    request_record["status"] = "failed"
                    request_record["response_time"] = response_time
                    request_record["error"] = f"HTTP {response.status}"
                    
                    raise Exception(f"HTTP {response.status}: {await response.text()}")
                    
        except asyncio.TimeoutError:
            self.pool_metrics.timeout_requests += 1
            self.error_counts["timeout"] += 1
            self.agent_performance[agent]["errors"] += 1
            
            request_record["status"] = "timeout"
            request_record["response_time"] = time.time() - start_time
            request_record["error"] = "timeout"
            
            raise Exception("Request timeout")
            
        except Exception as e:
            self.pool_metrics.connection_errors += 1
            self.connection_stats.connection_errors += 1
            self.error_counts["connection_error"] += 1
            self.agent_performance[agent]["errors"] += 1
            
            request_record["status"] = "error"
            request_record["response_time"] = time.time() - start_time
            request_record["error"] = str(e)
            
            raise e
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """Get current connection statistics"""
        return {
            "connection_pool": asdict(self.connection_stats),
            "pool_metrics": asdict(self.pool_metrics),
            "connector_config": self.connector_config,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get detailed performance report"""
        # Calculate success rate
        total_requests = self.pool_metrics.total_requests
        success_rate = 0.0
        if total_requests > 0:
            success_rate = self.pool_metrics.successful_requests / total_requests
        
        # Get top error types
        top_errors = sorted(self.error_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Get agent performance summary
        agent_summary = {}
        for agent, perf in self.agent_performance.items():
            if perf["requests"] > 0:
                agent_summary[agent] = {
                    "requests": perf["requests"],
                    "avg_response_time": perf["avg_response_time"],
                    "error_rate": perf["errors"] / perf["requests"],
                    "last_request": perf["last_request"].isoformat() if perf["last_request"] else None
                }
        
        return {
            "overall_metrics": {
                "total_requests": total_requests,
                "success_rate": f"{success_rate:.2%}",
                "avg_response_time": self.pool_metrics.avg_response_time,
                "requests_per_second": self.pool_metrics.requests_per_second,
                "memory_usage_mb": self.pool_metrics.memory_usage_mb,
                "cpu_usage_percent": self.pool_metrics.cpu_usage_percent
            },
            "connection_pool": {
                "total_connections": self.connection_stats.total_connections,
                "active_connections": self.connection_stats.active_connections,
                "idle_connections": self.connection_stats.idle_connections,
                "keep_alive_connections": self.connection_stats.keep_alive_connections,
                "connection_errors": self.connection_stats.connection_errors,
                "pool_utilization": f"{(self.connection_stats.total_connections / self.connection_stats.max_connections) * 100:.1f}%"
            },
            "error_analysis": {
                "top_errors": top_errors,
                "total_errors": sum(self.error_counts.values()),
                "error_rate": f"{sum(self.error_counts.values()) / max(total_requests, 1) * 100:.2f}%"
            },
            "agent_performance": agent_summary,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get overall health status"""
        health_score = 100
        issues = []
        
        # Check connection pool utilization
        pool_utilization = self.connection_stats.total_connections / self.connection_stats.max_connections
        if pool_utilization > 0.9:
            health_score -= 20
            issues.append("High connection pool utilization")
        elif pool_utilization > 0.7:
            health_score -= 10
            issues.append("Moderate connection pool utilization")
        
        # Check error rate
        total_requests = self.pool_metrics.total_requests
        if total_requests > 0:
            error_rate = (self.pool_metrics.failed_requests + self.pool_metrics.connection_errors) / total_requests
            if error_rate > 0.1:
                health_score -= 30
                issues.append("High error rate")
            elif error_rate > 0.05:
                health_score -= 15
                issues.append("Moderate error rate")
        
        # Check response time
        if self.pool_metrics.avg_response_time > 5.0:
            health_score -= 20
            issues.append("Slow response times")
        elif self.pool_metrics.avg_response_time > 2.0:
            health_score -= 10
            issues.append("Moderate response times")
        
        # Check memory usage
        if self.pool_metrics.memory_usage_mb > 500:
            health_score -= 15
            issues.append("High memory usage")
        
        # Determine health status
        if health_score >= 90:
            status = "excellent"
        elif health_score >= 70:
            status = "good"
        elif health_score >= 50:
            status = "fair"
        else:
            status = "poor"
        
        return {
            "status": status,
            "health_score": max(0, health_score),
            "issues": issues,
            "monitoring_active": self.monitoring,
            "timestamp": datetime.now().isoformat()
        }

# Global connection pool monitor
connection_monitor = ConnectionPoolMonitor()

async def main():
    """Main function to demonstrate connection pool monitoring"""
    print("🚀 Starting ZombieCoder Connection Pool Monitor")
    print("=" * 50)
    
    # Start monitoring
    await connection_monitor.start_monitoring()
    
    # Make some test requests
    print("\n📡 Making test requests...")
    
    test_requests = [
        ("http://127.0.0.1:8002/v1/chat/completions", {"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": "Hello"}]}, "bengali_nlp"),
        ("http://127.0.0.1:8003/v1/chat/completions", {"model": "gpt-4", "messages": [{"role": "user", "content": "Generate code"}]}, "code_generation"),
        ("http://127.0.0.1:8001/health", {}, "health_check"),
    ]
    
    for endpoint, payload, agent in test_requests:
        try:
            result = await connection_monitor.make_request(endpoint, payload, agent)
            print(f"✅ Request to {endpoint} successful")
        except Exception as e:
            print(f"❌ Request to {endpoint} failed: {str(e)}")
        
        await asyncio.sleep(1)
    
    # Show monitoring results
    print("\n📊 Connection Pool Statistics:")
    stats = connection_monitor.get_connection_stats()
    print(f"Total Connections: {stats['connection_pool']['total_connections']}")
    print(f"Active Connections: {stats['connection_pool']['active_connections']}")
    print(f"Keep-Alive Connections: {stats['connection_pool']['keep_alive_connections']}")
    print(f"Connection Errors: {stats['connection_pool']['connection_errors']}")
    
    print(f"\n📈 Performance Metrics:")
    print(f"Total Requests: {stats['pool_metrics']['total_requests']}")
    print(f"Successful Requests: {stats['pool_metrics']['successful_requests']}")
    print(f"Failed Requests: {stats['pool_metrics']['failed_requests']}")
    print(f"Average Response Time: {stats['pool_metrics']['avg_response_time']:.2f}s")
    print(f"Requests per Second: {stats['pool_metrics']['requests_per_second']:.2f}")
    print(f"Memory Usage: {stats['pool_metrics']['memory_usage_mb']:.1f}MB")
    print(f"CPU Usage: {stats['pool_metrics']['cpu_usage_percent']:.1f}%")
    
    # Show health status
    print("\n🏥 Health Status:")
    health = connection_monitor.get_health_status()
    print(f"Status: {health['status'].upper()}")
    print(f"Health Score: {health['health_score']}/100")
    if health['issues']:
        print("Issues:")
        for issue in health['issues']:
            print(f"  - {issue}")
    else:
        print("No issues detected")
    
    # Show detailed performance report
    print("\n📋 Detailed Performance Report:")
    report = connection_monitor.get_performance_report()
    print(f"Success Rate: {report['overall_metrics']['success_rate']}")
    print(f"Pool Utilization: {report['connection_pool']['pool_utilization']}")
    print(f"Error Rate: {report['error_analysis']['error_rate']}")
    
    if report['agent_performance']:
        print("\n🤖 Agent Performance:")
        for agent, perf in report['agent_performance'].items():
            print(f"  {agent}: {perf['requests']} requests, {perf['avg_response_time']:.2f}s avg, {perf['error_rate']:.2%} error rate")
    
    # Stop monitoring
    await connection_monitor.stop_monitoring()
    print("\n✅ Connection pool monitoring demonstration completed!")

if __name__ == "__main__":
    asyncio.run(main())
