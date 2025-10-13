#!/bin/bash

echo "🛑 Stopping Orchestrator Service..."
echo "=========================================="

cd "$(dirname "$0")"

# Find orchestrator processes
PIDS=$(ps aux | grep "services.orchestrator_main:app" | grep -v grep | awk '{print $2}')

if [ -z "$PIDS" ]; then
    echo "⚠️  No orchestrator process found running"
    exit 0
fi

# Stop all orchestrator processes
for PID in $PIDS; do
    echo "Stopping process $PID..."
    kill $PID
done

sleep 2

# Force kill if still running
REMAINING=$(ps aux | grep "services.orchestrator_main:app" | grep -v grep | awk '{print $2}')
if [ ! -z "$REMAINING" ]; then
    echo "⚠️  Force stopping remaining processes..."
    for PID in $REMAINING; do
        kill -9 $PID
    done
fi

# Check if port is free
if lsof -Pi :8100 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "⚠️  Port 8100 still in use. Killing process..."
    lsof -ti:8100 | xargs kill -9
fi

echo "✅ Orchestrator stopped successfully"
echo ""
echo "🔍 To check status:"
echo "   ps aux | grep orchestrator"
echo "   lsof -i :8100"

