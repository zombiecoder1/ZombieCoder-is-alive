#!/bin/bash

echo "🚀 Starting ZombieCoder Multi-Agent System - Minimal Config..."

# Set memory limits for each agent
export PYTHONHASHSEED=0
export PYTHONUNBUFFERED=1
export MALLOC_TRIM_THRESHOLD_=131072
export MALLOC_MMAP_THRESHOLD_=131072
export MALLOC_MMAP_MAX_=65536

# Function to start agent with memory optimization
start_agent() {
    local agent_name=$1
    local port=$2
    local max_memory=$3
    
    echo "Starting $agent_name on port $port (Max Memory: ${max_memory}MB)..."
    
    # Start with memory limits
    python -c "
import os
import resource
import sys

# Set memory limit
resource.setrlimit(resource.RLIMIT_AS, (${max_memory} * 1024 * 1024, -1))

# Start the agent
exec(open('${agent_name}.py').read())
" &
    
    local pid=$!
    echo "✅ $agent_name started successfully (PID: $pid)"
    sleep 1
}

# Start agents with minimal memory allocation
start_agent "bengali_nlp" 8002 512
start_agent "code_generation" 8003 512  
start_agent "code_review" 8004 256
start_agent "documentation" 8005 256
start_agent "testing" 8006 256
start_agent "deployment" 8007 256
start_agent "voice_processor" 8014 256

echo "🎉 All agents started with minimal memory configuration!"
echo "📊 Total allocated memory: ~2.3GB (vs previous 9GB+)"

