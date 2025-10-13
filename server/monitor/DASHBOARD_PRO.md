# 🧠 ZombieCoder Advanced Dashboard

## Overview

একটি **সম্পূর্ণ একীভূত Real-Time Dashboard** যা ZombieCoder সিস্টেমের সব দিক monitor করে।

## 🎯 Features

### 1️⃣ Real-Time System Monitoring
- ⚙️ CPU & Memory usage tracking
- 🔄 Auto-refresh every 2 seconds
- ⏸️ Pause/Resume functionality
- 📊 Live performance metrics

### 2️⃣ Advanced Service Tracking
- 8টি service/agent monitor
- Detailed metrics per agent:
  - Status (🟢 UP / 🔴 DOWN)
  - Model identification
  - Latency tracking
  - Memory hit counts
  - Routing frequency
  - Load percentage
  - Success rate
  - Last task executed

### 3️⃣ Smart Routing Visualization
- Total routes count
- Average success rate
- Active agents count
- Interactive doughnut chart
- Real-time routing efficiency

### 4️⃣ Agent Performance Charts
- Memory hit comparison
- Latency comparison
- Interactive bar chart
- Dual Y-axis visualization

### 5️⃣ Live AI Chat
- 💬 Direct chat with local AI gateway
- Real agent responses (no hallucination)
- Model identification
- Latency tracking per message
- Chat history
- Error handling

### 6️⃣ Admin Folder Audit
- Real file system scan
- Total files count
- Active files tracking
- Empty files detection
- Outdated files warning (>7 days)
- Detailed file list with:
  - File name
  - Size (human readable)
  - Last modified date
  - Days since modification
  - Status indicator

### 7️⃣ Data Export
- 📦 One-click JSON export
- Complete system snapshot
- Admin audit included
- Downloadable file
- Timestamped exports

## 🚀 Quick Start

### Start Dashboard

```bash
cd /home/sahon/Desktop/Open-AI-Gateway
./server/monitor/start_dashboard_pro.sh
```

### Access URLs

🌐 **Dashboard UI:**    http://127.0.0.1:8200/monitor  
📡 **API Data:**        http://127.0.0.1:8200/monitor/data  
📁 **Admin Report:**    http://127.0.0.1:8200/monitor/admin-report  
📦 **Export Data:**     http://127.0.0.1:8200/monitor/export  
💬 **Chat Endpoint:**   http://127.0.0.1:8200/monitor/chat (POST)

### Stop Dashboard

```bash
./server/monitor/stop_dashboard_pro.sh
```

## 📊 Dashboard Layout

```
┌─────────────────────────────────────────────────────────────────┐
│           🧠 ZombieCoder Advanced Dashboard                     │
│   Real-Time System Monitoring | Smart Routing | AI Chat         │
├─────────────────────────────────────────────────────────────────┤
│  [🔄 Refresh Now]  [📦 Export JSON]  [⏸️ Auto ON/OFF]          │
├─────────────────┬─────────────────┬─────────────────────────────┤
│ ⚙️ System       │ 🧩 Smart        │ 📁 Admin Audit              │
│   Metrics       │   Routing       │                             │
│                 │                 │ - Total Files               │
│ - CPU Usage     │ - Total Routes  │ - Active Files              │
│ - Memory Usage  │ - Success Rate  │ - Empty Files               │
│ - Response Time │ - Active Agents │ - Outdated Files            │
│                 │ [Chart]         │ [View Details]              │
├─────────────────┴─────────────────┴─────────────────────────────┤
│ 🔧 Services & Agents Status (Table)                             │
│ ┌──────────┬──────┬────────┬───────┬─────────┬──────┬─────┐   │
│ │ Service  │ Type │ Status │ Model │ Latency │ Hits │ ... │   │
│ ├──────────┼──────┼────────┼───────┼─────────┼──────┼─────┤   │
│ │ gateway  │ core │ 🟢 up  │ gpt-3 │  45ms   │ 118  │ ... │   │
│ └──────────┴──────┴────────┴───────┴─────────┴──────┴─────┘   │
├─────────────────────────────────────────────────────────────────┤
│ 📊 Agent Performance Chart                                      │
│ [Interactive Bar Chart: Memory Hits vs Latency]                 │
├─────────────────────────────────────────────────────────────────┤
│ 💬 AI Chat (Live)                                               │
│ ┌───────────────────────────────────────────────────────────┐  │
│ │ 🧠 ZombieCoder: Hello! Ask me anything!                   │  │
│ │ You: What is Python?                                       │  │
│ │ 🧠 ZombieCoder (gpt-3.5-turbo): Python is a programming...│  │
│ └───────────────────────────────────────────────────────────┘  │
│ [Type your message here...] [Send]                              │
└─────────────────────────────────────────────────────────────────┘
```

## 🔧 API Endpoints

### GET `/monitor`
Returns the full HTML dashboard UI

### GET `/monitor/data`
Returns comprehensive JSON with all system data

**Response:**
```json
{
  "timestamp": "2025-10-13 00:14:19",
  "cpu_percent": 42.5,
  "memory_percent": 51.4,
  "memory_used_gb": 7.97,
  "memory_total_gb": 15.49,
  "services": [
    {
      "name": "gateway",
      "type": "core",
      "status": "healthy",
      "model": "gpt-3.5-turbo",
      "latency_ms": 45.2,
      "memory_hit": 118,
      "routing_count": 38,
      "last_task": "chat_completion",
      "load_percent": 46.2,
      "success_rate": 97.5
    }
  ],
  "smart_routing": {
    "total_routes": 156,
    "avg_success_rate": 96.2,
    "active_agents": 6
  },
  "response_time_ms": 514.99
}
```

### GET `/monitor/admin-report`
Scans admin folder and returns file audit

**Response:**
```json
{
  "total_files": 152,
  "empty_files": 0,
  "outdated_files": 0,
  "active_files": 152,
  "scan_time": "2025-10-13 00:14:25",
  "files": [
    {
      "name": "main.py",
      "path": "admin/backend_sarver/main.py",
      "size": 26140,
      "size_human": "25.5 KB",
      "modified": "2025-10-09 13:07:13",
      "days_ago": 3,
      "status": "active"
    }
  ]
}
```

### POST `/monitor/chat`
Chat with local AI gateway

**Request:**
```json
{
  "content": "What is Python?"
}
```

**Response:**
```json
{
  "reply": "Python is a high-level programming language...",
  "model": "gpt-3.5-turbo",
  "latency_ms": 450.2,
  "timestamp": "2025-10-13 00:15:00",
  "success": true
}
```

### GET `/monitor/export`
Downloads complete system data as JSON file

## 🎨 UI Features

### Dark Theme
- Matrix-inspired green on black
- Glowing effects
- Smooth animations
- Responsive design

### Interactive Charts
- Chart.js powered visualizations
- Doughnut chart for routing success
- Bar chart for performance metrics
- Real-time updates

### Auto-Refresh
- Default: ON (every 2 seconds)
- Toggle button available
- Manual refresh option
- Visual feedback

### Chat Interface
- Clean message bubbles
- User/AI distinction
- Model identification
- Latency display
- Error handling
- Auto-scroll

## 📦 Dependencies

```
fastapi     - Web framework
httpx       - Async HTTP client
psutil      - System metrics
uvicorn     - ASGI server
chart.js    - Charts (CDN)
```

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    Browser (Client)                           │
│              http://127.0.0.1:8200/monitor                   │
└───────────────────────────┬──────────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────┐
│              Advanced Dashboard (FastAPI)                     │
│                     Port: 8200                               │
├──────────────────────────────────────────────────────────────┤
│  Endpoints:                                                   │
│  - /monitor          → HTML UI                               │
│  - /monitor/data     → System metrics                        │
│  - /monitor/chat     → AI chat proxy                         │
│  - /monitor/admin-report → File audit                        │
│  - /monitor/export   → JSON download                         │
└───────────┬─────────┬────────┬──────────┬────────────────────┘
            │         │        │          │
            ▼         ▼        ▼          ▼
    ┌──────────┐  ┌──────┐  ┌──────┐  ┌──────────┐
    │ Gateway  │  │Agents│  │ FS   │  │ psutil   │
    │  :8001   │  │:8002+│  │Scan  │  │(system)  │
    └──────────┘  └──────┘  └──────┘  └──────────┘
```

## 🔍 Service Configuration

Services monitored:

| Service | Port | Type | Description |
|---------|------|------|-------------|
| gateway | 8001 | core | Main API gateway |
| orchestrator | 8100 | core | Task orchestration |
| bengali_nlp | 8002 | agent | Bengali NLP processing |
| code_generation | 8003 | agent | Code generation |
| code_review | 8004 | agent | Code review |
| documentation | 8005 | agent | Documentation gen |
| testing | 8006 | agent | Testing automation |
| deployment | 8007 | agent | Deployment management |

## 📁 File Structure

```
server/monitor/
├── rt_dashboard_pro.py          # Advanced dashboard app
├── start_dashboard_pro.sh       # Startup script
├── stop_dashboard_pro.sh        # Stop script
├── DASHBOARD_PRO.md             # This file
├── rt_dashboard.py              # Basic dashboard (legacy)
├── start_monitor.sh             # Basic startup (legacy)
└── stop_monitor.sh              # Basic stop (legacy)
```

## 🧪 Testing

### Test API Connection
```bash
curl http://127.0.0.1:8200/
```

### Test Data Endpoint
```bash
curl http://127.0.0.1:8200/monitor/data | python3 -m json.tool
```

### Test Admin Report
```bash
curl http://127.0.0.1:8200/monitor/admin-report | python3 -m json.tool
```

### Test Chat
```bash
curl -X POST http://127.0.0.1:8200/monitor/chat \
  -H "Content-Type: application/json" \
  -d '{"content":"Hello"}'
```

## 🛠️ Troubleshooting

### Dashboard not starting?

1. **Check port 8200:**
   ```bash
   lsof -i :8200
   ```

2. **Check dependencies:**
   ```bash
   source venv/bin/activate
   python3 -c "import fastapi, httpx, psutil, uvicorn"
   ```

3. **Check logs:**
   ```bash
   tail -f logs/gateway.log
   ```

### Chat not working?

Gateway must be running on port 8001:
```bash
# Check if gateway is running
curl http://127.0.0.1:8001/health

# Start gateway if not running
cd /home/sahon/Desktop/Open-AI-Gateway
python3 zombie_openai_router.py
```

### Services showing as "down"?

Each service needs a `/health` endpoint:
```python
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": "2025-10-13 00:00:00",
        "model": "gpt-3.5-turbo",
        "memory_hit": 0,
        "routing_count": 0,
        "load_percent": 0,
        "success_rate": 100.0,
        "last_task": "idle"
    }
```

### Admin report showing error?

Admin folder must exist:
```bash
ls -la /home/sahon/Desktop/Open-AI-Gateway/admin
```

## 🔐 Security

⚠️ **Important:**
- Dashboard runs on localhost only (`127.0.0.1`)
- NOT suitable for external exposure without authentication
- No authentication implemented (local use only)
- Add authentication before production use

## 🎯 Use Cases

### 1. Development Monitoring
Monitor all services while developing new features

### 2. Performance Analysis
Track latency, memory hits, and routing efficiency

### 3. System Health Check
Quick overview of all service statuses

### 4. AI Testing
Test AI responses directly from dashboard

### 5. Admin Audit
Find outdated or empty files in admin folder

### 6. Data Export
Export system state for reporting or backup

## 🚀 Future Enhancements

- [ ] Historical data storage (time-series DB)
- [ ] Alert system (email/webhook notifications)
- [ ] User authentication & authorization
- [ ] Multiple dashboard themes
- [ ] Service restart capabilities
- [ ] Log viewer integration
- [ ] Custom health check intervals
- [ ] Grafana/Prometheus integration
- [ ] Mobile responsive improvements
- [ ] WebSocket for real-time updates

## 📊 Performance

- **Dashboard load time:** ~500ms
- **Data refresh interval:** 2 seconds
- **Chart update delay:** <100ms
- **Chat latency:** Depends on AI gateway
- **Admin scan time:** ~200ms for 150 files

## 🎓 Tips

1. **Keep it running:** Dashboard uses minimal resources
2. **Use auto-refresh:** Best for real-time monitoring
3. **Export regularly:** Create system snapshots
4. **Monitor chat latency:** Optimize AI gateway
5. **Check admin audit:** Clean up outdated files

---

**Version:** 2.0  
**Author:** ZombieCoder Team  
**Date:** October 2025  
**License:** MIT

**Live Demo:** http://127.0.0.1:8200/monitor (after starting)

