# Windows Setup Guide - Complete Step-by-Step

## 🎯 এই Guide-এর Purpose

এই guide দেখে Windows-এ সম্পূর্ণ project setup করতে পারবেন:
- Git থেকে project download
- সব dependencies install
- Services start করা
- Test করা

---

## 📋 Prerequisites

### **Required Software:**
1. ✅ **Python 3.8+** - Download from [python.org](https://www.python.org/downloads/)
2. ✅ **Node.js 18+** - Download from [nodejs.org](https://nodejs.org/)
3. ✅ **Git** - Download from [git-scm.com](https://git-scm.com/download/win)
4. ✅ **Ollama** - Download from [ollama.ai](https://ollama.ai/download)
5. ✅ **VS Code** or **Cursor IDE** - Download from respective websites

### **Check Installations:**
```powershell
python --version
node --version
git --version
ollama --version
```

---

## 🚀 Step 1: Clone Project

```powershell
# Navigate to desired directory
cd C:\Projects

# Clone repository
git clone https://github.com/zombiecoder1/ZombieCoder-is-alive.git Open-AI-Gateway

# Enter project directory
cd Open-AI-Gateway
```

---

## 🐍 Step 2: Python Environment Setup

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Upgrade pip
python -m pip install --upgrade pip

# Install Python dependencies
pip install -r requirements.txt

# Verify installation
python -c "import fastapi, httpx, uvicorn; print('✅ Python dependencies installed')"
```

---

## 🦙 Step 3: Ollama Setup

### **3.1 Install Ollama:**
1. Download from [ollama.ai](https://ollama.ai/download)
2. Install the `.exe` file
3. Ollama service will start automatically

### **3.2 Pull Required Model:**
```powershell
# Pull deepseek-coder model
ollama pull deepseek-coder:1.3b

# Verify model
ollama list
```

**Expected Output:**
```
NAME                  ID
deepseek-coder:1.3b   abc123...
```

### **3.3 Start Ollama Model Service:**
```powershell
# In project directory
python ollama_model_service.py
```

**Keep this terminal open!** Service running on port 5252.

---

## 🔧 Step 4: Configure API Keys

### **Edit `personal_user_config.py`:**

File location: `personal_user_config.py`

```python
PERSONAL_USER_CONFIG = {
    "user_id": "sahon_personal",
    "api_key": "sk-sahon-personal-2024",  # Your API key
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
```

**Important:** Update API keys if needed.

---

## 🚀 Step 5: Start Gateway

### **New PowerShell Terminal:**
```powershell
# Navigate to project
cd C:\Projects\Open-AI-Gateway

# Activate virtual environment
.\venv\Scripts\activate

# Start Gateway
python zombie_openai_router.py
```

**Expected Output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8001
```

**Keep this terminal open!** Gateway running on port 8001.

---

## 🤖 Step 6: Start All Agents

### **Option 1: Use Batch Script (Recommended):**
```powershell
.\start_all_windows.bat
```

### **Option 2: Start Individually:**

**Terminal 1:**
```powershell
.\venv\Scripts\activate
python agents\bengali-nlp\main.py
```

**Terminal 2:**
```powershell
.\venv\Scripts\activate
python agents\code-generation\main.py
```

**Terminal 3:**
```powershell
.\venv\Scripts\activate
python agents\code-review\main.py
```

**Terminal 4:**
```powershell
.\venv\Scripts\activate
python agents\documentation\main.py
```

**Terminal 5:**
```powershell
.\venv\Scripts\activate
python agents\testing\main.py
```

**Terminal 6:**
```powershell
.\venv\Scripts\activate
python agents\deployment\main.py
```

**Expected:** All agents running on ports 8002-8007.

---

## 🌐 Step 7: Start Admin Panel

### **New PowerShell Terminal:**
```powershell
# Navigate to admin directory
cd C:\Projects\Open-AI-Gateway\admin

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```

**Expected Output:**
```
  ▲ Next.js 14.x.x
  - Local:        http://localhost:3000
  - Ready in Xs
```

**Admin Panel:** http://localhost:3000

---

## ✅ Step 8: Verify Setup

### **8.1 Check Gateway Health:**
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

### **8.2 Check Available Models:**
```powershell
curl http://localhost:8001/v1/models
```

**Expected:** List of 19+ models

### **8.3 Test API Call:**
```powershell
curl -X POST http://localhost:8001/v1/chat/completions `
  -H "Authorization: Bearer sk-sahon-cursor-2024" `
  -H "Content-Type: application/json" `
  -d '{\"model\":\"local-code-gen\",\"messages\":[{\"role\":\"user\",\"content\":\"test\"}]}'
```

**Expected:** Success response with generated content

---

## 🎯 Step 9: Cursor IDE Configuration

### **9.1 Open Project:**
1. Open Cursor IDE
2. File → Open Folder
3. Select `C:\Projects\Open-AI-Gateway`

### **9.2 Configure Models:**
1. Cursor Settings (Ctrl+,)
2. Models tab
3. "+ Add Custom Model"

**For each model:**
```
Model Name: local-code-gen
API Base URL: http://localhost:8001/v1
API Key: sk-sahon-cursor-2024
```

**Models to add:**
- `local-code-gen`
- `local-bengali-nlp`
- `local-code-review`
- `local-vision`
- `local-testing`
- `local-docs`
- `local-deploy`

### **9.3 Verify:**
- Override OpenAI Base URL: `http://localhost:8001/v1` ✅
- OpenAI API Key: `sk-sahon-cursor-2024` ✅
- Models added ✅

---

## 🔍 Troubleshooting

### **Problem 1: Port Already in Use**
```powershell
# Find process using port
netstat -ano | findstr :8001

# Kill process (replace PID)
taskkill /PID <PID> /F
```

### **Problem 2: Python Not Found**
```powershell
# Check Python installation
python --version

# If not found, add to PATH or use full path
C:\Python39\python.exe zombie_openai_router.py
```

### **Problem 3: Ollama Not Running**
```powershell
# Check Ollama service
curl http://localhost:11434/api/tags

# If not running, start Ollama from Start Menu
# Or run: ollama serve
```

### **Problem 4: Virtual Environment Not Activating**
```powershell
# Use full path
.\venv\Scripts\Activate.ps1

# Or use Python directly
.\venv\Scripts\python.exe zombie_openai_router.py
```

### **Problem 5: Node Modules Installation Failed**
```powershell
# Clear cache
npm cache clean --force

# Delete node_modules
Remove-Item -Recurse -Force node_modules

# Reinstall
npm install
```

---

## ✅ Complete Setup Checklist

After setup, verify everything:

- [ ] Python 3.8+ installed
- [ ] Node.js 18+ installed
- [ ] Git installed
- [ ] Ollama installed and running
- [ ] Project cloned from Git
- [ ] Virtual environment created and activated
- [ ] Python dependencies installed
- [ ] Ollama model pulled (`deepseek-coder:1.3b`)
- [ ] Ollama model service running (port 5252)
- [ ] Gateway running (port 8001)
- [ ] All agents running (ports 8002-8007)
- [ ] Admin panel running (port 3000)
- [ ] Gateway health check successful
- [ ] Models listed successfully
- [ ] API test successful
- [ ] Cursor IDE configured
- [ ] Models added in Cursor IDE
- [ ] Test query working in Cursor IDE

---

## 🚀 Quick Start Commands (All-in-One)

### **Complete Setup Script:**

```powershell
# 1. Clone project
git clone https://github.com/zombiecoder1/ZombieCoder-is-alive.git Open-AI-Gateway
cd Open-AI-Gateway

# 2. Python setup
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# 3. Ollama model (in separate terminal)
ollama pull deepseek-coder:1.3b

# 4. Start Ollama service (in separate terminal)
python ollama_model_service.py

# 5. Start Gateway (in separate terminal)
.\venv\Scripts\activate
python zombie_openai_router.py

# 6. Start all agents (in separate terminal)
.\start_all_windows.bat

# 7. Start admin panel (in separate terminal)
cd admin
npm install
npm run dev
```

---

## 📊 Service Ports Reference

| Service | Port | URL |
|---------|------|-----|
| Gateway | 8001 | http://localhost:8001 |
| Bengali NLP | 8002 | http://localhost:8002 |
| Code Generation | 8003 | http://localhost:8003 |
| Code Review | 8004 | http://localhost:8004 |
| Documentation | 8005 | http://localhost:8005 |
| Testing | 8006 | http://localhost:8006 |
| Deployment | 8007 | http://localhost:8007 |
| Ollama Service | 5252 | http://localhost:5252 |
| Admin Panel | 3000 | http://localhost:3000 |

---

## 🎉 Success Indicators

### **Everything is working if:**
- ✅ Gateway health check returns `{"status":"healthy"}`
- ✅ All agents show `"healthy"` status
- ✅ Models list shows 19+ models
- ✅ API test returns success response
- ✅ Admin panel loads at http://localhost:3000
- ✅ Cursor IDE can select models and get responses

---

## 📚 Additional Resources

- **Project Overview:** `PROJECT_OVERVIEW.md`
- **Technical Documentation:** `TECHNICAL_DOCUMENTATION.md`
- **Quick Start:** `docs/setup/QUICK_START.md`
- **Cursor Integration:** `docs/cursor-integration/CURSOR_IDE_MODELS_SETUP.md`

---

## 🆘 Need Help?

If you encounter issues:
1. Check all services are running
2. Verify ports are not in use
3. Check logs in terminal windows
4. Review troubleshooting section above

---

**Last Updated:** 2025-11-01  
**Status:** Complete Setup Guide  
**Tested On:** Windows 10/11

