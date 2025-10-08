#!/bin/bash

echo "🛑 ZombieCoder Open-AI-Gateway - Stopping All Services"
echo "=========================================================="

# Stop all agents
echo "Stopping all agent processes..."
pkill -f "python3.*agents.*main.py"

# Stop gateway
echo "Stopping gateway..."
pkill -f "zombie_openai_router.py"

sleep 2

# Check if anything is still running
REMAINING=$(ps aux | grep -E "(agents.*main\.py|zombie_openai_router)" | grep -v grep | wc -l)

if [ $REMAINING -eq 0 ]; then
    echo "✅ All services stopped successfully"
else
    echo "⚠️  Some processes still running. Force stopping..."
    pkill -9 -f "python3.*agents"
    pkill -9 -f "zombie_openai_router"
    sleep 1
    echo "✅ Force stop completed"
fi

# Check ports
echo ""
echo "🔍 Checking ports..."
ACTIVE_PORTS=$(netstat -tulpn 2>/dev/null | grep -E ':(8001|8002|8003|8004|8005|8006|8007)' || echo "")

if [ -z "$ACTIVE_PORTS" ]; then
    echo "✅ All ports cleared (8001-8007)"
else
    echo "⚠️  Some ports still in use:"
    echo "$ACTIVE_PORTS"
fi

echo ""
echo "=========================================================="
echo "✅ Shutdown complete!"
echo "=========================================================="

