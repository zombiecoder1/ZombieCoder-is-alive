# 🧠 ZombieCoder Real-Time Monitor

## Overview

এটি একটি Real-Time Dashboard যা ZombieCoder সিস্টেমের সব এজেন্ট ও সার্ভিসের স্ট্যাটাস মনিটর করে।

## Features

✅ **Real-Time Monitoring**
- প্রতি 2 সেকেন্ডে অটো-রিফ্রেশ
- সব service এর live status
- Latency tracking
- Model/Provider identification

✅ **System Metrics**
- CPU Usage
- Memory Usage
- Response Time

✅ **Service Tracking**
- Gateway (Port: 8001)
- Orchestrator (Port: 8100)
- Bengali NLP (Port: 8002)
- Code Generation (Port: 8003)
- Code Review (Port: 8004)
- Documentation (Port: 8005)
- Testing (Port: 8006)
- Deployment (Port: 8007)

## Quick Start

### 1. Start Monitor

```bash
cd /home/sahon/Desktop/Open-AI-Gateway/server/monitor
./start_monitor.sh
```

### 2. Access Dashboard

🌐 **Web UI:** http://127.0.0.1:8200/monitor  
📡 **API Data:** http://127.0.0.1:8200/monitor/data

### 3. Stop Monitor

```bash
./stop_monitor.sh
```

## Manual Start

```bash
cd /home/sahon/Desktop/Open-AI-Gateway
source venv/bin/activate
python3 server/monitor/rt_dashboard.py
```

## API Endpoints

### GET `/`
Root endpoint with API information

**Response:**
```json
{
    "message": "ZombieCoder Monitor API",
    "endpoints": ["/monitor", "/monitor/data"]
}
```

### GET `/monitor`
Web UI dashboard (HTML)

### GET `/monitor/data`
Real-time JSON data

**Response:**
```json
{
    "timestamp": "2025-10-12 23:06:30",
    "cpu_percent": 38.2,
    "memory_percent": 53.3,
    "services": [
        {
            "name": "gateway",
            "status": "healthy",
            "latency_ms": 45.2,
            "model": "gpt-3.5-turbo"
        }
    ],
    "response_time_ms": 514.99
}
```

## Service Status Indicators

| Icon | Status | Description |
|------|--------|-------------|
| 🟢 | Healthy/Running | Service operational |
| 🔴 | Down | Service not responding |

## Dependencies

- `fastapi` - Web framework
- `httpx` - Async HTTP client
- `psutil` - System metrics
- `uvicorn` - ASGI server

## Configuration

Services are defined in `rt_dashboard.py`:

```python
SERVICES = {
    "gateway": 8001,
    "orchestrator": 8100,
    "bengali_nlp": 8002,
    "code_generation": 8003,
    "code_review": 8004,
    "documentation": 8005,
    "testing": 8006,
    "deployment": 8007,
}
```

## Troubleshooting

### Monitor not starting?

1. Check if port 8200 is already in use:
   ```bash
   lsof -i :8200
   ```

2. Check dependencies:
   ```bash
   source venv/bin/activate
   python3 -c "import fastapi, httpx, psutil, uvicorn"
   ```

3. Check logs:
   ```bash
   tail -f ../../logs/gateway.log
   ```

### Services showing as "down"?

Services must have a `/health` endpoint that returns:
```json
{
    "status": "healthy",
    "timestamp": "2025-10-12 23:00:00",
    "model": "model-name"
}
```

## Architecture

```
┌─────────────────────────────────────┐
│   Browser (127.0.0.1:8200/monitor)  │
└──────────────┬──────────────────────┘
               │ Auto-refresh every 2s
               ▼
┌─────────────────────────────────────┐
│   Monitor Dashboard (FastAPI)       │
│   Port: 8200                        │
└──────────────┬──────────────────────┘
               │
               ├──► Gateway (8001)
               ├──► Orchestrator (8100)
               ├──► Bengali NLP (8002)
               ├──► Code Generation (8003)
               ├──► Code Review (8004)
               ├──► Documentation (8005)
               ├──► Testing (8006)
               └──► Deployment (8007)
```

## Files

```
server/monitor/
├── rt_dashboard.py       # Main dashboard application
├── start_monitor.sh      # Start script
├── stop_monitor.sh       # Stop script
└── README.md            # This file
```

## Features in Detail

### Auto-Refresh
Dashboard automatically refreshes every 2 seconds using JavaScript `setInterval`.

### Health Checks
Each service is pinged at its `/health` endpoint with a 3-second timeout.

### System Metrics
Uses `psutil` to gather:
- CPU percentage
- Memory usage percentage

### Response Time Tracking
Measures how long it takes to gather all service health data.

## Integration with ZombieCoder

This monitor is designed to work with the ZombieCoder agent system. Each agent should implement a `/health` endpoint.

### Example Health Endpoint

```python
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "model": "gpt-3.5-turbo",
        "agent": "bengali_nlp"
    }
```

## Security Notes

⚠️ This monitor runs on localhost only (`127.0.0.1`).  
⚠️ Do NOT expose port 8200 to external networks without proper authentication.

## Future Enhancements

- [ ] Historical data logging
- [ ] Alert notifications
- [ ] Service restart capabilities
- [ ] Custom health check intervals
- [ ] Authentication/Authorization
- [ ] Grafana integration

---

**Version:** 1.0  
**Author:** ZombieCoder Team  
**License:** MIT

