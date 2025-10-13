# 🎯 Orchestrator: Open-AI-Gateway

Smart routing orchestrator for multi-agent system with intent classification, RAG support, and intelligent agent selection.

## 🌟 Features

- 🧠 **Intent Classification** - Automatic intent detection from user queries
- 🎯 **Smart Routing** - Priority-based agent selection
- 📚 **RAG Support** - Context retrieval from Qdrant (optional)
- 💾 **Redis Caching** - Response caching and circuit breaker
- 🔄 **Retry & Fallback** - Automatic retry with fallback agents
- 📊 **Reporting** - JSON/HTML report generation
- 🐳 **Docker Optional** - Run native or with Docker

## 📁 Structure

```
orchestration/
├── config/
│   ├── agents/          # Agent YAML configs (6 agents)
│   ├── intents.yml      # Intent mapping
│   └── prompt_templates.yml
├── services/
│   ├── orchestrator_main.py  # Main FastAPI app (Port 8100)
│   ├── intent_classifier.py  # Intent detection
│   ├── agent_client.py       # Agent communication
│   └── report_generator.py   # Report generation
├── infra/
│   ├── redis_setup.sh        # Redis setup script
│   └── qdrant_setup.sh       # Qdrant setup script
└── docs/
    ├── onboarding_for_agent.md
    └── operator_runbook.md
```

## 🚀 Quick Start

### Option 1: Native (Recommended for Linux)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Setup environment
cp .env.example .env
# Edit .env with your configurations

# 3. Start orchestrator
./start_orchestrator.sh

# Or manually:
uvicorn services.orchestrator_main:app --host 0.0.0.0 --port 8100
```

### Option 2: Docker (Optional)

```bash
# 1. Setup environment
cp .env.example .env

# 2. Start services
docker-compose up -d

# 3. Check health
curl http://localhost:8100/health
```

### Option 3: Windows Native

```powershell
# 1. Run setup script
.\setup_windows.ps1

# 2. Start orchestrator
python services/orchestrator_main.py
```

## 📡 API Endpoints

### Main Endpoint
```
POST /orchestrate
```

**Request:**
```json
{
  "query": "আমার কোড review করো",
  "context": {},
  "stream": false
}
```

**Response:**
```json
{
  "intent": "code_review",
  "selected_agent": "code_review",
  "response": "...",
  "metadata": {
    "routing_score": 0.95,
    "agent_url": "http://127.0.0.1:8004",
    "cached": false
  }
}
```

### Other Endpoints
- `GET /health` - Health check
- `GET /agents` - List all agents and their status
- `GET /intents` - List all configured intents
- `POST /report/{task_id}` - Get task report

## ⚙️ Configuration

### Agent Configuration (config/agents/*.yaml)

```yaml
agent_key: bengali_nlp
name: Bengali NLP Agent
host: http://127.0.0.1:8002
healthcheck: /health
capabilities:
  - intent_classification
  - summarization
  - translation
routes:
  - match:
      contains: ["বাংলা", "translate"]
    priority: 10
```

### Intent Configuration (config/intents.yml)

```yaml
intents:
  code_review:
    examples: ["review code", "check bugs", "optimize"]
    route: code_review
    priority: 10
```

## 🎯 Routing Logic

1. **Intent Classification** - Detect user intent from query
2. **Capability Match** - Filter agents by capabilities
3. **Priority Scoring** - Calculate score = intent_match * priority
4. **Agent Selection** - Select highest scoring agent
5. **Circuit Breaker** - Skip failing agents temporarily
6. **Fallback** - Try next agent if primary fails

## 🔧 Development

### Running Tests

```bash
pytest tests/
```

### Adding New Agent

1. Create `config/agents/new-agent.yaml`
2. Add health check endpoint
3. Configure capabilities and routes
4. Update intents.yml if needed
5. Restart orchestrator

## 📊 Monitoring

### Health Check

```bash
curl http://localhost:8100/health
```

### Agent Status

```bash
curl http://localhost:8100/agents
```

### Logs

```bash
tail -f logs/orchestrator.log
```

## 🐳 Docker vs Native

| Feature | Native | Docker |
|---------|--------|--------|
| **Speed** | ⚡ Fastest | 🐢 Slower |
| **Setup** | Simple pip | Requires Docker |
| **Debugging** | ✅ Easy | ⚠️ Complex |
| **Portability** | Linux/Mac | All platforms |
| **Recommended** | Linux | Windows/WSL |

## 🔧 Troubleshooting

### Port already in use

```bash
lsof -ti:8100 | xargs kill -9
```

### Redis connection failed

```bash
# Check Redis is running
redis-cli ping

# Or start Redis
redis-server
```

### Agent unreachable

```bash
# Check agent health
curl http://localhost:8002/health

# Restart agents
cd .. && bash start_all_agents.sh
```

## 📝 License

Open Source

## 👥 Credits

- **Mohammad Bhai** - Project Lead
- **Claude Sonnet 4.5** - AI Assistant & Optimization

---

**Status**: ✅ Phase 1 Complete | **Version**: 1.0.0 | **Port**: 8100

