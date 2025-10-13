#!/bin/bash

# ZombieCoder Real-Time Monitor Stop Script

echo "🛑 Stopping ZombieCoder Real-Time Monitor..."

# Find and kill the monitor process
MONITOR_PID=$(ps aux | grep "rt_dashboard.py" | grep -v grep | awk '{print $2}')

if [ -z "$MONITOR_PID" ]; then
    echo "❌ No monitor process found running"
    exit 1
fi

kill $MONITOR_PID

sleep 1

# Verify it's stopped
if ps -p $MONITOR_PID > /dev/null 2>&1; then
    echo "⚠️ Process still running, force killing..."
    kill -9 $MONITOR_PID
fi

echo "✅ Monitor stopped (PID: $MONITOR_PID)"

