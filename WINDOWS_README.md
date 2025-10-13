# 🧠 ZombieCoder - Windows Edition

Complete AI Gateway and Monitoring System for Windows

## 🚀 Quick Start (Windows)

### Prerequisites
- Python 3.8+ installed
- pip available
- 8GB+ RAM

### Installation Steps

#### 1. Extract ZIP
```cmd
Right-click → Extract All
```

#### 2. Install Python Dependencies
```cmd
python -m pip install -r requirements.txt
```

#### 3. Setup Personal User
```cmd
python personal_user_config.py
```

#### 4. Start All Services
```cmd
START_ALL_WINDOWS.bat
```

#### 5. Access Dashboard
Open browser: http://127.0.0.1:8200/monitor

### Stop Services
```cmd
STOP_ALL_WINDOWS.bat
```

---

## 📁 What's Included

### Core Components
- ✅ **Gateway** (zombie_openai_router.py) - Port 8001
- ✅ **Dashboard** (server/monitor/rt_dashboard_pro.py) - Port 8200
- ✅ **Bengali NLP Agent** (agents/bengali-nlp/) - Port 8002
- ✅ **Test Suite** (Unnecessary/demo/) - Automated testing

### Windows Scripts
- ✅ `START_ALL_WINDOWS.bat` - Start all services
- ✅ `STOP_ALL_WINDOWS.bat` - Stop all services
- ✅ `Unnecessary/demo/START_TESTS_WINDOWS.bat` - Run tests

### Documentation
- ✅ `README.md` - Main documentation
- ✅ `DEPLOYMENT_GUIDE.md` - Deployment guide
- ✅ `AGENTS.md` - Agent system documentation
- ✅ `server/monitor/DASHBOARD_PRO.md` - Dashboard guide
- ✅ `Unnecessary/demo/README.md` - Test suite guide

---

## 🌐 Access URLs

| Service | URL |
|---------|-----|
| **Dashboard** | http://127.0.0.1:8200/monitor |
| **Gateway** | http://127.0.0.1:8001/ |
| **API Docs** | http://127.0.0.1:8001/docs |

---

## 🧪 Run Tests

```cmd
cd Unnecessary\demo
START_TESTS_WINDOWS.bat
```

Tests will generate reports in `Unnecessary\demo\results\`

---

## 📊 Features

✅ Real-time system monitoring  
✅ 8 AI agents support  
✅ Smart routing with visualization  
✅ Live AI chat integration  
✅ Admin folder audit  
✅ JSON data export  
✅ Interactive performance charts  
✅ Automated testing suite  
✅ Bengali language support  

---

## 🐛 Troubleshooting

### Port Already in Use
```cmd
netstat -ano | findstr :8001
taskkill /PID <PID> /F
```

### Python Not Found
Add Python to PATH or use full path:
```cmd
C:\Python310\python.exe zombie_openai_router.py
```

### Dependencies Missing
```cmd
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

---

## 📝 Configuration

### Personal API Key
Edit `personal_user_config.py`:
```python
PERSONAL_USER_CONFIG = {
    "api_key": "sk-sahon-personal-2024",
    "daily_tokens": 1000000,
    ...
}
```

### Service Ports
Edit respective files to change ports:
- Gateway: `zombie_openai_router.py` (Port 8001)
- Dashboard: `server/monitor/rt_dashboard_pro.py` (Port 8200)
- Bengali NLP: `agents/bengali-nlp/main.py` (Port 8002)

---

## 🔐 Security

⚠️ All services run on localhost (127.0.0.1)  
⚠️ Not suitable for external access without authentication  
⚠️ Personal use only  

---

## 📞 Support

- Documentation: See `DEPLOYMENT_GUIDE.md`
- Test Suite: See `Unnecessary/demo/README.md`
- Agent System: See `AGENTS.md`

---

**Version:** 2.0 (Windows Edition)  
**Last Updated:** October 13, 2025  
**License:** MIT  
**Status:** Production Ready ✅

