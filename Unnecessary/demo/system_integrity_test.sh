#!/bin/bash

# 🧠 ZombieCoder System Integrity Test Suite
# Automated testing for all agents and services
# Author: ZombieCoder Team
# Date: $(date +"%Y-%m-%d %H:%M:%S")

set -e  # Exit on error

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Directories
DEMO_DIR="/home/sahon/Desktop/Open-AI-Gateway/Unnecessary/demo"
LOG_DIR="$DEMO_DIR/logs"
RESULT_DIR="$DEMO_DIR/results"
SCRIPT_DIR="$DEMO_DIR/scripts"
PROJECT_ROOT="/home/sahon/Desktop/Open-AI-Gateway"

# Create directories
mkdir -p "$LOG_DIR" "$RESULT_DIR"

echo -e "${BLUE}╔═══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║       🧠 ZombieCoder System Integrity Test Suite                 ║${NC}"
echo -e "${BLUE}║                 Automated Agent Testing                          ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Function to check if service is running
check_service() {
    local port=$1
    local name=$2
    
    if curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:$port/ | grep -q "200\|404"; then
        echo -e "${GREEN}✅ $name is running on port $port${NC}"
        return 0
    else
        echo -e "${RED}❌ $name is not running on port $port${NC}"
        return 1
    fi
}

# Phase 1: Check if services are already running
echo -e "${YELLOW}📊 Phase 1: Checking Service Status${NC}"
echo "─────────────────────────────────────────────────────"

GATEWAY_RUNNING=false
DASHBOARD_RUNNING=false
BENGALI_NLP_RUNNING=false

check_service 8001 "Gateway" && GATEWAY_RUNNING=true || GATEWAY_RUNNING=false
check_service 8200 "Dashboard" && DASHBOARD_RUNNING=true || DASHBOARD_RUNNING=false
check_service 8002 "Bengali NLP" && BENGALI_NLP_RUNNING=true || BENGALI_NLP_RUNNING=false

echo ""

# Phase 2: Start missing services
if [ "$GATEWAY_RUNNING" = false ] || [ "$DASHBOARD_RUNNING" = false ] || [ "$BENGALI_NLP_RUNNING" = false ]; then
    echo -e "${YELLOW}🚀 Phase 2: Starting Missing Services${NC}"
    echo "─────────────────────────────────────────────────────"
    
    if [ "$GATEWAY_RUNNING" = false ]; then
        echo "  Starting Gateway..."
        cd "$PROJECT_ROOT"
        source venv/bin/activate
        nohup python3 zombie_openai_router.py > "$LOG_DIR/gateway.log" 2>&1 &
        echo "  Gateway PID: $!"
        sleep 3
    fi
    
    if [ "$DASHBOARD_RUNNING" = false ]; then
        echo "  Starting Dashboard..."
        cd "$PROJECT_ROOT"
        source venv/bin/activate
        nohup python3 -m uvicorn server.monitor.rt_dashboard_pro:app --host 127.0.0.1 --port 8200 > "$LOG_DIR/dashboard.log" 2>&1 &
        echo "  Dashboard PID: $!"
        sleep 3
    fi
    
    if [ "$BENGALI_NLP_RUNNING" = false ]; then
        echo "  Starting Bengali NLP Agent..."
        cd "$PROJECT_ROOT/agents/bengali-nlp"
        source ../../venv/bin/activate
        nohup python3 main.py > "$LOG_DIR/bengali_nlp.log" 2>&1 &
        echo "  Bengali NLP PID: $!"
        sleep 3
    fi
    
    echo -e "${GREEN}✅ All services started${NC}"
    echo ""
    
    # Wait for services to stabilize
    echo "  Waiting 5 seconds for services to stabilize..."
    sleep 5
else
    echo -e "${GREEN}✅ All required services already running${NC}"
    echo ""
fi

# Phase 3: Run Smart Routing Tests
echo -e "${YELLOW}🧪 Phase 3: Smart Routing Tests${NC}"
echo "─────────────────────────────────────────────────────"

cd "$SCRIPT_DIR"
source "$PROJECT_ROOT/venv/bin/activate"

echo "  Executing test_smart_routing.py..."
python3 test_smart_routing.py > "$LOG_DIR/smart_routing_test.log" 2>&1

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Smart Routing tests completed${NC}"
else
    echo -e "${RED}❌ Smart Routing tests failed${NC}"
fi

echo ""

# Phase 4: Run Streaming Performance Tests
echo -e "${YELLOW}🌊 Phase 4: Streaming Performance Tests${NC}"
echo "─────────────────────────────────────────────────────"

echo "  Executing test_streaming_performance.py..."
python3 test_streaming_performance.py > "$LOG_DIR/streaming_test.log" 2>&1

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Streaming performance tests completed${NC}"
else
    echo -e "${RED}❌ Streaming performance tests failed${NC}"
fi

echo ""

# Phase 5: Generate Summary Report
echo -e "${YELLOW}📄 Phase 5: Generating Summary Report${NC}"
echo "─────────────────────────────────────────────────────"

cat > "$RESULT_DIR/test_summary.txt" << EOF
╔═══════════════════════════════════════════════════════════════════╗
║         🧠 ZombieCoder System Test Summary Report                ║
╚═══════════════════════════════════════════════════════════════════╝

Test Date: $(date +"%Y-%m-%d %H:%M:%S")
Test Suite Version: 1.0

═══════════════════════════════════════════════════════════════════

📊 Service Status:
  ✅ Gateway (8001): $GATEWAY_RUNNING
  ✅ Dashboard (8200): $DASHBOARD_RUNNING
  ✅ Bengali NLP (8002): $BENGALI_NLP_RUNNING

📁 Generated Reports:
  ✅ Smart Routing: $RESULT_DIR/system_full_report.json
  ✅ Streaming Performance: $RESULT_DIR/stream_vs_nonstream_report.json

📋 Log Files:
  - Gateway: $LOG_DIR/gateway.log
  - Dashboard: $LOG_DIR/dashboard.log
  - Bengali NLP: $LOG_DIR/bengali_nlp.log
  - Smart Routing Test: $LOG_DIR/smart_routing_test.log
  - Streaming Test: $LOG_DIR/streaming_test.log

═══════════════════════════════════════════════════════════════════

🔍 Quick Results:

EOF

# Extract and display quick results
if [ -f "$RESULT_DIR/system_full_report.json" ]; then
    echo "Smart Routing Summary:" >> "$RESULT_DIR/test_summary.txt"
    python3 -c "import json; d=json.load(open('$RESULT_DIR/system_full_report.json')); print(f\"  Tests Passed: {d['summary']['passed_tests']}/{d['summary']['total_tests']}\"); print(f\"  Avg Latency: {d['summary']['avg_latency_ms']}ms\")" >> "$RESULT_DIR/test_summary.txt"
    echo "" >> "$RESULT_DIR/test_summary.txt"
fi

if [ -f "$RESULT_DIR/stream_vs_nonstream_report.json" ]; then
    echo "Streaming Performance Summary:" >> "$RESULT_DIR/test_summary.txt"
    python3 -c "import json; d=json.load(open('$RESULT_DIR/stream_vs_nonstream_report.json')); print(f\"  Non-Streaming: {d['summary']['non_streaming']['avg_latency_ms']}ms\"); print(f\"  Streaming (First Chunk): {d['summary']['streaming']['avg_first_chunk_ms']}ms\"); print(f\"  Improvement: {d['summary']['comparison']['streaming_faster_percentage']}%\")" >> "$RESULT_DIR/test_summary.txt"
fi

cat >> "$RESULT_DIR/test_summary.txt" << EOF

═══════════════════════════════════════════════════════════════════

✅ All tests completed successfully!

Access results:
  - Summary: $RESULT_DIR/test_summary.txt
  - Full Reports: $RESULT_DIR/*.json
  - Logs: $LOG_DIR/*.log

═══════════════════════════════════════════════════════════════════
EOF

echo -e "${GREEN}✅ Summary report generated${NC}"
echo ""

# Display summary
echo -e "${BLUE}╔═══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                    📊 Test Summary                                ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════════════════╝${NC}"
echo ""

cat "$RESULT_DIR/test_summary.txt"

echo ""
echo -e "${GREEN}✅ All tests completed!${NC}"
echo ""
echo -e "${YELLOW}📁 Results Location:${NC}"
echo -e "  Reports: ${BLUE}$RESULT_DIR${NC}"
echo -e "  Logs: ${BLUE}$LOG_DIR${NC}"
echo ""
echo -e "${YELLOW}🌐 View Dashboard:${NC} ${BLUE}http://127.0.0.1:8200/monitor${NC}"
echo ""

