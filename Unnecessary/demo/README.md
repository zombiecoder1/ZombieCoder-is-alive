# 🧠 ZombieCoder Automated Test Suite

Complete automated testing system for ZombieCoder AI Gateway and all agents.

## 📁 Directory Structure

```
demo/
├── system_integrity_test.sh    # Main test orchestrator
├── scripts/
│   ├── test_smart_routing.py   # Smart routing tests
│   └── test_streaming_performance.py  # Streaming vs non-streaming tests
├── results/
│   ├── system_full_report.json        # Smart routing results
│   ├── stream_vs_nonstream_report.json # Streaming performance results
│   └── test_summary.txt               # Human-readable summary
└── logs/
    ├── gateway.log                # Gateway logs
    ├── dashboard.log              # Dashboard logs
    ├── bengali_nlp.log            # Bengali NLP agent logs
    ├── smart_routing_test.log     # Test execution logs
    └── streaming_test.log         # Streaming test logs
```

## 🚀 Quick Start

### Run All Tests

```bash
cd /home/sahon/Desktop/Open-AI-Gateway/Unnecessary/demo
./system_integrity_test.sh
```

### Run Individual Tests

```bash
# Smart routing test only
cd scripts
python3 test_smart_routing.py

# Streaming performance test only
python3 test_streaming_performance.py
```

## 🧪 What Gets Tested

### 1. Service Health Checks
- Gateway (Port 8001)
- Dashboard (Port 8200)
- Bengali NLP (Port 8002)

### 2. Smart Routing Tests
- Bengali query routing
- English query routing
- Dashboard chat functionality
- Gateway direct access

### 3. Streaming Performance Tests
- Non-streaming mode (traditional)
- Streaming mode (real-time)
- Performance comparison
- Latency analysis

## 📊 Test Results

### Sample Output

```
╔═══════════════════════════════════════════════════════════════════╗
║       🧠 ZombieCoder System Integrity Test Suite                 ║
╚═══════════════════════════════════════════════════════════════════╝

📊 Phase 1: Checking Service Status
  ✅ Gateway is running on port 8001
  ✅ Dashboard is running on port 8200
  ✅ Bengali NLP is running on port 8002

🧪 Phase 3: Smart Routing Tests
  ✅ Smart Routing tests completed

🌊 Phase 4: Streaming Performance Tests
  ✅ Streaming performance tests completed

📄 Phase 5: Generating Summary Report
  ✅ Summary report generated
```

### Key Metrics

| Metric | Value | Status |
|--------|-------|--------|
| Services Healthy | 3/3 | ✅ |
| Tests Passed | 2/2 | ✅ |
| Avg Latency | ~325ms | ✅ |
| Non-Streaming Latency | ~54ms | ✅ |
| Streaming First Chunk | ~253ms | ⚠️ |

## 📄 Generated Reports

### 1. system_full_report.json

Contains detailed smart routing test results:
- Service health checks
- Gateway tests
- Dashboard tests
- Bengali NLP tests
- Latency measurements
- Response previews

### 2. stream_vs_nonstream_report.json

Contains streaming performance comparison:
- Non-streaming results
- Streaming results (first chunk + total)
- Performance comparison
- Speed improvements

### 3. test_summary.txt

Human-readable summary with:
- Service status
- Test results
- Quick metrics
- File locations

## 🔧 Configuration

### API Key
Update API key in test scripts if needed:
```python
API_KEY = "sk-sahon-personal-2024"
```

### Endpoints
Update endpoints in scripts:
```python
GATEWAY_URL = "http://127.0.0.1:8001"
DASHBOARD_URL = "http://127.0.0.1:8200"
```

### Test Questions
Modify test questions in scripts:
```python
TEST_QUESTIONS = [
    "Your question here",
]
```

## 🧾 Logs

All test execution logs are saved in `logs/`:
- `smart_routing_test.log` - Smart routing test output
- `streaming_test.log` - Streaming test output
- `gateway.log` - Gateway service logs
- `dashboard.log` - Dashboard service logs
- `bengali_nlp.log` - Bengali NLP agent logs

## 🐛 Troubleshooting

### Services Not Running

```bash
# Start manually
cd /home/sahon/Desktop/Open-AI-Gateway
source venv/bin/activate

# Gateway
python3 zombie_openai_router.py &

# Dashboard
python3 -m uvicorn server.monitor.rt_dashboard_pro:app --host 127.0.0.1 --port 8200 &

# Bengali NLP
cd agents/bengali-nlp
python3 main.py &
```

### Tests Failing

Check logs:
```bash
tail -f logs/*.log
```

Check service health:
```bash
curl http://127.0.0.1:8001/health
curl http://127.0.0.1:8200/
```

### Rate Limiting

If you get 429 errors, wait a minute or check personal user configuration:
```bash
cd /home/sahon/Desktop/Open-AI-Gateway
python3 personal_user_config.py
```

## 📈 Performance Benchmarks

### Expected Values

| Test | Expected | Acceptable Range |
|------|----------|------------------|
| Gateway Health | < 2s | < 5s |
| Bengali Query | < 100ms | < 500ms |
| Dashboard Chat | < 50ms | < 200ms |
| Non-Streaming | < 100ms | < 500ms |
| Streaming First Chunk | < 300ms | < 1s |

## 🎯 Use Cases

1. **Pre-Deployment Testing** - Run before deploying changes
2. **Performance Monitoring** - Track system performance over time
3. **Regression Testing** - Ensure new changes don't break existing functionality
4. **Load Testing** - Verify system handles expected load
5. **Integration Testing** - Test all components work together

## 📝 Adding New Tests

### Create New Test Script

```python
#!/usr/bin/env python3
"""Your test description"""

import json, time, requests

def test_your_feature():
    # Your test logic
    pass

if __name__ == "__main__":
    test_your_feature()
```

### Add to Main Script

Edit `system_integrity_test.sh`:
```bash
echo "🧪 Phase X: Your Test"
python3 scripts/your_test.py > logs/your_test.log 2>&1
```

## ✅ Test Checklist

Before running tests, ensure:
- [ ] Virtual environment activated
- [ ] All required services running
- [ ] Personal user configured
- [ ] No rate limit issues
- [ ] Sufficient disk space for logs
- [ ] Network connectivity (localhost)

## 🔐 Security Notes

- All tests run on localhost only
- No external API calls
- Personal API key used
- Logs may contain sensitive data
- Clean logs regularly

## 📞 Support

If tests fail consistently:
1. Check service logs
2. Verify configuration
3. Restart services
4. Check system resources
5. Review error messages

## 🎉 Success Criteria

Tests are successful when:
- ✅ All services healthy
- ✅ All tests pass
- ✅ Latency within acceptable range
- ✅ No errors in logs
- ✅ Reports generated successfully

---

**Version:** 1.0  
**Last Updated:** October 13, 2025  
**Author:** ZombieCoder Team  
**License:** MIT

