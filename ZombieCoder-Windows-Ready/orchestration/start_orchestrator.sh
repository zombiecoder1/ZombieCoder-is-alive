#!/bin/bash

echo "🚀 Starting Orchestrator Service..."
echo "=========================================="

cd "$(dirname "$0")"

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found! Creating from .env.example..."
    cp .env.example .env
    echo "✅ Please edit .env file with your configurations"
    echo "   Then run this script again."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "../venv" ]; then
    echo "⚠️  Virtual environment not found at ../venv"
    echo "   Please activate your Python virtual environment first"
    exit 1
fi

# Activate virtual environment
source ../venv/bin/activate

# Check if requirements are installed
echo "📦 Checking dependencies..."
python -c "import fastapi, uvicorn" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Dependencies not installed. Installing..."
    pip install -r requirements.txt
fi

# Create logs directory
mkdir -p logs reports

# Check if port 8100 is available
if lsof -Pi :8100 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "⚠️  Port 8100 is already in use!"
    echo "   Stop the existing service first with: ./stop_orchestrator.sh"
    exit 1
fi

# Start orchestrator
echo ""
echo "🎯 Starting Orchestrator on port 8100..."
echo "=========================================="

nohup uvicorn services.orchestrator_main:app \
    --host 0.0.0.0 \
    --port 8100 \
    --reload \
    > logs/orchestrator.log 2>&1 &

ORCHESTRATOR_PID=$!

sleep 3

# Check if process is running
if ps -p $ORCHESTRATOR_PID > /dev/null; then
    echo "✅ Orchestrator started successfully!"
    echo "   PID: $ORCHESTRATOR_PID"
    echo "   Port: 8100"
    echo "   Logs: logs/orchestrator.log"
    echo ""
    echo "📡 Endpoints:"
    echo "   Health: http://localhost:8100/health"
    echo "   API: http://localhost:8100/docs"
    echo "   Agents: http://localhost:8100/agents"
    echo ""
    echo "🛑 To stop: ./stop_orchestrator.sh"
else
    echo "❌ Failed to start orchestrator"
    echo "   Check logs: tail -f logs/orchestrator.log"
    exit 1
fi

