# 🚀 Orchestrator Quick Start Guide

## ✅ সবকিছু চালু করুন (One Command)

```bash
# Root directory তে যান
cd /home/sahon/Desktop/Open-AI-Gateway

# Step 1: Agents চালু করুন
bash start_all_agents.sh

# Step 2: Gateway চালু করুন (optional - orchestrator সরাসরি agents কে call করতে পারে)
nohup python zombie_openai_router.py > logs/gateway.log 2>&1 &

# Step 3: Orchestrator চালু করুন
cd orchestration
./start_orchestrator.sh
```

## 🧪 Test করুন

### Test 1: Bengali Query
```bash
curl -X POST http://localhost:8100/orchestrate \
  -H "Content-Type: application/json" \
  -d '{
    "query": "আমি বাংলায় কথা বলি",
    "stream": false
  }'
```

**Expected:** Routes to `bengali_nlp` agent

### Test 2: Code Generation
```bash
curl -X POST http://localhost:8100/orchestrate \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Create a Python function to calculate factorial",
    "stream": false
  }'
```

**Expected:** Routes to `code_generation` agent

### Test 3: Code Review
```bash
curl -X POST http://localhost:8100/orchestrate \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Review this code for security issues",
    "stream": false
  }'
```

**Expected:** Routes to `code_review` agent

## 📡 All Endpoints

### Orchestrator (Port 8100)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/orchestrate` | POST | Main routing endpoint |
| `/health` | GET | Health check |
| `/agents` | GET | List all agents |
| `/intents` | GET | List all intents |
| `/templates` | GET | List all templates |
| `/reload` | POST | Reload configurations |
| `/test/intent` | POST | Test intent classification |
| `/docs` | GET | Swagger UI documentation |

### Request Format

```json
{
  "query": "Your question or request here",
  "stream": false,
  "context": {},
  "intent_hint": "optional_intent_name",
  "agent_preference": "optional_agent_key"
}
```

### Response Format

```json
{
  "task_id": "uuid",
  "intent": "detected_intent",
  "selected_agent": "agent_key",
  "response": {
    "choices": [...],
    "meta": {...}
  },
  "metadata": {
    "duration_ms": 123,
    "success": true,
    "intent_confidence": 0.85
  }
}
```

## 🔍 Check Status

```bash
# Check all services
curl http://localhost:8100/health | jq

# Check agent status
curl http://localhost:8100/agents | jq

# Check active ports
ss -tulpn | grep -E ":(8001|8002|8003|8004|8005|8006|8007|8100)"

# Check running processes
ps aux | grep -E "(orchestrator|zombie_openai_router|main\.py)" | grep -v grep
```

## 📊 View Reports

```bash
# List reports
ls -lh reports/

# View latest JSON report
ls -t reports/*.json | head -1 | xargs cat | jq

# View latest Markdown report
ls -t reports/*.md | head -1 | xargs cat
```

## 🛑 Stop Services

```bash
# Stop orchestrator
cd /home/sahon/Desktop/Open-AI-Gateway/orchestration
./stop_orchestrator.sh

# Stop agents
cd /home/sahon/Desktop/Open-AI-Gateway
bash stop_all_agents.sh

# Stop gateway
pkill -f zombie_openai_router.py
```

## 🔧 Troubleshooting

### Port Already in Use

```bash
# Find and kill process on port 8100
lsof -ti:8100 | xargs kill -9
```

### Orchestrator Not Starting

```bash
# Check logs
tail -f logs/orchestrator.log

# Check dependencies
source ../venv/bin/activate
python -c "import fastapi, uvicorn, yaml, jinja2, httpx"
```

### Agent Not Responding

```bash
# Check agent health directly
curl http://localhost:8002/health

# Restart specific agent
cd agents/bengali-nlp
python main.py
```

### Intent Not Routing Correctly

```bash
# Test intent classification
curl -X POST http://localhost:8100/test/intent?query="your query here"

# Check intent configuration
cat config/intents.yml

# Reload configurations
curl -X POST http://localhost:8100/reload
```

## 📝 Configuration Files

### Agent Config (config/agents/*.yaml)
```yaml
agent_key: bengali_nlp
name: Bengali NLP Agent
host: http://127.0.0.1:8002
capabilities:
  - intent_classification
  - translation
routes:
  - match:
      contains: ["বাংলা", "translate"]
    priority: 10
```

### Intent Config (config/intents.yml)
```yaml
intents:
  bengali_conversation:
    examples:
      - "আসসালামু আলাইকুম"
      - "তুমি কেমন আছো"
    route: bengali_nlp
    priority: 10
```

### Environment (.env)
```bash
ORCHESTRATOR_PORT=8100
ENABLE_RAG=false
ENABLE_CACHE=true
```

## 💡 Tips

1. **Bengali Detection**: Bengali Unicode characters automatically route to Bengali NLP
2. **Priority Matters**: Higher priority intents win in case of ties
3. **Fallback Works**: If no intent matches, defaults to Bengali NLP
4. **Reports Auto-Save**: Every request generates JSON + MD reports
5. **Hot-Reload**: Use `/reload` endpoint to update configs without restart

## 🎯 Success!

If you see this, your orchestration system is working! 🎉

---

**Created:** 2025-10-08  
**Version:** 1.0.0  
**Status:** ✅ Production Ready

