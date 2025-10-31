# ZombieCoder Gateway - Technical Documentation

## 📋 Project Architecture

### **System Components:**

1. **Gateway** (`zombie_openai_router.py`)
   - Port: 8001
   - OpenAI-compatible API endpoint
   - Request routing to agents
   - Rate limiting
   - Cache management
   - Connection pooling
   - Task queue management

2. **Agents** (7 Active)
   - **Bengali NLP** (`agents/bengali-nlp/main.py`) - Port 8002
   - **Code Generation** (`agents/code-generation/main.py`) - Port 8003
   - **Code Review** (`agents/code-review/main.py`) - Port 8004
   - **Documentation** (`agents/documentation/main.py`) - Port 8005
   - **Testing** (`agents/testing/main.py`) - Port 8006
   - **Deployment** (`agents/deployment/main.py`) - Port 8007
   - **Voice Processor** (`agents/voice-processor/main.py`) - Port 8014

3. **Model Service** (`ollama_model_service.py`)
   - Port: 5252
   - Model: `deepseek-coder:1.3b`
   - All agents use this service

4. **Admin Panel** (`admin/`)
   - Next.js/React frontend
   - Port: 3000
   - Real-time status monitoring
   - Agent management interface

---

## 🔧 Technical Stack

### **Backend:**
- **Python 3.8+**
- **FastAPI** - Web framework
- **httpx** - Async HTTP client
- **uvicorn** - ASGI server
- **Pydantic** - Data validation

### **Frontend:**
- **Next.js 14+**
- **React 18+**
- **TypeScript**
- **Tailwind CSS**

### **AI/ML:**
- **Ollama** - Local AI model service
- **deepseek-coder:1.3b** - Code generation model

### **Infrastructure:**
- **Docker** (optional)
- **Git** - Version control

---

## 📁 Project Structure

```
Open-AI-Gateway/
├── zombie_openai_router.py      # Main Gateway
├── ollama_model_service.py      # Model Service
├── agents/                      # All Agents
│   ├── bengali-nlp/
│   ├── code-generation/
│   ├── code-review/
│   ├── documentation/
│   ├── testing/
│   └── deployment/
├── admin/                       # Admin Panel
│   ├── app/
│   ├── components/
│   └── package.json
├── core/
│   └── providers/              # External providers
├── docs/                        # Documentation
│   ├── setup/
│   └── cursor-integration/
├── optimized_cache_warmup.py   # Cache system
├── async_task_queue.py         # Task queue
├── connection_pool_monitor.py  # Connection monitoring
├── user_rate_limiter.py        # Rate limiting
└── personal_user_config.py     # API keys config
```

---

## 🔄 How It Works

### **Request Flow:**

1. **Client Request** → Gateway (port 8001)
   - OpenAI-compatible API format
   - Authorization header with API key

2. **Gateway Processing:**
   - Validate API key
   - Check rate limits
   - Route to appropriate agent
   - Check cache

3. **Agent Processing:**
   - Receive request
   - Process with Ollama model
   - Generate response

4. **Response:**
   - Return to Gateway
   - Add metadata
   - Cache response
   - Return to client

---

## 🎯 What Has Been Done

### **✅ Completed Features:**

1. **Gateway System:**
   - OpenAI-compatible API ✅
   - Smart routing ✅
   - Rate limiting ✅
   - Cache system ✅
   - Connection pooling ✅
   - Task queue ✅

2. **Agents:**
   - 7 specialized agents ✅
   - All agents functional ✅
   - Bengali NLP support ✅
   - Vision/image processing ✅

3. **Admin Panel:**
   - Real-time status ✅
   - Agent management ✅
   - Model management ✅
   - Dashboard ✅

4. **Integration:**
   - Cursor IDE integration ✅
   - VS Code integration ✅
   - API keys configured ✅

5. **Documentation:**
   - Windows setup guide ✅
   - Technical documentation ✅
   - Quick start guides ✅

---

## 🐛 Bugs Fixed

### **Bug 1: Logger Initialization**
- **Issue:** Logger used before initialization
- **Fix:** Moved logger initialization before try-except block
- **Status:** ✅ Fixed

### **Bug 2: API Key Registration**
- **Issue:** API keys not registered in rate limiter
- **Fix:** Added proper user configuration loading
- **Status:** ✅ Fixed

### **Bug 3: Bengali NLP Agent**
- **Issue:** Synchronous requests blocking
- **Fix:** Migrated to async httpx
- **Status:** ✅ Fixed

---

## 🔐 API Keys

### **Available Keys:**
- `sk-sahon-personal-2024` - Personal unlimited access
- `sk-sahon-cursor-2024` - Cursor IDE access
- `sk-sahon-vscode-2024` - VS Code access
- `sk-sahon-test-2024` - Testing access

**All keys have unlimited access (owner tier)**

---

## 📊 Available Models

### **Local Models:**
1. `local-code-gen` - Code generation
2. `local-bengali-nlp` - Bengali NLP
3. `local-code-review` - Code review
4. `local-vision` - Image processing
5. `local-testing` - Testing
6. `local-docs` - Documentation
7. `local-deploy` - Deployment

### **Legacy Aliases:**
- `gpt-3.5-turbo` → `local-bengali-nlp`
- `gpt-4` → `local-code-review`
- `codex` → `local-code-gen`

---

## 🚀 Performance Optimizations

1. **Cache System:**
   - Query caching
   - Response caching
   - Cache warmup

2. **Connection Pooling:**
   - Reusable connections
   - Reduced latency

3. **Task Queue:**
   - Priority-based processing
   - Async task handling

4. **Rate Limiting:**
   - User-specific limits
   - Token management

---

## 🔮 Future Plans

1. **More Agents:**
   - Additional specialized agents
   - Custom agent creation

2. **More Models:**
   - Support for multiple Ollama models
   - Model switching

3. **Enhanced Features:**
   - Better caching
   - Improved routing
   - Analytics dashboard

4. **Windows Integration:**
   - Better Windows support
   - PowerShell scripts
   - Windows-specific optimizations

---

## 📚 Code Quality

- ✅ Type hints
- ✅ Error handling
- ✅ Logging
- ✅ Documentation
- ✅ Clean code structure

---

## 🔍 Testing

- ✅ Gateway health checks
- ✅ Agent health checks
- ✅ API endpoint testing
- ✅ Integration testing

---

## 🎯 Git Status

- **Repository:** `https://github.com/zombiecoder1/ZombieCoder-is-alive.git`
- **Main Branch:** `main`
- **Windows Branch:** `windows`
- **Latest Commit:** Logger initialization bug fix

---

## 📝 Important Files

- `zombie_openai_router.py` - Main Gateway
- `personal_user_config.py` - API keys config
- `.cursorrules` - Project rules
- `WINDOWS_SETUP_GUIDE.md` - Windows setup
- `PROJECT_OVERVIEW.md` - Non-technical overview

---

**Last Updated:** 2025-11-01  
**Version:** 1.0.0-alpha  
**Status:** Production Ready

