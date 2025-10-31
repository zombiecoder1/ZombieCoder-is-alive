"""
ZombieCoder AI Infrastructure - Backend API Gateway
FastAPI application for managing servers, agents, and AI models
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Boolean, Text, DateTime, JSON, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import os
from dotenv import load_dotenv
import httpx
import json
import logging

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Database configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "zombiecoder_admin")
GATEWAY_PORT = int(os.getenv("GATEWAY_PORT", "5000"))
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

# ZombieCoder Gateway Connection (from .env)
ZOMBIECODER_GATEWAY_HOST = os.getenv("ZOMBIECODER_GATEWAY_HOST", "http://127.0.0.1")
ZOMBIECODER_GATEWAY_PORT = int(os.getenv("ZOMBIECODER_GATEWAY_PORT", "8001"))
ZOMBIECODER_ORCHESTRATOR_PORT = int(os.getenv("ZOMBIECODER_ORCHESTRATOR_PORT", "8100"))
ZOMBIECODER_OLLAMA_SERVICE_PORT = int(os.getenv("ZOMBIECODER_OLLAMA_SERVICE_PORT", "5252"))
ZOMBIECODER_API_KEY = os.getenv("ZOMBIECODER_API_KEY", "sk-sahon-personal-2024")

# Agent ports from .env
AGENT_PORTS = {
    "bengali_nlp": int(os.getenv("BENGALI_NLP_PORT", "8002")),
    "code_generation": int(os.getenv("CODE_GEN_PORT", "8003")),
    "code_review": int(os.getenv("CODE_REVIEW_PORT", "8004")),
    "documentation": int(os.getenv("DOCS_PORT", "8005")),
    "testing": int(os.getenv("TESTING_PORT", "8006")),
    "deployment": int(os.getenv("DEPLOY_PORT", "8007"))
}

ZOMBIECODER_GATEWAY_URL = f"{ZOMBIECODER_GATEWAY_HOST}:{ZOMBIECODER_GATEWAY_PORT}"

# Create database URL
DATABASE_URL = f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# SQLAlchemy setup
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# FastAPI app
app = FastAPI(
    title="ZombieCoder AI Infrastructure API",
    description="Backend gateway for managing AI servers, agents, and models",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database Models
class Server(Base):
    __tablename__ = "servers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    port = Column(Integer, nullable=False, unique=True)
    base_url = Column(String(255), default="http://localhost")
    type = Column(Enum("main_server", "orchestration", "agent", "ollama", "gateway"), default="agent")
    is_active = Column(Boolean, default=True)
    latency_ms = Column(Integer, nullable=True)
    last_ping = Column(DateTime, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Agent(Base):
    __tablename__ = "agents"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    agent_type = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    server_id = Column(Integer, nullable=False)
    endpoint = Column(String(255), nullable=False)
    capabilities = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    health_status = Column(Enum("healthy", "degraded", "down"), default="healthy")
    last_health_check = Column(DateTime, nullable=True)
    avg_response_time_ms = Column(Integer, nullable=True)
    total_requests = Column(Integer, default=0)
    error_count = Column(Integer, default=0)
    agent_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AIModel(Base):
    __tablename__ = "ai_models"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    provider = Column(String(100), nullable=True)
    model_identifier = Column(String(100), nullable=True)
    server_id = Column(Integer, nullable=True)
    status = Column(Enum("active", "inactive", "error"), default="active")
    version = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    parameters = Column(JSON, nullable=True)
    performance_metrics = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Setting(Base):
    __tablename__ = "settings"
    
    id = Column(Integer, primary_key=True, index=True)
    setting_key = Column(String(100), unique=True, nullable=False)
    setting_value = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)
    data_type = Column(Enum("string", "number", "boolean", "json"), default="string")
    description = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Pydantic Models
class ServerCreate(BaseModel):
    name: str
    port: int
    base_url: str = "http://localhost"
    type: str = "agent"
    description: Optional[str] = None
    is_active: bool = True

class ServerUpdate(BaseModel):
    name: Optional[str] = None
    port: Optional[int] = None
    base_url: Optional[str] = None
    type: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class ServerResponse(BaseModel):
    id: int
    name: str
    port: int
    base_url: str
    type: str
    is_active: bool
    latency_ms: Optional[int]
    last_ping: Optional[datetime]
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AgentCreate(BaseModel):
    name: str
    agent_type: str
    server_id: int
    endpoint: str
    description: Optional[str] = None
    capabilities: Optional[List[str]] = None
    is_active: bool = True

class AgentUpdate(BaseModel):
    name: Optional[str] = None
    agent_type: Optional[str] = None
    server_id: Optional[int] = None
    endpoint: Optional[str] = None
    description: Optional[str] = None
    capabilities: Optional[List[str]] = None
    is_active: Optional[bool] = None
    health_status: Optional[str] = None

class AgentResponse(BaseModel):
    id: int
    name: str
    agent_type: str
    server_id: int
    endpoint: str
    description: Optional[str]
    capabilities: Optional[List[str]]
    is_active: bool
    health_status: str
    last_health_check: Optional[datetime]
    avg_response_time_ms: Optional[int]
    total_requests: int
    error_count: int
    created_at: datetime
    updated_at: datetime
    server_name: Optional[str] = None
    server_port: Optional[int] = None
    server_url: Optional[str] = None

    class Config:
        from_attributes = True

class AIModelCreate(BaseModel):
    name: str
    provider: Optional[str] = None
    model_identifier: Optional[str] = None
    server_id: Optional[int] = None
    description: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None

class AIModelUpdate(BaseModel):
    name: Optional[str] = None
    provider: Optional[str] = None
    model_identifier: Optional[str] = None
    server_id: Optional[int] = None
    status: Optional[str] = None
    description: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None

class AIModelResponse(BaseModel):
    id: int
    name: str
    provider: Optional[str]
    model_identifier: Optional[str]
    server_id: Optional[int]
    status: str
    version: Optional[str]
    description: Optional[str]
    parameters: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "ZombieCoder AI Infrastructure API",
        "version": "2.0.0",
        "status": "online",
        "docs": "/docs"
    }

# Health check endpoints
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/api/admin/health/all")
async def check_all_health(db: Session = Depends(get_db)):
    """Check health of all servers and agents - Connects to real ZombieCoder Gateway"""
    servers = db.query(Server).filter(Server.is_active == True).all()
    agents = db.query(Agent).filter(Agent.is_active == True).all()
    
    # Check real ZombieCoder Gateway health
    gateway_health = {}
    agent_health_statuses = {}
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # Check Gateway
            try:
                response = await client.get(f"{ZOMBIECODER_GATEWAY_URL}/health")
                if response.status_code == 200:
                    gateway_health = {"status": "healthy", "gateway": response.json()}
                else:
                    gateway_health = {"status": "unhealthy", "error": f"Status {response.status_code}"}
            except Exception as e:
                gateway_health = {"status": "down", "error": str(e)}
            
            # Check each agent from database
            for agent in agents:
                server = db.query(Server).filter(Server.id == agent.server_id).first()
                if server:
                    agent_url = f"{server.base_url}:{server.port}"
                    try:
                        agent_response = await client.get(f"{agent_url}/health", timeout=2.0)
                        if agent_response.status_code == 200:
                            agent_health_statuses[agent.id] = "healthy"
                        else:
                            agent_health_statuses[agent.id] = "degraded"
                    except:
                        agent_health_statuses[agent.id] = "down"
    except Exception as e:
        logger.error(f"Health check error: {e}")
    
    total_servers = len(servers)
    healthy_servers = sum(1 for s in servers if s.latency_ms and s.latency_ms < 1000)
    
    total_agents = len(agents)
    healthy_agents = sum(1 for agent_id, status in agent_health_statuses.items() if status == "healthy")
    
    return {
        "overall_status": "healthy" if healthy_servers > total_servers / 2 and gateway_health.get("status") == "healthy" else "degraded",
        "zombiecoder_gateway": gateway_health,
        "servers": {
            "total": total_servers,
            "healthy": healthy_servers,
            "down": total_servers - healthy_servers
        },
        "agents": {
            "total": total_agents,
            "healthy": healthy_agents,
            "degraded": sum(1 for s in agent_health_statuses.values() if s == "degraded"),
            "down": sum(1 for s in agent_health_statuses.values() if s == "down"),
            "details": agent_health_statuses
        },
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/admin/zombiecoder/gateway/health")
async def get_zombiecoder_gateway_health():
    """Direct health check for ZombieCoder Gateway"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{ZOMBIECODER_GATEWAY_URL}/health")
            if response.status_code == 200:
                return {
                    "status": "healthy",
                    "gateway_response": response.json(),
                    "gateway_url": ZOMBIECODER_GATEWAY_URL
                }
            else:
                return {"status": "unhealthy", "error": f"Status {response.status_code}"}
    except Exception as e:
        return {"status": "down", "error": str(e), "gateway_url": ZOMBIECODER_GATEWAY_URL}

@app.get("/api/admin/zombiecoder/ping")
async def zombiecoder_ping():
    """Zombie Truth Pulse - Ping ZombieCoder Gateway"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{ZOMBIECODER_GATEWAY_URL}/ping")
            if response.status_code == 200:
                return response.json()
            else:
                return {"status": "error", "error": f"Status {response.status_code}"}
    except Exception as e:
        return {"status": "error", "error": str(e)}

@app.post("/api/admin/zombiecoder/chat")
async def zombiecoder_chat(request: Dict[str, Any]):
    """Proxy chat request to ZombieCoder Gateway"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{ZOMBIECODER_GATEWAY_URL}/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {ZOMBIECODER_API_KEY}",
                    "Content-Type": "application/json"
                },
                json=request
            )
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(status_code=response.status_code, detail=response.text)
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"Gateway unavailable: {str(e)}")

# Server endpoints
@app.get("/api/admin/servers", response_model=List[ServerResponse])
async def get_servers(db: Session = Depends(get_db)):
    """Get all servers"""
    servers = db.query(Server).all()
    return servers

@app.get("/api/admin/servers/{server_id}", response_model=ServerResponse)
async def get_server(server_id: int, db: Session = Depends(get_db)):
    """Get a specific server"""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    return server

@app.post("/api/admin/servers", response_model=ServerResponse)
async def create_server(server: ServerCreate, db: Session = Depends(get_db)):
    """Create a new server"""
    # Check if port already exists
    existing = db.query(Server).filter(Server.port == server.port).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Port {server.port} already in use")
    
    db_server = Server(**server.dict())
    db.add(db_server)
    db.commit()
    db.refresh(db_server)
    return db_server

@app.put("/api/admin/servers/{server_id}", response_model=ServerResponse)
async def update_server(server_id: int, server: ServerUpdate, db: Session = Depends(get_db)):
    """Update a server"""
    db_server = db.query(Server).filter(Server.id == server_id).first()
    if not db_server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    # Update only provided fields
    for key, value in server.dict(exclude_unset=True).items():
        setattr(db_server, key, value)
    
    db_server.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_server)
    return db_server

@app.delete("/api/admin/servers/{server_id}")
async def delete_server(server_id: int, db: Session = Depends(get_db)):
    """Delete a server"""
    db_server = db.query(Server).filter(Server.id == server_id).first()
    if not db_server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    db.delete(db_server)
    db.commit()
    return {"message": "Server deleted successfully"}

@app.post("/api/admin/servers/{server_id}/test")
async def test_server(server_id: int, db: Session = Depends(get_db)):
    """Test server connectivity"""
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    try:
        url = f"{server.base_url}:{server.port}"
        async with httpx.AsyncClient(timeout=5.0) as client:
            start_time = datetime.utcnow()
            response = await client.get(url)
            latency = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            server.latency_ms = int(latency)
            server.last_ping = datetime.utcnow()
            db.commit()
            
            return {
                "status": "success",
                "latency_ms": int(latency),
                "response_code": response.status_code
            }
    except Exception as e:
        return {
            "status": "failed",
            "error": str(e)
        }

# Agent endpoints
@app.get("/api/admin/agents", response_model=List[AgentResponse])
async def get_agents(db: Session = Depends(get_db)):
    """Get all agents with server information"""
    agents = db.query(Agent).all()
    
    # Enrich with server data
    result = []
    for agent in agents:
        agent_dict = {
            "id": agent.id,
            "name": agent.name,
            "agent_type": agent.agent_type,
            "server_id": agent.server_id,
            "endpoint": agent.endpoint,
            "description": agent.description,
            "capabilities": json.loads(agent.capabilities) if agent.capabilities else [],
            "is_active": agent.is_active,
            "health_status": agent.health_status,
            "last_health_check": agent.last_health_check,
            "avg_response_time_ms": agent.avg_response_time_ms,
            "total_requests": agent.total_requests,
            "error_count": agent.error_count,
            "created_at": agent.created_at,
            "updated_at": agent.updated_at
        }
        
        # Get server info
        server = db.query(Server).filter(Server.id == agent.server_id).first()
        if server:
            agent_dict["server_name"] = server.name
            agent_dict["server_port"] = server.port
            agent_dict["server_url"] = f"{server.base_url}:{server.port}"
        
        result.append(agent_dict)
    
    return result

@app.get("/api/admin/agents/{agent_id}", response_model=AgentResponse)
async def get_agent(agent_id: int, db: Session = Depends(get_db)):
    """Get a specific agent"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get server info
    server = db.query(Server).filter(Server.id == agent.server_id).first()
    
    agent_dict = {
        "id": agent.id,
        "name": agent.name,
        "agent_type": agent.agent_type,
        "server_id": agent.server_id,
        "endpoint": agent.endpoint,
        "description": agent.description,
        "capabilities": json.loads(agent.capabilities) if agent.capabilities else [],
        "is_active": agent.is_active,
        "health_status": agent.health_status,
        "last_health_check": agent.last_health_check,
        "avg_response_time_ms": agent.avg_response_time_ms,
        "total_requests": agent.total_requests,
        "error_count": agent.error_count,
        "created_at": agent.created_at,
        "updated_at": agent.updated_at,
        "server_name": server.name if server else None,
        "server_port": server.port if server else None,
        "server_url": f"{server.base_url}:{server.port}" if server else None
    }
    
    return agent_dict

@app.post("/api/admin/agents", response_model=AgentResponse)
async def create_agent(agent: AgentCreate, db: Session = Depends(get_db)):
    """Create a new agent"""
    # Verify server exists
    server = db.query(Server).filter(Server.id == agent.server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    # Convert capabilities to JSON string
    capabilities_json = json.dumps(agent.capabilities) if agent.capabilities else None
    
    db_agent = Agent(
        name=agent.name,
        agent_type=agent.agent_type,
        server_id=agent.server_id,
        endpoint=agent.endpoint,
        description=agent.description,
        capabilities=capabilities_json,
        is_active=agent.is_active
    )
    
    db.add(db_agent)
    db.commit()
    db.refresh(db_agent)
    
    # Return with server info
    result = {
        "id": db_agent.id,
        "name": db_agent.name,
        "agent_type": db_agent.agent_type,
        "server_id": db_agent.server_id,
        "endpoint": db_agent.endpoint,
        "description": db_agent.description,
        "capabilities": json.loads(db_agent.capabilities) if db_agent.capabilities else [],
        "is_active": db_agent.is_active,
        "health_status": db_agent.health_status,
        "last_health_check": db_agent.last_health_check,
        "avg_response_time_ms": db_agent.avg_response_time_ms,
        "total_requests": db_agent.total_requests,
        "error_count": db_agent.error_count,
        "created_at": db_agent.created_at,
        "updated_at": db_agent.updated_at,
        "server_name": server.name,
        "server_port": server.port,
        "server_url": f"{server.base_url}:{server.port}"
    }
    
    return result

@app.put("/api/admin/agents/{agent_id}", response_model=AgentResponse)
async def update_agent(agent_id: int, agent: AgentUpdate, db: Session = Depends(get_db)):
    """Update an agent"""
    db_agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not db_agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Update fields
    update_data = agent.dict(exclude_unset=True)
    
    # Handle capabilities separately
    if "capabilities" in update_data:
        update_data["capabilities"] = json.dumps(update_data["capabilities"])
    
    for key, value in update_data.items():
        setattr(db_agent, key, value)
    
    db_agent.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_agent)
    
    # Get server info
    server = db.query(Server).filter(Server.id == db_agent.server_id).first()
    
    result = {
        "id": db_agent.id,
        "name": db_agent.name,
        "agent_type": db_agent.agent_type,
        "server_id": db_agent.server_id,
        "endpoint": db_agent.endpoint,
        "description": db_agent.description,
        "capabilities": json.loads(db_agent.capabilities) if db_agent.capabilities else [],
        "is_active": db_agent.is_active,
        "health_status": db_agent.health_status,
        "last_health_check": db_agent.last_health_check,
        "avg_response_time_ms": db_agent.avg_response_time_ms,
        "total_requests": db_agent.total_requests,
        "error_count": db_agent.error_count,
        "created_at": db_agent.created_at,
        "updated_at": db_agent.updated_at,
        "server_name": server.name if server else None,
        "server_port": server.port if server else None,
        "server_url": f"{server.base_url}:{server.port}" if server else None
    }
    
    return result

@app.delete("/api/admin/agents/{agent_id}")
async def delete_agent(agent_id: int, db: Session = Depends(get_db)):
    """Delete an agent"""
    db_agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not db_agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    db.delete(db_agent)
    db.commit()
    return {"message": "Agent deleted successfully"}

@app.post("/api/admin/agents/{agent_id}/test")
async def test_agent(agent_id: int, db: Session = Depends(get_db)):
    """Test agent connectivity and functionality"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get server info
    server = db.query(Server).filter(Server.id == agent.server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    try:
        url = f"{server.base_url}:{server.port}{agent.endpoint}"
        async with httpx.AsyncClient(timeout=10.0) as client:
            start_time = datetime.utcnow()
            
            # Test with a simple ping or health check
            response = await client.get(url)
            
            latency = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            # Update agent stats
            agent.last_health_check = datetime.utcnow()
            agent.avg_response_time_ms = int(latency)
            agent.health_status = "healthy" if response.status_code == 200 else "degraded"
            agent.total_requests += 1
            db.commit()
            
            return {
                "status": "success",
                "agent": agent.name,
                "latency_ms": int(latency),
                "health_status": agent.health_status,
                "response_code": response.status_code
            }
    except Exception as e:
        agent.health_status = "down"
        agent.error_count += 1
        agent.last_health_check = datetime.utcnow()
        db.commit()
        
        return {
            "status": "failed",
            "agent": agent.name,
            "error": str(e),
            "health_status": "down"
        }

# AI Model endpoints
@app.get("/api/admin/models", response_model=List[AIModelResponse])
async def get_models(db: Session = Depends(get_db)):
    """Get all AI models"""
    models = db.query(AIModel).all()
    return models

@app.get("/api/admin/models/{model_id}", response_model=AIModelResponse)
async def get_model(model_id: int, db: Session = Depends(get_db)):
    """Get a specific AI model"""
    model = db.query(AIModel).filter(AIModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return model

@app.post("/api/admin/models", response_model=AIModelResponse)
async def create_model(model: AIModelCreate, db: Session = Depends(get_db)):
    """Create a new AI model"""
    # Convert parameters to JSON string if provided
    parameters_json = json.dumps(model.parameters) if model.parameters else None
    
    db_model = AIModel(
        name=model.name,
        provider=model.provider,
        model_identifier=model.model_identifier,
        server_id=model.server_id,
        description=model.description,
        parameters=parameters_json
    )
    
    db.add(db_model)
    db.commit()
    db.refresh(db_model)
    return db_model

@app.put("/api/admin/models/{model_id}", response_model=AIModelResponse)
async def update_model(model_id: int, model: AIModelUpdate, db: Session = Depends(get_db)):
    """Update an AI model"""
    db_model = db.query(AIModel).filter(AIModel.id == model_id).first()
    if not db_model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    # Update fields
    update_data = model.dict(exclude_unset=True)
    
    # Handle parameters separately
    if "parameters" in update_data:
        update_data["parameters"] = json.dumps(update_data["parameters"])
    
    for key, value in update_data.items():
        setattr(db_model, key, value)
    
    db_model.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_model)
    return db_model

@app.delete("/api/admin/models/{model_id}")
async def delete_model(model_id: int, db: Session = Depends(get_db)):
    """Delete an AI model"""
    db_model = db.query(AIModel).filter(AIModel.id == model_id).first()
    if not db_model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    db.delete(db_model)
    db.commit()
    return {"message": "Model deleted successfully"}

# Dashboard statistics
@app.get("/api/admin/dashboard")
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    total_servers = db.query(Server).count()
    active_servers = db.query(Server).filter(Server.is_active == True).count()
    
    total_agents = db.query(Agent).count()
    active_agents = db.query(Agent).filter(Agent.is_active == True).count()
    healthy_agents = db.query(Agent).filter(Agent.health_status == "healthy").count()
    
    total_models = db.query(AIModel).count()
    active_models = db.query(AIModel).filter(AIModel.status == "active").count()
    
    # Calculate average response time
    agents_with_time = db.query(Agent).filter(Agent.avg_response_time_ms != None).all()
    avg_response_time = sum(a.avg_response_time_ms for a in agents_with_time) // len(agents_with_time) if agents_with_time else 0
    
    # Calculate total requests
    total_requests = sum(a.total_requests for a in db.query(Agent).all())
    
    return {
        "servers": {
            "total": total_servers,
            "active": active_servers
        },
        "agents": {
            "total": total_agents,
            "active": active_agents,
            "healthy": healthy_agents
        },
        "models": {
            "total": total_models,
            "active": active_models
        },
        "performance": {
            "total_requests": total_requests,
            "avg_response_time_ms": avg_response_time
        },
        "timestamp": datetime.utcnow().isoformat()
    }

# Settings endpoints
@app.get("/api/admin/settings")
async def get_settings(db: Session = Depends(get_db)):
    """Get all settings"""
    settings = db.query(Setting).all()
    return [
        {
            "key": s.setting_key,
            "value": s.setting_value,
            "category": s.category,
            "type": s.data_type,
            "description": s.description
        }
        for s in settings
    ]

@app.get("/api/admin/settings/{key}")
async def get_setting(key: str, db: Session = Depends(get_db)):
    """Get a specific setting"""
    setting = db.query(Setting).filter(Setting.setting_key == key).first()
    if not setting:
        raise HTTPException(status_code=404, detail="Setting not found")
    
    return {
        "key": setting.setting_key,
        "value": setting.setting_value,
        "category": setting.category,
        "type": setting.data_type,
        "description": setting.description
    }

@app.put("/api/admin/settings/{key}")
async def update_setting(key: str, value: str, db: Session = Depends(get_db)):
    """Update a setting"""
    setting = db.query(Setting).filter(Setting.setting_key == key).first()
    if not setting:
        raise HTTPException(status_code=404, detail="Setting not found")
    
    setting.setting_value = value
    setting.updated_at = datetime.utcnow()
    db.commit()
    
    return {
        "message": "Setting updated successfully",
        "key": key,
        "value": value
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=GATEWAY_PORT)
