#!/bin/bash

# ZombieCoder Advanced Dashboard Startup Script

echo "🧠 Starting ZombieCoder Advanced Dashboard..."
echo "=============================================="

# Navigate to project root
cd /home/sahon/Desktop/Open-AI-Gateway

# Activate virtual environment
source venv/bin/activate

# Check dependencies
echo "📦 Checking dependencies..."
python3 -c "import fastapi, httpx, psutil, uvicorn" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️ Installing missing dependencies..."
    pip install fastapi httpx psutil uvicorn --quiet
fi

echo "✅ Dependencies ready"
echo ""
echo "🚀 Launching dashboard..."
echo ""

# Start the dashboard
python3 -m uvicorn server.monitor.rt_dashboard_pro:app --host 127.0.0.1 --port 8200 --reload &

DASHBOARD_PID=$!

sleep 2

echo ""
echo "=============================================="
echo "✅ Advanced Dashboard is LIVE!"
echo "=============================================="
echo ""
echo "🌐 Dashboard UI:    http://127.0.0.1:8200/monitor"
echo "📡 API Data:        http://127.0.0.1:8200/monitor/data"
echo "📁 Admin Report:    http://127.0.0.1:8200/monitor/admin-report"
echo "📦 Export Data:     http://127.0.0.1:8200/monitor/export"
echo "💬 Chat Endpoint:   http://127.0.0.1:8200/monitor/chat"
echo ""
echo "Process ID: $DASHBOARD_PID"
echo "To stop: kill $DASHBOARD_PID or ./stop_dashboard_pro.sh"
echo ""
echo "🔥 Dashboard running in background..."
echo "🔄 Auto-refresh enabled (2s intervals)"
echo ""

