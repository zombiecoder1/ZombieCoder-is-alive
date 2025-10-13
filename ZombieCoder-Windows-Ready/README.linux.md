# 🌐 Open-AI-Gateway

একটি সম্পূর্ণ OpenAI-compatible Multi-Agent Gateway System যা ৬টি বিশেষায়িত AI এজেন্ট নিয়ে গঠিত।

## ✨ Features

- 🤖 **৬টি বিশেষায়িত এজেন্ট** - Bengali NLP, Code Generation, Code Review, Documentation, Testing, Deployment
- 🌊 **Live Streaming Support** - Real-time response streaming
- 🎯 **Intelligent Routing** - Content-based automatic agent selection
- 🔄 **Task Queue System** - Async task management
- 💾 **Connection Pool** - Optimized connection handling
- 🔥 **Cache System** - Response caching for faster performance
- 🌍 **CORS Enabled** - সব origin থেকে access সম্ভব
- 🇧🇩 **Bengali Support** - বাংলা ভাষা সমর্থন

## 📁 প্রজেক্ট স্ট্রাকচার

```
Open-AI-Gateway/
├── 🌐 zombie_openai_router.py      # Main Gateway (Port 8001)
├── 📋 async_task_queue.py           # Task Queue Management
├── 🔗 connection_pool_monitor.py    # Connection Pool Monitor
├── 🔥 optimized_cache_warmup.py     # Cache Warmup System
├── 📦 requirements.txt              # Python Dependencies
├── 🐳 docker-compose.yml            # Docker Configuration
├── 🚀 start_all_agents.sh           # Start All Agents Script
├── 🛑 stop_all_agents.sh            # Stop All Services Script
│
├── 📂 agents/                       # AI Agents (6 Active)
│   ├── bengali-nlp/                 # Port 8002 - বাংলা প্রশ্ন processing
│   ├── code-generation/             # Port 8003 - Code তৈরি
│   ├── code-review/                 # Port 8004 - Code review
│   ├── documentation/               # Port 8005 - Documentation তৈরি
│   ├── testing/                     # Port 8006 - Test case তৈরি
│   └── deployment/                  # Port 8007 - Deployment config
│
├── 📊 logs/                         # Active System Logs
├── 🐍 venv/                         # Python Virtual Environment
├── 🎨 frontend/                     # Frontend Components (Optional)
│
└── 💾 Unnecessary/                  # Backup Files (~3MB)
    ├── test-files/                  # Test scripts backup
    ├── docs-backup/                 # Documentation backup
    ├── logs-backup/                 # Old logs
    ├── databases-backup/            # Old databases
    ├── reports-backup/              # Performance reports
    ├── windows-build/               # Windows platform files
    ├── development-files/           # Extra dev folders
    └── README.md                    # Backup documentation
```

## 🚀 Quick Start

### ১. ডিপেন্ডেন্সি ইনস্টল

```bash
# Virtual environment activate
source venv/bin/activate

# Dependencies install
pip install -r requirements.txt
```

### ২. সব এজেন্ট চালু করুন

```bash
# সব agents চালু
bash start_all_agents.sh

# Gateway চালু (আলাদা)
python zombie_openai_router.py
```

### ৩. স্ট্যাটাস চেক

```bash
# Health check
curl http://localhost:8001/health

# Models list
curl http://localhost:8001/v1/models
```

## 📡 API Endpoints

### Base URL
```
http://localhost:8001
```

### Main Endpoints

| Endpoint | Method | বিবরণ |
|----------|--------|-------|
| `/health` | GET | সিস্টেম health check |
| `/v1/chat/completions` | POST | Chat completion API |
| `/v1/models` | GET | Available models list |
| `/v1/audio/speech` | POST | Text-to-speech |
| `/docs` | GET | API documentation (Swagger UI) |

### Example Usage

**Non-streaming Request:**
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-key" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [{"role": "user", "content": "হ্যালো"}],
    "stream": false
  }'
```

**Streaming Request:**
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-key" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [{"role": "user", "content": "হ্যালো"}],
    "stream": true
  }'
```

## 🤖 Available Models & Routing

| Model | Agent | পোর্ট | ব্যবহার |
|-------|-------|------|---------|
| `gpt-3.5-turbo` | Bengali NLP | 8002 | বাংলা প্রশ্ন |
| `codex` | Code Generation | 8003 | Code তৈরি |
| `gpt-4` | Code Review | 8004 | Code review |
| `claude-instant` | Documentation | 8005 | Documentation |
| `gpt-4-turbo` | Testing | 8006 | Test cases |
| `davinci-codex` | Deployment | 8007 | Deployment |

## 🛠️ Management Commands

### সব সার্ভিস চালু
```bash
# এজেন্টগুলো চালু
bash start_all_agents.sh

# Gateway চালু (background)
nohup python zombie_openai_router.py > logs/gateway.log 2>&1 &
```

### সব বন্ধ করুন
```bash
# সব সার্ভিস বন্ধ
bash stop_all_agents.sh

# Gateway বন্ধ
pkill -f zombie_openai_router.py
```

### স্ট্যাটাস চেক
```bash
# Running services
ps aux | grep -E "(zombie_openai_router|main\.py)" | grep -v grep

# Active ports
ss -tulpn | grep -E ":(8001|8002|8003|8004|8005|8006|8007)"

# Health status
curl -s http://localhost:8001/health | python3 -m json.tool
```

## 🎯 Agent Smart Routing

Gateway স্বয়ংক্রিয়ভাবে content analyze করে সঠিক agent-এ route করে:

- 🇧🇩 **বাংলা characters** → Bengali NLP
- 💻 **"generate", "create", "write code"** → Code Generation
- 🔍 **"review", "check", "analyze"** → Code Review
- 📝 **"documentation", "readme", "doc"** → Documentation
- 🧪 **"test", "unit test", "pytest"** → Testing
- 🚀 **"deploy", "docker", "kubernetes"** → Deployment

## ⚙️ Configuration

### CORS Settings
```python
# সব origin allow
allow_origins=["*"]
allow_methods=["*"]
allow_headers=["*"]
```

### Optimizations
- ✅ **Task Queue**: Async task processing
- ✅ **Connection Pool**: Optimized connections
- ✅ **Cache System**: Response caching
- ✅ **Streaming**: Real-time responses

## 📊 System Requirements

- **Python**: 3.12+ (3.12.3 tested)
- **RAM**: 4GB minimum (8GB recommended)
- **Ports**: 8001-8007 (free)
- **OS**: Linux (Ubuntu tested), Windows compatible

## 🔧 Troubleshooting

### পোর্ট already in use
```bash
# পোর্ট চেক করুন
ss -tulpn | grep :8001

# প্রসেস kill করুন
pkill -f zombie_openai_router.py
```

### এজেন্ট start না হলে
```bash
# লগ দেখুন
tail -f agents/bengali-nlp/logs/bengali_nlp.log

# Manually চালু করুন
cd agents/bengali-nlp
python main.py
```

## 📦 Backup Files

Unnecessary folder-এ (~3MB) সব old/test files সংরক্ষিত আছে:
- Test scripts
- Old documentation
- Performance reports
- Development files
- Windows build

প্রয়োজনে এগুলো পুনরুদ্ধার করা যাবে।

## 🤝 Contributing

এই প্রজেক্ট production-ready এবং clean। নতুন features যোগ করতে চাইলে:
1. প্রয়োজনীয় agent modify করুন
2. Gateway routing update করুন (প্রয়োজনে)
3. Test করুন
4. Documentation আপডেট করুন

## 📝 License

Open Source Project

## 🎉 Credits

- **Developed by**: Mohammad Bhai
- **Optimized by**: Claude Sonnet 4.5 (Anthropic AI)
- **Agents**: Bengali NLP, Code Gen, Code Review, Documentation, Testing, Deployment

---

**Status**: ✅ Production Ready | **Version**: 3.0.0 | **Last Updated**: 2025-10-08
