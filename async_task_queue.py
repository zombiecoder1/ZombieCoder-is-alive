"""
Async Task Queue System for ZombieCoder Gateway
Implements RabbitMQ/Redis-like queue for agent request management
"""

import asyncio
import json
import time
import uuid
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import logging
import heapq
from collections import defaultdict, deque

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TaskPriority(Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4

class TaskStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class Task:
    id: str
    agent: str
    query: str
    priority: TaskPriority
    status: TaskStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    timeout: int = 30
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "agent": self.agent,
            "query": self.query,
            "priority": self.priority.value,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "result": self.result,
            "error": self.error,
            "retry_count": self.retry_count,
            "max_retries": self.max_retries,
            "timeout": self.timeout
        }

class AgentQueue:
    """Individual queue for each agent"""
    
    def __init__(self, agent_name: str, max_concurrent: int = 3):
        self.agent_name = agent_name
        self.max_concurrent = max_concurrent
        self.pending_tasks = []  # Priority queue (heapq)
        self.processing_tasks: Dict[str, Task] = {}
        self.completed_tasks: deque = deque(maxlen=10)  # Minimal completed tasks history
        self.failed_tasks: deque = deque(maxlen=5)  # Minimal failed tasks history
        self.stats = {
            "total_processed": 0,
            "total_failed": 0,
            "avg_processing_time": 0,
            "current_load": 0,
            "last_activity": None
        }
    
    def add_task(self, task: Task):
        """Add task to priority queue"""
        heapq.heappush(self.pending_tasks, (task.priority.value, task.created_at, task))
        logger.info(f"📥 Added task {task.id} to {self.agent_name} queue (Priority: {task.priority.name})")
    
    def get_next_task(self) -> Optional[Task]:
        """Get next task from queue"""
        if not self.pending_tasks or len(self.processing_tasks) >= self.max_concurrent:
            return None
        
        _, _, task = heapq.heappop(self.pending_tasks)
        return task
    
    def start_processing(self, task: Task):
        """Mark task as processing"""
        task.status = TaskStatus.PROCESSING
        task.started_at = datetime.now()
        self.processing_tasks[task.id] = task
        self.stats["current_load"] = len(self.processing_tasks)
        self.stats["last_activity"] = datetime.now()
        logger.info(f"🔄 Started processing task {task.id} in {self.agent_name}")
    
    def complete_task(self, task: Task, result: Dict[str, Any]):
        """Mark task as completed"""
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.now()
        task.result = result
        
        # Remove from processing and add to completed
        if task.id in self.processing_tasks:
            del self.processing_tasks[task.id]
        
        self.completed_tasks.append(task)
        self.stats["total_processed"] += 1
        self.stats["current_load"] = len(self.processing_tasks)
        
        # Update average processing time
        if task.started_at:
            processing_time = (task.completed_at - task.started_at).total_seconds()
            if self.stats["avg_processing_time"] == 0:
                self.stats["avg_processing_time"] = processing_time
            else:
                self.stats["avg_processing_time"] = (self.stats["avg_processing_time"] + processing_time) / 2
        
        logger.info(f"✅ Completed task {task.id} in {self.agent_name}")
    
    def fail_task(self, task: Task, error: str):
        """Mark task as failed"""
        task.error = error
        task.retry_count += 1
        
        if task.retry_count < task.max_retries:
            # Retry the task
            task.status = TaskStatus.PENDING
            task.started_at = None
            task.completed_at = None
            task.error = None
            heapq.heappush(self.pending_tasks, (task.priority.value, task.created_at, task))
            logger.info(f"🔄 Retrying task {task.id} in {self.agent_name} (Attempt {task.retry_count + 1})")
        else:
            # Max retries reached, mark as failed
            task.status = TaskStatus.FAILED
            task.completed_at = datetime.now()
            
            if task.id in self.processing_tasks:
                del self.processing_tasks[task.id]
            
            self.failed_tasks.append(task)
            self.stats["total_failed"] += 1
            self.stats["current_load"] = len(self.processing_tasks)
            logger.error(f"❌ Failed task {task.id} in {self.agent_name} after {task.max_retries} retries")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        return {
            "agent": self.agent_name,
            "pending_count": len(self.pending_tasks),
            "processing_count": len(self.processing_tasks),
            "completed_count": len(self.completed_tasks),
            "failed_count": len(self.failed_tasks),
            "max_concurrent": self.max_concurrent,
            "current_load": self.stats["current_load"],
            "load_percentage": (self.stats["current_load"] / self.max_concurrent) * 100,
            **self.stats
        }

class TaskQueueManager:
    """Main task queue manager"""
    
    def __init__(self):
        self.agent_queues: Dict[str, AgentQueue] = {}
        self.task_handlers: Dict[str, Callable] = {}
        self.running = False
        self.worker_tasks: List[asyncio.Task] = []
        
        # Initialize agent queues
        self._initialize_agent_queues()
    
    def _initialize_agent_queues(self):
        """Initialize queues for all agents"""
        agents = [
            "bengali_nlp",
            "code_generation", 
            "code_review",
            "testing",
            "deployment",
            "documentation",
            "voice_processor"
        ]
        
        for agent in agents:
            # Lower concurrency limits to reduce memory footprint
            # Heavy agents: bengali_nlp, code_generation -> 2 -> lower to 1
            # Others: default 2 -> lower to 1
            if agent in ["bengali_nlp", "code_generation"]:
                max_concurrent = 1
            else:
                max_concurrent = 1
            self.agent_queues[agent] = AgentQueue(agent, max_concurrent)
            logger.info(f"📋 Initialized queue for {agent} (max concurrent: {max_concurrent})")
    
    def register_handler(self, agent: str, handler: Callable):
        """Register task handler for an agent"""
        self.task_handlers[agent] = handler
        logger.info(f"🔧 Registered handler for {agent}")
    
    async def add_task(self, agent: str, query: str, priority: TaskPriority = TaskPriority.NORMAL) -> str:
        """Add a new task to the queue"""
        task_id = str(uuid.uuid4())
        task = Task(
            id=task_id,
            agent=agent,
            query=query,
            priority=priority,
            status=TaskStatus.PENDING,
            created_at=datetime.now()
        )
        
        if agent not in self.agent_queues:
            raise ValueError(f"Unknown agent: {agent}")
        
        self.agent_queues[agent].add_task(task)
        return task_id
    
    async def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific task"""
        for queue in self.agent_queues.values():
            # Check pending tasks
            for _, _, task in queue.pending_tasks:
                if task.id == task_id:
                    return task.to_dict()
            
            # Check processing tasks
            if task_id in queue.processing_tasks:
                return queue.processing_tasks[task_id].to_dict()
            
            # Check completed tasks
            for task in queue.completed_tasks:
                if task.id == task_id:
                    return task.to_dict()
            
            # Check failed tasks
            for task in queue.failed_tasks:
                if task.id == task_id:
                    return task.to_dict()
        
        return None
    
    async def start_workers(self):
        """Start worker tasks for each agent"""
        if self.running:
            return
        
        self.running = True
        logger.info("🚀 Starting task queue workers...")
        
        for agent, queue in self.agent_queues.items():
            if agent in self.task_handlers:
                worker_task = asyncio.create_task(self._worker_loop(agent, queue))
                self.worker_tasks.append(worker_task)
                logger.info(f"👷 Started worker for {agent}")
    
    async def stop_workers(self):
        """Stop all worker tasks"""
        if not self.running:
            return
        
        self.running = False
        logger.info("🛑 Stopping task queue workers...")
        
        for task in self.worker_tasks:
            task.cancel()
        
        await asyncio.gather(*self.worker_tasks, return_exceptions=True)
        self.worker_tasks.clear()
        logger.info("✅ All workers stopped")
    
    async def _worker_loop(self, agent: str, queue: AgentQueue):
        """Worker loop for processing tasks"""
        logger.info(f"🔄 Worker loop started for {agent}")
        
        while self.running:
            try:
                # Get next task
                task = queue.get_next_task()
                if not task:
                    await asyncio.sleep(0.1)  # Short sleep if no tasks
                    continue
                
                # Start processing
                queue.start_processing(task)
                
                # Process the task
                if agent in self.task_handlers:
                    try:
                        result = await self.task_handlers[agent](task.query)
                        queue.complete_task(task, result)
                    except Exception as e:
                        queue.fail_task(task, str(e))
                else:
                    # Default handler - just echo the query
                    result = {"response": f"Processed by {agent}: {task.query}"}
                    queue.complete_task(task, result)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in worker loop for {agent}: {str(e)}")
                await asyncio.sleep(1)
        
        logger.info(f"🛑 Worker loop stopped for {agent}")
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get statistics for all queues"""
        stats = {
            "total_queues": len(self.agent_queues),
            "running": self.running,
            "active_workers": len(self.worker_tasks),
            "queues": {}
        }
        
        for agent, queue in self.agent_queues.items():
            stats["queues"][agent] = queue.get_stats()
        
        return stats
    
    def get_overall_stats(self) -> Dict[str, Any]:
        """Get overall system statistics"""
        total_pending = sum(len(q.pending_tasks) for q in self.agent_queues.values())
        total_processing = sum(len(q.processing_tasks) for q in self.agent_queues.values())
        total_completed = sum(len(q.completed_tasks) for q in self.agent_queues.values())
        total_failed = sum(len(q.failed_tasks) for q in self.agent_queues.values())
        
        return {
            "total_tasks": {
                "pending": total_pending,
                "processing": total_processing,
                "completed": total_completed,
                "failed": total_failed
            },
            "system_load": {
                "total_queues": len(self.agent_queues),
                "active_workers": len(self.worker_tasks),
                "running": self.running
            },
            "timestamp": datetime.now().isoformat()
        }

# Global task queue manager
task_queue_manager = TaskQueueManager()

# Example task handlers
async def bengali_nlp_handler(query: str) -> Dict[str, Any]:
    """Example handler for Bengali NLP agent"""
    await asyncio.sleep(1)  # Simulate processing time
    return {
        "agent": "bengali_nlp",
        "response": f"বাংলা NLP প্রসেসিং: {query}",
        "confidence": 0.95,
        "processing_time": 1.0
    }

async def code_generation_handler(query: str) -> Dict[str, Any]:
    """Example handler for code generation agent"""
    await asyncio.sleep(2)  # Simulate processing time
    return {
        "agent": "code_generation",
        "response": f"Generated code for: {query}",
        "code": "// Generated code here",
        "processing_time": 2.0
    }

async def main():
    """Main function to demonstrate task queue"""
    print("🚀 Starting ZombieCoder Task Queue System")
    print("=" * 50)
    
    # Register handlers
    task_queue_manager.register_handler("bengali_nlp", bengali_nlp_handler)
    task_queue_manager.register_handler("code_generation", code_generation_handler)
    
    # Start workers
    await task_queue_manager.start_workers()
    
    # Add some test tasks
    print("\n📥 Adding test tasks...")
    
    # High priority Bengali query
    task1 = await task_queue_manager.add_task(
        "bengali_nlp", 
        "আমার কোডে কি সমস্যা আছে?", 
        TaskPriority.HIGH
    )
    print(f"Added high priority Bengali task: {task1}")
    
    # Normal priority code generation
    task2 = await task_queue_manager.add_task(
        "code_generation", 
        "Create a React component", 
        TaskPriority.NORMAL
    )
    print(f"Added normal priority code task: {task2}")
    
    # Low priority Bengali query
    task3 = await task_queue_manager.add_task(
        "bengali_nlp", 
        "কোড review করো", 
        TaskPriority.LOW
    )
    print(f"Added low priority Bengali task: {task3}")
    
    # Monitor for a while
    print("\n📊 Monitoring task processing...")
    for i in range(10):
        await asyncio.sleep(1)
        
        # Check task status
        status1 = await task_queue_manager.get_task_status(task1)
        status2 = await task_queue_manager.get_task_status(task2)
        status3 = await task_queue_manager.get_task_status(task3)
        
        print(f"\n--- Status Update {i+1} ---")
        if status1:
            print(f"Task 1 ({task1[:8]}...): {status1['status']}")
        if status2:
            print(f"Task 2 ({task2[:8]}...): {status2['status']}")
        if status3:
            print(f"Task 3 ({task3[:8]}...): {status3['status']}")
        
        # Show queue stats
        stats = task_queue_manager.get_overall_stats()
        print(f"Pending: {stats['total_tasks']['pending']}, Processing: {stats['total_tasks']['processing']}, Completed: {stats['total_tasks']['completed']}")
    
    # Show final stats
    print("\n📈 Final Statistics:")
    queue_stats = task_queue_manager.get_queue_stats()
    for agent, stats in queue_stats["queues"].items():
        print(f"{agent}: {stats['completed_count']} completed, {stats['failed_count']} failed, {stats['pending_count']} pending")
    
    # Stop workers
    await task_queue_manager.stop_workers()
    print("\n✅ Task queue demonstration completed!")

if __name__ == "__main__":
    asyncio.run(main())
