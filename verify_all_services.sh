#!/bin/bash
set -e

ORCH="http://127.0.0.1:8100"
GATE="http://127.0.0.1:8001"

echo "1) Gateway /health"
curl -s ${GATE}/health | jq .

echo -e "\n2) Orchestrator /health"
curl -s ${ORCH}/health | jq .

echo -e "\n3) /profiles (central registry)"
curl -s ${ORCH}/profiles | jq .

echo -e "\n4) Routing smoke tests (intent -> selected_agent)"
queries=(
  '{"query":"তুমি কে?"}'
  '{"query":"Write a Python function"}'
  '{"query":"Review this code"}'
  '{"query":"Write documentation for API"}'
  '{"query":"Generate pytest tests"}'
  '{"query":"Deploy Laravel app on server"}'
)

for q in "${queries[@]}"; do
  echo -e "\nRequest: $q"
  curl -s -X POST "${ORCH}/orchestrate" \
    -H "Content-Type: application/json" \
    -d "${q}" | jq '.intent, .selected_agent'
done

echo -e "\n✅ Verify complete."
