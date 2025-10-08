#!/bin/bash

# ZombieCoder Multi-Agent System Stop Script

echo "🛑 Stopping ZombieCoder Multi-Agent System..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to kill process on port (Windows compatible)
kill_port() {
    local port=$1
    # Use netstat for Windows compatibility
    local pids=$(netstat -ano | grep ":$port " | awk '{print $5}' | sort -u)
    if [ ! -z "$pids" ]; then
        echo -e "${YELLOW}Stopping processes on port $port: $pids${NC}"
        for pid in $pids; do
            taskkill //F //PID $pid 2>/dev/null || kill -9 $pid 2>/dev/null
        done
        return 0
    else
        echo -e "${BLUE}No processes found on port $port${NC}"
        return 1
    fi
}

# Stop all agents
PORTS=(8001 8002 8003 8004 8005 8006 8007 8014)

for port in "${PORTS[@]}"; do
    kill_port $port
done

# Kill any remaining zombie processes (Windows compatible)
echo -e "${BLUE}Cleaning up any remaining processes...${NC}"
taskkill //F //IM python.exe //FI "WINDOWTITLE eq main.py*" 2>/dev/null || true
taskkill //F //IM python.exe //FI "WINDOWTITLE eq zombie_openai_router.py*" 2>/dev/null || true

# Clean up PID file
if [ -f /tmp/zombiecoder_pids.txt ]; then
    rm /tmp/zombiecoder_pids.txt
fi

echo -e "${GREEN}✅ All agents stopped successfully!${NC}"
