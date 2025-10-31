# 🚀 Ollama Integration - Quick Start (5 মিনিট)

## ✅ বর্তমান অবস্থা

### Installed Dependencies:
- ✅ **Ollama**: `/usr/local/bin/ollama` (Installed)
- ✅ **Ollama Python Client**: `ollama 0.6.0` (Installed)
- ✅ **Available Model**: `deepseek-coder:1.3b` (Ready)
- ✅ **Core Dependencies**: fastapi, uvicorn, httpx, pydantic, requests (All OK)

---

## 🎯 5 মিনিটে Setup করুন

### Step 1: Ollama Model Service চালু করুন (30 সেকেন্ড)

```bash
cd /home/sahon/Desktop/Open-AI-Gateway
bash start_ollama_service.sh
```

**অথবা manually:**
```bash
source venv/bin/activate
python3 ollama_model_service.py
```

### Step 2: Test করুন (30 সেকেন্ড)

```bash
# Health check
curl http://localhost:5252/health

# Test generation
curl -X POST http://localhost:5252/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Hello, write a Python function to add two numbers",
    "model": "deepseek-coder:1.3b",
    "max_tokens": 200
  }'
```

### Step 3: Agents চালু করুন (1 মিনিট)

```bash
bash start_all_agents.sh
```

### Step 4: Gateway চালু করুন (30 সেকেন্ড)

```bash
python zombie_openai_router.py
```

### Step 5: Test Authentic Response (30 সেকেন্ড)

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [{"role": "user", "content": "হ্যালো, ra Python function লিখো যা দুটি সংখ্যা যোগ করে"}],
    "stream": false
  }'
```

---

## 🎊 সম্পন্ন! এখন যা পাওয়া যাবে:

### ✅ **Authentic AI Responses**
- সব agents এখন Ollama model থেকে authentic responses পাবে
- Demo/simulated responses নেই
- Real AI-generated content

### ✅ **কি কি করা যাবে:**

#### 1. **Bengali NLP** (Port 8002)
```bash
# বাংলা প্রশ্নের উত্তর
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -d '{"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": "পাইথন কী?"}]}'
```

#### 2. **Code Generation** (Port 8003)
```bash
# Python code generate
# Gateway automatically routes to code_generation agent
```

#### 3. **Code Review** (Port 8004)
```bash
# Code review with AI
```

#### 4. **Documentation** (Port 8005)
```bash
# Auto documentation generation
```

#### 5. **Testing** (Port 8006)
```bash
# Test case generation
```

#### 6. **Deployment** (Port 8007)
```bash
# Deployment config generation
```

---

## 📊 Service URLs

| Service | Port | URL |
|---------|------|-----|
| Gateway | 8001 | http://localhost:8001 |
| Ollama Service | 5252 | http://localhost:5252 |
| Bengali NLP | 8002 | http://localhost:8002 |
| Code Generation | 8003 | http://localhost:8003 |
| Code Review | 8004 | http://localhost:8004 |
| Documentation | 8005 | http://localhost:8005 |
| Testing | 8006 | http://localhost:8006 |
| Deployment | 8007 | http://localhost:8007 |

---

## 🔧 Troubleshooting

### Ollama service start না হলে:
```bash
# Check Ollama daemon
ollama serve

# Check service logs
tail -f logs/ollama_service.log

# Check port
lsof -i :5252
```

### Model না থাকলে:
```bash
# Pull model
ollama pull deepseek-coder:1.3b

# বা অন্য model
ollama pull llama2
ollama pull mistral
```

### Agent থেকে response না এলে:
```bash
# Check agent logs
tail -f logs/bengali-nlp.log

# Check Ollama service
curl http://localhost:5252/health
```

---

## 📝 API Keys (Generous)

আপনার personal API keys সব unlimited:
- `sk-sahon-personal-2024` ✅ Unlimited
- `sk-sahon-vscode-2024` ✅ Unlimited
- `sk-sahon-cursor-2024` ✅ Unlimited
- `sk-sahon-test-2024` ✅ Unlimited

---

## 🎉 Ready to Use!

এখন সব setup সম্পন্ন! Authentic AI responses পাওয়া যাবে!

**মোট সময়:** ~3-5 মিনিট ✅

