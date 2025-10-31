# 🪟 ZombieCoder Windows Quick Start

## 1) Requirements (Windows)
- Python 3.11 or 3.12 (recommended)
- pip 23+
- Git (optional)
- VS Code + Continue.dev (optional)
- Ollama (running at http://localhost:11434) with model `deepseek-coder:1.3b`

Packages (installed automatically): see `requirements.txt`

## 2) Setup (PowerShell)
```powershell
cd <unzipped-folder>
py -m venv venv
venv\Scripts\Activate
pip install -r requirements.txt
```

## 3) Start Services (Windows)
Option A: Single command (.bat)
```bat
start_all_windows.bat
```

Option B: Manual (PowerShell)
```powershell
# 1) Model service
python ollama_model_service.py
# 2) Agents (open separate shells or use start)
python agents\bengali-nlp\main.py
python agents\code-generation\main.py
python agents\code-review\main.py
python agents\documentation\main.py
python agents\testing\main.py
python agents\deployment\main.py
# 3) Gateway
python zombie_openai_router.py
# 4) Orchestrator (optional)
cd orchestration; venv\Scripts\Activate; uvicorn services.orchestrator_main:app --host 0.0.0.0 --port 8100
```

Ports
- Gateway: 8001
- Agents: 8002-8007
- Model Service: 5252
- Ollama (local): 11434
- Orchestrator: 8100

Health
```powershell
curl http://localhost:8001/health
```

## 4) Editor Integration (VS Code / Continue.dev)
- Endpoint: `http://127.0.0.1:8001/v1`
- API Key: `sk-sahon-personal-2024`
- Model: `gpt-3.5-turbo`
- Streaming: on

## 5) What’s Automatic
- Logs auto-create under `logs/` and `agents/*/logs/`
- Response metadata includes provider/model/latency/identity (ZombieCoder)
- Routing to agents based on model/content

## 6) Verify Authentic Response
```powershell
curl -X POST http://127.0.0.1:8001/v1/chat/completions ^
  -H "Authorization: Bearer sk-sahon-personal-2024" ^
  -H "Content-Type: application/json" ^
  -d "{\"model\":\"gpt-3.5-turbo\",\"messages\":[{\"role\":\"user\",\"content\":\"test\"}]}"
```
- Check `meta` in JSON for `provider=local`, `model_source=ollama`, identity fields.

## 7) Dependencies (from requirements.txt)
- fastapi, uvicorn, pydantic, httpx, requests, ollama, openai, sqlalchemy, redis, websockets, celery, etc.

## 8) Troubleshooting
- Ensure Ollama is running and model pulled: `deepseek-coder:1.3b`
- If ports busy, stop prior processes (`tasklist`/`taskkill`)
- Use `logs/LOCAL_PROOF.md` and `check_live_logs.py` to inspect runtime

---

Signature: ZombieCoder Gateway • Provider: local (Ollama) • Version: 1.0.0-alpha
