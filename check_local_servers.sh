#!/bin/bash
# ============================
# 🔍 ZombieCoder Routing Test
# ============================

ORCHESTRATOR_URL="http://localhost:8100/orchestrate"
echo "🚀 Starting Agent Routing Test..."
echo "---------------------------------"

# Define test cases (query → expected intent → expected agent)
declare -A TESTS
TESTS["তুমি কে?"]="bengali_conversation:bengali_nlp"
TESTS["Generate a Python function"]="code_generation:code_gen"
TESTS["Review this function"]="code_review:code_review"
TESTS["Write documentation for login system"]="documentation:documentation"
TESTS["Test API endpoint health"]="testing:testing"
TESTS["Deploy Laravel app on server"]="deployment:deployment"

# Loop through each test
for query in "${!TESTS[@]}"; do
  expected_intent=$(echo "${TESTS[$query]}" | cut -d':' -f1)
  expected_agent=$(echo "${TESTS[$query]}" | cut -d':' -f2)

  echo -e "\n⚙️  Testing: \"$query\""
  response=$(curl -s -X POST "$ORCHESTRATOR_URL" \
    -H "Content-Type: application/json" \
    -d "{\"query\": \"$query\", \"stream\": false}")

  intent=$(echo "$response" | jq -r '.intent')
  agent=$(echo "$response" | jq -r '.selected_agent')

  echo "➡️  Expected: $expected_agent ($expected_intent)"
  echo "📥  Received: $agent ($intent)"

  if [[ "$agent" == "$expected_agent" && "$intent" == "$expected_intent" ]]; then
    echo "✅  PASS - Routed correctly!"
  else
    echo "❌  FAIL - Routing mismatch!"
    echo "   Full Response: $response" | jq
  fi
done

echo -e "\n✅ Routing test complete!"

