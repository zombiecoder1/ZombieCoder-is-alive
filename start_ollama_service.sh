#!/bin/bash
# Start Ollama Model Service (Port 5252)

echo "🚀 Starting Ollama Model Service..."
cd /home/sahon/Desktop/Open-AI-Gateway

source venv/bin/activate

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama not found. Please install Ollama first:"
    echo "   curl -fsSL https://ollama.ai/install.sh | sh"
    exit 1
fi

# Check if Ollama service is running
if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "⚠️  Ollama service not running. Starting Ollama..."
    ollama serve &
    sleep 3
fi

# Check if port 5252 is available
if lsof -Pi :5252 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "⚠️  Port 5252 is already in use!"
    echo "   Stop existing service first: pkill -f ollama_model_service.py"
    exit 1
fi

# Start Ollama Model Service
echo "📡 Starting service on port 5252..."
nohup python3 ollama_model_service.py > logs/ollama_service.log 2>&1 &
SERVICE_PID=$!

sleep 2

# Check if service started
if ps -p $SERVICE_PID > /dev/null; then
    echo "✅ Ollama Model Service started successfully!"
    echo "   PID: $SERVICE_PID"
    echo "   Port: 5252"
    echo "   Logs: logs/ollama_service.log"
    echo ""
    echo "🧪 Test: curl http://localhost:5252/health"
else
    echo "❌ Failed to start service"
    echo "   Check logs: tail -f logs/ollama_service.log"
    exit 1
fi

