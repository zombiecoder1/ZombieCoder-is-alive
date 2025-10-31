# 🔍 Response Metadata Pattern - প্রতিটি রেসপন্সে থাকবে

## ✅ Metadata Structure

প্রতিটি API রেসপন্সে এই metadata থাকবে:

```json
{
  "meta": {
    "provider": "local",
    "model_source": "ollama",
    "model_name": "gpt-3.5-turbo",
    "base_model": "deepseek-coder:1.3b",
    "response_chain": [
      {"step": 1, "service": "gateway", "port": 8001},
      {"step": 2, "service": "bengali_nlp", "port": 8002},
      {"step": 3, "service": "ollama_model_service", "port": 5252},
      {"step": 4, "service": "ollama_local", "port": 11434}
    ],
    "latency_ms": 65.23,
    "timestamp": 1698765432.123,
    "timestamp_iso": "2025-10-31T19:20:00",
    "routed_to": "bengali_nlp",
    "gateway": true,
    "task_id": "uuid-here"
  }
}
```

## 📋 Auto-Generated Logs

সার্ভারগুলো চালু থাকলে automatically log তৈরি হয়:
- `logs/gateway_manual.log` - Gateway logs
- `logs/ollama_service.log` - Ollama service logs
- `orchestration/logs/orchestrator.log` - Orchestrator logs
- `logs/bengali_nlp.log` - Bengali NLP agent logs

চেক করতে: `python3 check_live_logs.py`

