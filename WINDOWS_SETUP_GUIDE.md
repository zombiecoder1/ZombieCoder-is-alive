# Windows Setup Guide - ZombieCoder Gateway

## 📋 Project Status Analysis & Configuration Guide

এই documentation Windows-এ ZombieCoder Gateway setup করার জন্য complete guide। যখন Windows-এ এই project open করবেন, তখন এই guide অনুসরণ করে step-by-step configuration করতে পারবেন।

---

## 🎯 Current Project State (Authentic - Updated: 2025-11-01)

### ✅ Working Components:

#### 1. **Gateway System**
- **File:** `zombie_openai_router.py`
- **Port:** 8001
- **Status:** ✅ Fully Functional
- **Features:**
  - OpenAI-compatible API
  - Smart routing to agents
  - Cache warmup system
  - Rate limiting
  - Connection pooling
  - Task queue management
  - Multimodal support (text + images)

#### 2. **Agents (7 Active)**
- **Bengali NLP** (Port 8002) - ✅ Running
- **Code Generation** (Port 8003) - ✅ Running
- **Code Review** (Port 8004) - ✅ Running
- **Documentation** (Port 8005) - ✅ Running
- **Testing** (Port 8006) - ✅ Running
- **Deployment** (Port 8007) - ✅ Running
- **Voice Processor** (Port 8014) - Configured

#### 3. **Model Service**
- **Ollama Service** (Port 5252) - ✅ Running
- **Model:** `deepseek-coder:1.3b`
- **Integration:** All agents use this service

#### 4. **Admin Panel**
- **Location:** `/admin/`
- **Status:** ✅ Running (Port 3000)
- **Components:**
  - Dashboard with Server Status
  - Agent Management
  - Model Management
  - Provider Management
  - Analytics, Commands, Prompts, Users pages

#### 5. **Configuration Files**
- `.cursor/settings.json` - Cursor IDE auto-configuration
- `.vscode/settings.json` - VS Code/Cursor compatibility
- `.cursorrules` - Project rules
- `personal_user_config.py` - API keys configuration

---

## 🚀 Windows Setup Steps

### **Step 1: Prerequisites Check**

#### **Required Software:**
1. ✅ **Python 3.8+** installed
2. ✅ **Node.js 18+** installed
3. ✅ **Git** installed
4. ✅ **Ollama** installed and running
5. ✅ **VS Code** or **Cursor IDE** installed

#### **Check Installations:**
```powershell
# Check Python
python --version

# Check Node.js
node --version

# Check Git
git --version

# Check Ollama (must be running)
curl http://localhost:11434/api/tags
```

---

### **Step 2: Clone/Update Repository**

```powershell
# Navigate to project directory
cd C:\path\to\Open-AI-Gateway

# Pull latest changes
git pull origin main

# Or clone fresh
git clone https://github.com/zombiecoder1/ZombieCoder-is-alive.git Open-AI-Gateway
cd Open-AI-Gateway
```

---

### **Step 3: Python Environment Setup**

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "import fastapi, httpx, uvicorn; print('✅ Dependencies installed')"
```

---

### **Step 4: Ollama Service Setup**

#### **Check Ollama Installation:**
```powershell
# Check if Ollama is running
curl http://localhost:11434/api/tags
```

#### **If Ollama Not Running:**
```powershell
# Download Ollama from https://ollama.ai
# Install and start Ollama service

# Pull required model
ollama pull deepseek-coder:1.3b

# Verify model
ollama list
```

#### **Start Ollama Model Service:**
```powershell
# Start Ollama service on port 5252
python ollama_model_service.py
```

**Expected:** Service running on `http://localhost:5252`

---

### **Step 5: Gateway Configuration**

#### **API Keys Setup:**
File: `personal_user_config.py`

```python
# Personal user configuration with unlimited access
PERSONAL_USER_CONFIG = {
    "user_id": "sahon_personal",
    "api_key": "sk-sahon-personal-2024",
    "daily_tokens": 999999999,
    "hourly_tokens": 999999999,
    "monthly_tokens": 999999999,
    "requests_per_minute": 999999999,
    "requests_per_hour": 999999999,
    "max_tokens_per_request": 999999999,
    "is_active": True,
    "tier": "owner",
    "unlimited": True
}

# Alternative keys for different tools
ALTERNATIVE_KEYS = {
    "vscode": "sk-sahon-vscode-2024",
    "cursor": "sk-sahon-cursor-2024",
    "api_testing": "sk-sahon-test-2024"
}
```

**Important:** Update API keys if needed

---

### **Step 6: Start Services**

#### **Start Gateway:**
```powershell
# Activate virtual environment
.\venv\Scripts\activate

# Start Gateway
python zombie_openai_router.py
```

**Expected:** Gateway running on `http://localhost:8001`

#### **Start All Agents (Windows Batch Script):**
```powershell
# Use provided batch script
.\start_all_windows.bat

# Or start individually
start python agents\bengali-nlp\main.py
start python agents\code-generation\main.py
start python agents\code-review\main.py
start python agents\documentation\main.py
start python agents\testing\main.py
start python agents\deployment\main.py
```

**Expected:** All agents running on ports 8002-8007

---

### **Step 7: Admin Panel Setup**

```powershell
# Navigate to admin directory
cd admin

# Install dependencies
npm install

# Start development server
npm run dev
```

**Expected:** Admin panel running on `http://localhost:3000`

---

### **Step 8: Verify Setup**

#### **Check Gateway Health:**
```powershell
curl http://localhost:8001/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "gateway": "healthy",
  "bengali_nlp": "healthy",
  "code_generation": "healthy",
  "code_review": "healthy",
  "documentation": "healthy",
  "testing": "healthy",
  "deployment": "healthy"
}
```

#### **Check Available Models:**
```powershell
curl http://localhost:8001/v1/models
```

**Expected:** List of available models including:
- `local-bengali-nlp`
- `local-code-gen`
- `local-code-review`
- `local-vision`
- `local-testing`
- `local-docs`
- `local-deploy`

#### **Test API Call:**
```powershell
curl -X POST http://localhost:8001/v1/chat/completions `
  -H "Authorization: Bearer sk-sahon-cursor-2024" `
  -H "Content-Type: application/json" `
  -d '{\"model\":\"local-code-gen\",\"messages\":[{\"role\":\"user\",\"content\":\"test\"}]}'
```

**Expected:** Success response with model output

---

## 🔧 Cursor IDE Configuration (Windows)

### **Step 1: Open Project in Cursor IDE**

1. Open Cursor IDE
2. File → Open Folder → Select `Open-AI-Gateway` folder

### **Step 2: Configure Models**

1. **Cursor Settings** (Ctrl+,)
2. **Models** tab
3. **"+ Add Custom Model"**

#### **Model Configuration:**
```
Model Name: local-code-gen
API Base URL: http://localhost:8001/v1
API Key: sk-sahon-cursor-2024
```

#### **Repeat for Other Models:**
- `local-bengali-nlp`
- `local-code-review`
- `local-vision`
- `local-testing`
- `local-docs`
- `local-deploy`

### **Step 3: Verify Configuration**

1. **Override OpenAI Base URL:** `http://localhost:8001/v1` ✅
2. **OpenAI API Key:** `sk-sahon-cursor-2024` ✅
3. **Models:** All local models added ✅

---

## 📋 Configuration Files Reference

### **Important Files:**

#### **1. `.cursor/settings.json`**
```json
{
  "cursor.ai": {
    "enabled": true,
    "defaultProvider": "local",
    "useLocalGateway": true,
    "gateway": {
      "url": "http://localhost:8001",
      "apiKey": "sk-sahon-cursor-2024",
      "defaultModel": "local-code-gen"
    }
  }
}
```

#### **2. `.vscode/settings.json`**
- Cursor IDE compatibility settings
- Model mappings
- Agent endpoints

#### **3. `.cursorrules`**
- Project rules
- Current state documentation
- Operational guidelines

#### **4. `personal_user_config.py`**
- API keys configuration
- User limits
- Rate limiting settings

---

## 🔍 Troubleshooting (Windows-Specific)

### **Problem 1: Port Already in Use**

**Solution:**
```powershell
# Find process using port
netstat -ano | findstr :8001

# Kill process (replace PID)
taskkill /PID <PID> /F
```

### **Problem 2: Python Not Found**

**Solution:**
```powershell
# Check Python installation
python --version

# If not found, add to PATH or use full path
C:\Python39\python.exe zombie_openai_router.py
```

### **Problem 3: Ollama Not Running**

**Solution:**
```powershell
# Check Ollama service
curl http://localhost:11434/api/tags

# If not running, start Ollama
# Download from https://ollama.ai
# Install and start service
```

### **Problem 4: Virtual Environment Not Activating**

**Solution:**
```powershell
# Use full path
.\venv\Scripts\Activate.ps1

# Or use Python directly
.\venv\Scripts\python.exe zombie_openai_router.py
```

### **Problem 5: Node Modules Installation Failed**

**Solution:**
```powershell
# Clear cache
npm cache clean --force

# Delete node_modules
Remove-Item -Recurse -Force node_modules

# Reinstall
npm install
```

---

## ✅ Verification Checklist

After setup, verify everything:

- [ ] Python environment activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Ollama running (`curl http://localhost:11434/api/tags`)
- [ ] Ollama model service running (`python ollama_model_service.py`)
- [ ] Gateway running (`curl http://localhost:8001/health`)
- [ ] All agents running (ports 8002-8007)
- [ ] Admin panel running (`npm run dev` in `admin/` folder)
- [ ] Models listed (`curl http://localhost:8001/v1/models`)
- [ ] API test successful (`curl -X POST http://localhost:8001/v1/chat/completions`)
- [ ] Cursor IDE configured (Settings → Models)
- [ ] Models added in Cursor IDE
- [ ] Test query working in Cursor IDE

---

## 🎯 Quick Start Commands (Windows)

### **Complete Setup Script:**

```powershell
# 1. Activate virtual environment
.\venv\Scripts\activate

# 2. Start Ollama model service (in separate terminal)
python ollama_model_service.py

# 3. Start Gateway (in separate terminal)
python zombie_openai_router.py

# 4. Start all agents (in separate terminal)
.\start_all_windows.bat

# 5. Start admin panel (in separate terminal)
cd admin
npm run dev
```

### **Verify All Services:**
```powershell
# Check all services
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health
curl http://localhost:8004/health
curl http://localhost:8005/health
curl http://localhost:8006/health
curl http://localhost:8007/health
```

---

## 📚 Additional Documentation

### **Related Guides:**
- `docs/setup/BEGINNER_GUIDE.md` - Beginner-friendly guide
- `docs/setup/QUICK_START.md` - Quick start instructions
- `docs/cursor-integration/CURSOR_IDE_MODELS_SETUP.md` - Cursor IDE setup
- `docs/cursor-integration/CURSOR_403_FIX_COMPLETE.md` - Troubleshooting
- `PROJECT_RULES.md` - Project rules and guidelines

---

## 🔐 API Keys Reference

### **Available API Keys:**
- `sk-sahon-personal-2024` - Personal unlimited access
- `sk-sahon-cursor-2024` - Cursor IDE access
- `sk-sahon-vscode-2024` - VS Code access
- `sk-sahon-test-2024` - Testing access

**All keys have unlimited access (owner tier)**

---

## 🎉 Summary

### **Complete Setup Includes:**
1. ✅ Python environment
2. ✅ Ollama service
3. ✅ Gateway (port 8001)
4. ✅ All agents (ports 8002-8007)
5. ✅ Admin panel (port 3000)
6. ✅ Cursor IDE configuration

### **Next Steps:**
1. Open Cursor IDE
2. Select project folder
3. Configure models
4. Start coding!

---

**Last Updated:** 2025-11-01  
**Maintained By:** ZombieCoder AI Assistant  
**Status:** Production Ready  
**Version:** 1.0.0-alpha

