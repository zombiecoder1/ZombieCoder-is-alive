#!/bin/bash

echo "🚀 ZombieCoder Open-AI-Gateway - Starting All Agents"
echo "=========================================================="

cd /home/sahon/Desktop/Open-AI-Gateway

# Activate virtual environment
source venv/bin/activate

# Create logs directories
mkdir -p logs
mkdir -p agents/bengali-nlp/logs
mkdir -p agents/code-generation/logs
mkdir -p agents/code-review/logs
mkdir -p agents/documentation/logs
mkdir -p agents/testing/logs
mkdir -p agents/deployment/logs

# Function to start agent
start_agent() {
    local agent_name=$1
    local agent_path=$2
    local port=$3
    
    echo "🤖 Starting $agent_name on port $port..."
    cd "$agent_path"
    nohup python3 main.py > logs/${agent_name}.log 2>&1 &
    local pid=$!
    cd - > /dev/null
    sleep 2
    
    # Check if port is listening
    if netstat -tuln 2>/dev/null | grep ":$port " > /dev/null; then
        echo "✅ $agent_name started successfully (PID: $pid, Port: $port)"
        return 0
    else
        echo "❌ $agent_name failed to start on port $port"
        return 1
    fi
}

# Start all agents in sequence
echo ""
echo "📡 Starting Agents..."
echo "=========================================================="

start_agent "bengali-nlp" "agents/bengali-nlp" 8002
start_agent "code-generation" "agents/code-generation" 8003
start_agent "code-review" "agents/code-review" 8004
start_agent "documentation" "agents/documentation" 8005
start_agent "testing" "agents/testing" 8006
start_agent "deployment" "agents/deployment" 8007

echo ""
echo "=========================================================="
echo "🎉 All agents startup process completed!"
echo "=========================================================="

# Wait a bit for all agents to fully initialize
sleep 3

# Check Gateway health
echo ""
echo "🩺 Checking Gateway Health..."
curl -s http://localhost:8001/health | python3 -m json.tool | grep -E "(status|gateway|bengali|code_generation|code_review|documentation|testing|deployment)" | head -10

echo ""
echo "=========================================================="
echo "📊 Service URLs:"
echo "=========================================================="
echo "  🌐 Gateway:           http://localhost:8001"
echo "  🇧🇩 Bengali NLP:       http://localhost:8002"
echo "  💻 Code Generation:   http://localhost:8003"
echo "  🔍 Code Review:       http://localhost:8004"
echo "  📝 Documentation:     http://localhost:8005"
echo "  🧪 Testing:           http://localhost:8006"
echo "  🚀 Deployment:        http://localhost:8007"
echo ""
echo "🛑 To stop all: pkill -f 'python3.*agents'"
echo "=========================================================="

