#!/bin/bash

# ZombieCoder Advanced Dashboard Stop Script

echo "🛑 Stopping ZombieCoder Advanced Dashboard..."

# Find and kill the dashboard process
DASHBOARD_PID=$(ps aux | grep "rt_dashboard_pro" | grep -v grep | awk '{print $2}')

if [ -z "$DASHBOARD_PID" ]; then
    echo "❌ No dashboard process found running"
    exit 1
fi

kill $DASHBOARD_PID

sleep 1

# Verify it's stopped
if ps -p $DASHBOARD_PID > /dev/null 2>&1; then
    echo "⚠️ Process still running, force killing..."
    kill -9 $DASHBOARD_PID
fi

echo "✅ Dashboard stopped (PID: $DASHBOARD_PID)"

