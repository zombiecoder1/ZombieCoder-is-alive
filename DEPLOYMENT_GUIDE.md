# 🚀 ZombieCoder Deployment Guide

## Quick Start (5 Minutes)

### Prerequisites
- Python 3.8+
- 8GB+ RAM
- Linux/macOS/Windows with WSL

---

## 📦 Option 1: Deploy from Snapshot

### Step 1: Extract
```bash
unzip ZombieCoder_Stable_Snapshot_YYYYMMDD_HHMMSS.zip
cd Open-AI-Gateway
```

### Step 2: Setup Python Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Launch Dashboard
```bash
./server/monitor/start_dashboard_pro.sh
```

### Step 5: Access
Open browser: http://127.0.0.1:8200/monitor

---

## 🧪 Verification Tests

### Test 1: API Health Check
```bash
curl http://127.0.0.1:8200/
```

**Expected Output:**
```json
{
    "message": "ZombieCoder Advanced Monitor API",
    "version": "2.0",
    "endpoints": {...}
}
```

### Test 2: System Data
```bash
curl http://127.0.0.1:8200/monitor/data | python3 -m json.tool
```

**Expected Output:**
```json
{
    "timestamp": "2025-10-13 00:27:21",
    "cpu_percent": 30.0,
    "memory_percent": 51.5,
    "services": [...]
}
```

### Test 3: Admin Audit
```bash
curl http://127.0.0.1:8200/monitor/admin-report | python3 -m json.tool
```

**Expected Output:**
```json
{
    "total_files": 152,
    "active_files": 152,
    "empty_files": 0,
    "outdated_files": 0
}
```

### Test 4: AI Chat
```bash
curl -X POST http://127.0.0.1:8200/monitor/chat \
  -H "Content-Type: application/json" \
  -d '{"content":"Hello, who are you?"}'
```

**Expected Output:**
```json
{
    "reply": "I am...",
    "model": "gpt-3.5-turbo",
    "latency_ms": 450,
    "success": true
}
```

---

## 🌐 Browser Verification

### Dashboard UI Tests

1. **Open Dashboard**  
   Navigate to: http://127.0.0.1:8200/monitor

2. **Check System Metrics**
   - ✅ CPU Usage displaying
   - ✅ Memory Usage displaying
   - ✅ Response Time < 1000ms

3. **Check Services Table**
   - ✅ 8 services listed
   - ✅ Status indicators (🟢/🔴)
   - ✅ Latency values
   - ✅ Memory hits

4. **Test Smart Routing**
   - ✅ Total routes count
   - ✅ Success rate percentage
   - ✅ Active agents count
   - ✅ Doughnut chart rendering

5. **Test AI Chat**
   - ✅ Type message in chat box
   - ✅ Click "Send" button
   - ✅ Receive AI response
   - ✅ Latency displayed

6. **Test Admin Audit**
   - ✅ File counts displayed
   - ✅ Active/Empty/Outdated breakdown
   - ✅ "View Details" button works
   - ✅ File list modal opens

7. **Test Data Export**
   - ✅ Click "Export JSON" button
   - ✅ File downloads
   - ✅ JSON valid format
   - ✅ Contains system_data + admin_audit

8. **Test Auto-Refresh**
   - ✅ Values update every 2s
   - ✅ Pause/Resume button works
   - ✅ Timestamp updates

---

## 🔧 Advanced Configuration

### Custom Port
Edit `rt_dashboard_pro.py`:
```python
uvicorn.run(app, host="127.0.0.1", port=8200)
```

### Service Endpoints
Edit `SERVICES` dict in `rt_dashboard_pro.py`:
```python
SERVICES = {
    "gateway": {"port": 8001, "type": "core"},
    "orchestrator": {"port": 8100, "type": "core"},
    # Add more services...
}
```

### Admin Folder Path
Edit `BASE_DIR` in `rt_dashboard_pro.py`:
```python
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ADMIN_DIR = BASE_DIR / "admin"
```

---

## 📊 Performance Benchmarks

| Metric | Expected Value |
|--------|---------------|
| Dashboard Load Time | < 1 second |
| API Response Time | < 500ms |
| Memory Usage | < 200MB |
| CPU Usage (idle) | < 5% |
| Auto-refresh Interval | 2 seconds |

---

## 🐛 Troubleshooting

### Issue: Dashboard won't start

**Check 1: Port already in use**
```bash
lsof -i :8200
```

**Solution:**
```bash
kill -9 <PID>
```

**Check 2: Dependencies missing**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: Chat not working

**Check: Gateway not running**
```bash
curl http://127.0.0.1:8001/health
```

**Solution:**
```bash
python3 zombie_openai_router.py &
```

### Issue: Services showing as "down"

**Cause:** Services need `/health` endpoint

**Solution:** Start the services or mock them:
```python
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model": "gpt-3.5-turbo",
        "memory_hit": 0,
        "routing_count": 0,
        "load_percent": 0,
        "success_rate": 100.0
    }
```

### Issue: Admin audit shows error

**Check: Admin folder exists**
```bash
ls -la admin/
```

**Solution:** Ensure `admin/` folder is present in project root

---

## 🔐 Security Checklist

- [ ] Dashboard runs on localhost only
- [ ] No external network exposure
- [ ] No authentication (local use only)
- [ ] Add auth before production deployment
- [ ] Use environment variables for secrets
- [ ] Enable HTTPS in production

---

## 📁 File Structure

```
Open-AI-Gateway/
├── server/
│   └── monitor/
│       ├── rt_dashboard_pro.py       # Main dashboard
│       ├── start_dashboard_pro.sh    # Start script
│       ├── stop_dashboard_pro.sh     # Stop script
│       ├── DASHBOARD_PRO.md          # Dashboard docs
│       └── __pycache__/              # (excluded from snapshot)
├── admin/
│   ├── app/                          # Next.js app
│   ├── components/                   # React components
│   ├── package.json                  # Node dependencies
│   └── README.md                     # Admin panel docs
├── agents/                           # AI agents
├── orchestration/                    # Orchestrator
├── logs/                             # Log files
├── zombie_openai_router.py           # Gateway router
├── requirements.txt                  # Python deps
├── create_snapshot.sh                # Snapshot creator
├── DEPLOYMENT_GUIDE.md               # This file
└── README.md                         # Main readme
```

---

## 🌐 URL Reference

| Service | URL |
|---------|-----|
| **Dashboard UI** | http://127.0.0.1:8200/monitor |
| **API Root** | http://127.0.0.1:8200/ |
| **System Data** | http://127.0.0.1:8200/monitor/data |
| **Admin Report** | http://127.0.0.1:8200/monitor/admin-report |
| **Export JSON** | http://127.0.0.1:8200/monitor/export |
| **Chat API** | http://127.0.0.1:8200/monitor/chat (POST) |

---

## 🚀 Production Deployment

### Docker Deployment

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN python3 -m venv venv && \
    . venv/bin/activate && \
    pip install -r requirements.txt

EXPOSE 8200

CMD ["./server/monitor/start_dashboard_pro.sh"]
```

**Build & Run:**
```bash
docker build -t zombiecoder-dashboard .
docker run -p 8200:8200 zombiecoder-dashboard
```

### Systemd Service

**File:** `/etc/systemd/system/zombiecoder-dashboard.service`
```ini
[Unit]
Description=ZombieCoder Dashboard
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/Open-AI-Gateway
ExecStart=/path/to/Open-AI-Gateway/server/monitor/start_dashboard_pro.sh
Restart=always

[Install]
WantedBy=multi-user.target
```

**Enable & Start:**
```bash
sudo systemctl enable zombiecoder-dashboard
sudo systemctl start zombiecoder-dashboard
sudo systemctl status zombiecoder-dashboard
```

---

## 📈 Monitoring & Maintenance

### Check Dashboard Status
```bash
ps aux | grep rt_dashboard_pro
```

### View Logs
```bash
tail -f logs/dashboard.log
```

### Restart Dashboard
```bash
./server/monitor/stop_dashboard_pro.sh
./server/monitor/start_dashboard_pro.sh
```

### Update Dependencies
```bash
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

---

## 💡 Tips & Best Practices

1. **Regular Backups**
   - Create snapshots weekly
   - Store in multiple locations
   - Test restore process

2. **Resource Monitoring**
   - Watch CPU/Memory usage
   - Set up alerts for high usage
   - Scale resources as needed

3. **Log Management**
   - Rotate logs regularly
   - Archive old logs
   - Monitor for errors

4. **Security Updates**
   - Update dependencies monthly
   - Review security advisories
   - Test updates in staging first

5. **Performance Tuning**
   - Adjust auto-refresh interval
   - Optimize database queries
   - Cache frequently accessed data

---

## 📞 Support & Resources

- **Documentation:** `DASHBOARD_PRO.md`
- **GitHub Issues:** (Add your repo URL)
- **Wiki:** (Add your wiki URL)
- **Discord/Slack:** (Add your community URL)

---

## 📝 Changelog

### v2.0 (2025-10-13)
- ✅ Advanced unified dashboard
- ✅ Real-time monitoring
- ✅ Smart routing visualization
- ✅ AI chat integration
- ✅ Admin folder audit
- ✅ JSON export functionality

### v1.0 (2025-10-12)
- ✅ Basic monitoring dashboard
- ✅ Service health checks
- ✅ System metrics

---

## ⚖️ License

MIT License - See LICENSE file for details

---

**Last Updated:** October 13, 2025  
**Version:** 2.0  
**Status:** Production Ready ✅

