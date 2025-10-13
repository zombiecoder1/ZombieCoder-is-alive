#!/bin/bash

# ZombieCoder Real-Time Monitor Startup Script

echo "🧠 Starting ZombieCoder Real-Time Monitor..."

# Activate virtual environment
source ../../venv/bin/activate

# Start the monitor server
python3 rt_dashboard.py &

MONITOR_PID=$!

echo "✅ Monitor started on http://127.0.0.1:8200"
echo "📊 Dashboard: http://127.0.0.1:8200/monitor"
echo "📡 API Data: http://127.0.0.1:8200/monitor/data"
echo ""
echo "Process ID: $MONITOR_PID"
echo "To stop: kill $MONITOR_PID"
echo ""
echo "🔥 Monitor is running in background..."

