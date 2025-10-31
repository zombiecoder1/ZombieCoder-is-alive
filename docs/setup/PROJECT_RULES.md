# ZombieCoder Gateway - Project Rules & Current State
# =====================================================
# 
# এই ফাইলটি প্রজেক্টের authentic current state এবং operational rules define করে
# কোন এজেন্ট বা AI assistant এই rules follow করবে

## 🎯 Project Current State (Authentic - Updated: 2025-11-01)

### ✅ Working Components:

#### 1. Gateway System:
- **File:** `zombie_openai_router.py`
- **Port:** 8001
- **Status:** ✅ Running
- **Features:**
  - OpenAI-compatible API
  - Smart routing to agents
  - Cache warmup system
  - Rate limiting
  - Connection pooling
  - Task queue management

#### 2. Agents (7 Active):
- **Bengali NLP** (8002) - ✅ Running
- **Code Generation** (8003) - ✅ Running
- **Code Review** (8004) - ✅ Running
- **Documentation** (8005) - ✅ Running
- **Testing** (8006) - ✅ Running
- **Deployment** (8007) - ✅ Running
- **Voice Processor** (8014) - Configured

#### 3. Model Service:
- **Ollama Service** (port 5252) - ✅ Running
- **Model:** deepseek-coder:1.3b
- **Integration:** All agents use this service

#### 4. Admin Panel:
- **Location:** `/admin/`
- **Status:** ⚠️ Dev server running, CSS parse issue (being fixed)
- **Components:**
  - Dashboard with Server Status
  - Agent Management
  - Model Management
  - Provider Management
  - Analytics, Commands, Prompts, Users pages

#### 5. Configuration Files:
- `.cursor/settings.json` - Cursor IDE auto-configuration
- `.vscode/settings.json` - VS Code/Cursor compatibility
- `.cursorrules` - Project rules
- `personal_user_config.py` - API keys configuration

---

## 📋 Operational Rules (Non-Negotiable)

### Rule 1: No Hallucination
- ❌ **কোনো imaginary বা assumption-based কাজ করা যাবে না**
- ✅ **শুধুমাত্র existing codebase-এ যা আছে তার উপর কাজ করতে হবে**
- ✅ **যদি কিছু unclear হয়, অবশ্যই প্রশ্ন করতে হবে**

### Rule 2: Current State Maintenance
- ✅ **বর্তমান অবস্থা maintain করতে হবে**
- ✅ **Admin panel-এর CSS issue আছে - এটা fix করা হচ্ছে**
- ✅ **Gateway এবং সব agents কাজ করছে - এটা maintain করতে হবে**
- ❌ **Working systems-এ unnecessary changes করা যাবে না**

### Rule 3: File Organization
- ❌ **অপ্রয়োজনীয় ফাইল/ফোল্ডার তৈরি করা যাবে না**
- ✅ **সব files/folders properly organized থাকবে**
- ✅ **Existing structure follow করতে হবে**

### Rule 4: Documentation Policy
- ❌ **Unnecessary documentation তৈরি করা যাবে না**
- ✅ **শুধুমাত্র user explicit request করলে documentation তৈরি করতে হবে**
- ✅ **Existing documentation update করা যাবে (যদি outdated হয়)**

### Rule 5: Step-by-Step Advancement
- ✅ **ধাপে ধাপে কাজ করতে হবে**
- ✅ **Current position track করতে হবে**
- ✅ **পরবর্তী planning clearly define করতে হবে**

### Rule 6: Agent Accountability
- ✅ **যদি কোনো এজেন্ট কাজ করতে না পারে, সে "unfit" declare করবে**
- ✅ **অন্য এজেন্টকে slot দিতে হবে**
- ❌ **মিথ্যা বা বিভ্রান্তিকর response দেওয়া যাবে না**

### Rule 7: Focus Maintenance
- ✅ **Current focus maintain করতে হবে**
- ✅ **Scope-এর বাইরে কাজ করা যাবে না**
- ✅ **User-এর explicit request অনুযায়ী কাজ করতে হবে**

---

## 🔄 Current Work Status

### Completed:
1. ✅ Gateway API integration
2. ✅ Server Status component added to admin panel
3. ✅ Cursor IDE configuration files created
4. ✅ Bengali NLP agent fixed (httpx integration)
5. ✅ PostCSS config updated

### In Progress:
1. ⚠️ Admin panel CSS parse error (fixing)
2. ⚠️ All pages testing (after CSS fix)

### Pending:
1. ⏳ Admin panel all tabs/pages testing
2. ⏳ Windows project integration (21 providers, 25 agents)
3. ⏳ Cursor API integration (if needed)

---

## 📁 Project Structure (Organized)

```
Open-AI-Gateway/
├── zombie_openai_router.py      # Main Gateway (port 8001)
├── ollama_model_service.py        # Model Service (port 5252)
├── agents/                       # All Agents
│   ├── bengali-nlp/             # Port 8002
│   ├── code-generation/          # Port 8003
│   ├── code-review/             # Port 8004
│   ├── documentation/           # Port 8005
│   ├── testing/                 # Port 8006
│   └── deployment/              # Port 8007
├── admin/                        # Admin Panel (Next.js)
│   ├── app/admin/               # Admin pages
│   ├── components/              # React components
│   └── package.json            # Dependencies
├── .cursor/                      # Cursor IDE config
│   └── settings.json            # Auto-configuration
├── .vscode/                      # VS Code config
│   └── settings.json            # Editor settings
├── orchestration/                # Orchestrator service
├── server/monitor/               # Dashboard & monitoring
└── logs/                         # System logs
```

---

## 🚀 Next Steps Planning

### Phase 1: Admin Panel Fix (Current)
1. Fix Tailwind CSS parse error
2. Test all admin pages
3. Verify Server Status component
4. Test Gateway integration

### Phase 2: Integration (Future)
1. Windows project providers integration (if approved)
2. Windows project agents integration (if approved)
3. Additional features as needed

---

## ⚠️ Important Notes for Agents

1. **এই rules-এর বাইরে যাওয়া নিষিদ্ধ**
2. **Unnecessary files/folders তৈরি করা যাবে না**
3. **Documentation শুধুমাত্র explicit request-এ**
4. **Current state maintain করতে হবে**
5. **যদি কাজ করতে না পারি, "unfit" declare করব**

---

## 🔐 API Keys & Configuration

### Current API Keys:
- `sk-sahon-personal-2024` - Personal unlimited access
- `sk-sahon-cursor-2024` - Cursor IDE access
- `sk-sahon-vscode-2024` - VS Code access
- `sk-sahon-test-2024` - Testing access

### Configuration Files:
- `personal_user_config.py` - API keys configuration
- `.cursor/settings.json` - Cursor IDE settings
- `.vscode/settings.json` - VS Code settings

---

## 📊 Service Status

- **Gateway:** http://localhost:8001 ✅
- **Ollama Service:** http://localhost:5252 ✅
- **All Agents:** Ports 8002-8007 ✅
- **Admin Panel:** http://localhost:3000 ⚠️ (CSS issue)

---

**Last Updated:** 2025-11-01
**Maintained By:** Current AI Assistant
**Status:** Active Development

