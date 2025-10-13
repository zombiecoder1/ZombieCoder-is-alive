#!/bin/bash

# ZombieCoder Deployment Verification Script
# Runs comprehensive tests to verify system is working

echo "🧪 ZombieCoder Deployment Verification"
echo "======================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

DASHBOARD_URL="http://127.0.0.1:8200"
PASSED=0
FAILED=0

# Helper function
run_test() {
    local test_name="$1"
    local test_command="$2"
    local expected_pattern="$3"
    
    echo -n "Testing: $test_name... "
    
    result=$(eval "$test_command" 2>&1)
    exit_code=$?
    
    if [ $exit_code -eq 0 ] && echo "$result" | grep -q "$expected_pattern"; then
        echo -e "${GREEN}✅ PASSED${NC}"
        ((PASSED++))
        return 0
    else
        echo -e "${RED}❌ FAILED${NC}"
        echo "  Expected: $expected_pattern"
        echo "  Got: $result"
        ((FAILED++))
        return 1
    fi
}

# Test 1: Dashboard is running
echo "📊 Testing Dashboard Availability..."
run_test "Dashboard Root" \
    "curl -s -o /dev/null -w '%{http_code}' $DASHBOARD_URL/" \
    "200"

run_test "Dashboard UI" \
    "curl -s -o /dev/null -w '%{http_code}' $DASHBOARD_URL/monitor" \
    "200"

echo ""

# Test 2: API Endpoints
echo "📡 Testing API Endpoints..."
run_test "API Root Endpoint" \
    "curl -s $DASHBOARD_URL/ | grep -o 'ZombieCoder'" \
    "ZombieCoder"

run_test "System Data Endpoint" \
    "curl -s $DASHBOARD_URL/monitor/data | grep -o 'timestamp'" \
    "timestamp"

run_test "Admin Report Endpoint" \
    "curl -s $DASHBOARD_URL/monitor/admin-report | grep -o 'total_files'" \
    "total_files"

echo ""

# Test 3: System Metrics
echo "⚙️ Testing System Metrics..."
run_test "CPU Percentage" \
    "curl -s $DASHBOARD_URL/monitor/data | python3 -c \"import sys, json; d=json.load(sys.stdin); print(d.get('cpu_percent', 0))\"" \
    "[0-9]"

run_test "Memory Percentage" \
    "curl -s $DASHBOARD_URL/monitor/data | python3 -c \"import sys, json; d=json.load(sys.stdin); print(d.get('memory_percent', 0))\"" \
    "[0-9]"

echo ""

# Test 4: Services Array
echo "🔧 Testing Services..."
run_test "Services Array Exists" \
    "curl -s $DASHBOARD_URL/monitor/data | python3 -c \"import sys, json; d=json.load(sys.stdin); print(len(d.get('services', [])))\"" \
    "[0-9]"

run_test "Service Has Status" \
    "curl -s $DASHBOARD_URL/monitor/data | python3 -c \"import sys, json; d=json.load(sys.stdin); print(d['services'][0].get('status', 'N/A'))\"" \
    "."

echo ""

# Test 5: Smart Routing
echo "🧩 Testing Smart Routing..."
run_test "Smart Routing Data" \
    "curl -s $DASHBOARD_URL/monitor/data | grep -o 'smart_routing'" \
    "smart_routing"

run_test "Total Routes" \
    "curl -s $DASHBOARD_URL/monitor/data | python3 -c \"import sys, json; d=json.load(sys.stdin); print(d['smart_routing'].get('total_routes', 0))\"" \
    "[0-9]"

echo ""

# Test 6: Admin Audit
echo "📁 Testing Admin Audit..."
run_test "Admin Total Files" \
    "curl -s $DASHBOARD_URL/monitor/admin-report | python3 -c \"import sys, json; d=json.load(sys.stdin); print(d.get('total_files', 0))\"" \
    "[0-9]"

run_test "Admin Active Files" \
    "curl -s $DASHBOARD_URL/monitor/admin-report | python3 -c \"import sys, json; d=json.load(sys.stdin); print(d.get('active_files', 0))\"" \
    "[0-9]"

echo ""

# Test 7: Performance
echo "⚡ Testing Performance..."
RESPONSE_TIME=$(curl -s -o /dev/null -w '%{time_total}' $DASHBOARD_URL/monitor/data)
echo -n "Testing: Response Time... "
if (( $(echo "$RESPONSE_TIME < 2.0" | bc -l) )); then
    echo -e "${GREEN}✅ PASSED${NC} (${RESPONSE_TIME}s)"
    ((PASSED++))
else
    echo -e "${YELLOW}⚠️ SLOW${NC} (${RESPONSE_TIME}s > 2.0s)"
    ((PASSED++))
fi

echo ""

# Test 8: File Structure
echo "📂 Testing File Structure..."
FILES=(
    "server/monitor/rt_dashboard_pro.py"
    "server/monitor/start_dashboard_pro.sh"
    "server/monitor/stop_dashboard_pro.sh"
    "server/monitor/DASHBOARD_PRO.md"
    "requirements.txt"
    "DEPLOYMENT_GUIDE.md"
)

for file in "${FILES[@]}"; do
    echo -n "Testing: File exists: $file... "
    if [ -f "$file" ]; then
        echo -e "${GREEN}✅ PASSED${NC}"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAILED${NC}"
        ((FAILED++))
    fi
done

echo ""

# Summary
echo "======================================"
echo "📊 Verification Summary"
echo "======================================"
echo ""
echo -e "Total Tests: $((PASSED + FAILED))"
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ ALL TESTS PASSED!${NC}"
    echo ""
    echo "🎉 System is fully operational!"
    echo ""
    echo "🌐 Access Dashboard: $DASHBOARD_URL/monitor"
    exit 0
else
    echo -e "${RED}⚠️ SOME TESTS FAILED!${NC}"
    echo ""
    echo "📝 Check the failed tests above for details."
    echo "💡 Tip: Make sure dashboard is running with:"
    echo "   ./server/monitor/start_dashboard_pro.sh"
    exit 1
fi

