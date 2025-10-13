# 🚀 ZombieCoder VS Code Integration Guide

## 📊 **এন্ডপয়েন্ট এনালাইসিস:**

### 🎯 **Orchestrator (Port 8100) - রিকমেন্ডেড**
```
URL: http://127.0.0.1:8100/orchestrate
API Key: sk-test-key-123
```

**সুবিধা:**
- ✅ Smart Intent Classification
- ✅ Automatic Agent Routing
- ✅ Bengali NLP Support
- ✅ Code Generation, Review, Testing
- ✅ Documentation & Deployment

### 🌐 **Gateway (Port 8001) - Direct Access**
```
URL: http://127.0.0.1:8001/v1/chat/completions
API Key: sk-test-key-123
```

**সুবিধা:**
- ✅ Direct Model Access
- ✅ OpenAI Compatible
- ✅ 9 Models Available
- ✅ Streaming Support

## 🔧 **VS Code কনফিগারেশন:**

### **Step 1: VS Code Settings.json এ যোগ করুন**
```json
{
  "openai.apiKey": "sk-test-key-123",
  "openai.baseUrl": "http://127.0.0.1:8001",
  "openai.endpoint": "/v1/chat/completions",
  "ai.codeCompletion.enabled": true,
  "ai.codeGeneration.enabled": true,
  "ai.chat.enabled": true,
  "ai.streaming.enabled": true,
  "zombiecoder.orchestratorUrl": "http://127.0.0.1:8100/orchestrate",
  "zombiecoder.gatewayUrl": "http://127.0.0.1:8001/v1/chat/completions",
  "zombiecoder.apiKey": "sk-test-key-123"
}
```

### **Step 2: Extensions ইনস্টল করুন**
```bash
# VS Code Command Palette (Ctrl+Shift+P)
ext install github.copilot
ext install github.copilot-chat
ext install ms-vscode.vscode-json
```

### **Step 3: API টেস্ট করুন**
```bash
# Terminal এ টেস্ট করুন
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-test-key-123" \
  -d '{"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": "Hello"}], "max_tokens": 50}'
```

## 🆕 **VS Code Latest Features (2024):**

### **1. Model Context Protocol (MCP)**
- ✅ External Tool Integration
- ✅ API Documentation Access
- ✅ Real-time Data Fetching

### **2. Enhanced AI Code Completion**
- ✅ Multi-line Code Generation
- ✅ Context-aware Suggestions
- ✅ Bengali Language Support

### **3. Integrated Chat Interface**
- ✅ Inline Chat with AI
- ✅ Code Explanation
- ✅ Debugging Assistance

## 🎯 **রিকমেন্ডেশন:**

### **VS Code এর জন্য:**
```json
{
  "baseUrl": "http://127.0.0.1:8001",
  "endpoint": "/v1/chat/completions",
  "apiKey": "sk-test-key-123"
}
```

### **Cursor AI এর জন্য:**
```json
{
  "baseUrl": "http://127.0.0.1:8100",
  "endpoint": "/orchestrate",
  "apiKey": "sk-test-key-123"
}
```

## 🔄 **টেস্ট রেজাল্ট:**
- ✅ Gateway: 9 Models Available
- ✅ Orchestrator: Smart Routing Working
- ✅ All Agents: Healthy Status
- ✅ API Responses: Fast & Accurate

## 💡 **সুপারিশ:**
**Gateway (Port 8001)** ব্যবহার করুন VS Code এর জন্য কারণ এটি:
- OpenAI compatible
- Direct model access
- Better performance
- Standard API format
