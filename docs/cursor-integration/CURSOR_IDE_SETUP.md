# Cursor IDE Integration Guide - ZombieCoder Gateway

## ✅ Cursor IDE থেকে আপনার Local Agents ব্যবহার করুন

### 📋 Step 1: Cursor Settings Configuration

1. **Cursor IDE খুলুন** এবং `Settings` (Ctrl+,) এ যান
2. **AI Settings** বা **Features** → **AI** সেকশনে যান
3. **Custom API** বা **Add Provider** নির্বাচন করুন

### 🔧 Step 2: Gateway Configuration

**Custom API Settings:**
```
API Base URL: http://localhost:8001/v1
API Key: sk-sahon-cursor-2024
Model: local-code-gen (Recommended for coding tasks)
```

### 🎯 Step 3: Model Selection

আপনার Gateway থেকে available **Local Models** (সবই আপনার local agents ব্যবহার করে):

#### 🚀 Primary Models (Recommended):
- **`local-code-gen`** ⭐ - Code Generation & Programming (বড় টাস্কের জন্য সবচেয়ে ভালো)
- **`local-code-review`** - Code Review & Analysis
- **`local-bengali-nlp`** - Bengali NLP & General Queries
- **`local-testing`** - Testing & Test Cases
- **`local-docs`** - Documentation Writing
- **`local-deploy`** - Deployment & Infrastructure
- **`local-vision`** 🖼️ - Image/Vision Processing (**ইমেজ আপলোড সাপোর্ট**)

#### 🔄 Legacy Aliases (Backward Compatibility):
- `gpt-3.5-turbo` → routes to `local-bengali-nlp`
- `gpt-4` → routes to `local-code-review`
- `gpt-4-turbo` → routes to `local-testing`
- `codex` → routes to `local-code-gen`

### 🖼️ Step 4: Image/Vision Support

**ইমেজ আপলোড করার জন্য:**

1. **Model:** `local-vision` ব্যবহার করুন
2. **Content Format:**
```json
{
  "model": "local-vision",
  "messages": [
    {
      "role": "user",
      "content": [
        {"type": "text", "text": "এই ইমেজে কি আছে?"},
        {
          "type": "image_url",
          "image_url": {
            "url": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
          }
        }
      ]
    }
  ]
}
```

### 🔗 Step 5: Verify Connection

**Gateway Health Check:**
```bash
curl http://localhost:8001/health
```

**List Available Models:**
```bash
curl http://localhost:8001/v1/models
```

### 💬 Step 6: Chat Interface ব্যবহার

Cursor IDE এর chat interface (যেখানে আপনি message লিখছেন) থেকে:

1. **Default AI provider** এর পরিবর্তে **Custom API** select করুন
2. **Model:** `local-code-gen` বা `local-vision` (ইমেজের জন্য) নির্বাচন করুন
3. আপনার query লিখুন বা ইমেজ আপলোড করুন
4. Gateway automatically আপনার agents route করবে:
   - Bengali text → `bengali_nlp` agent
   - Code generation → `code_generation` agent
   - Code review → `code_review` agent
   - Documentation → `documentation` agent
   - Images → `code_review` agent (vision processing)
   - ইত্যাদি...

### 📡 API Endpoints

**Chat Completions (Text):**
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-cursor-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "local-code-gen",
    "messages": [
      {"role": "user", "content": "একটি Python function লিখুন"}
    ],
    "stream": true
  }'
```

**Chat Completions (Image/Vision):**
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-cursor-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "local-vision",
    "messages": [
      {
        "role": "user",
        "content": [
          {"type": "text", "text": "এই ইমেজে কি আছে?"},
          {
            "type": "image_url",
            "image_url": {
              "url": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
            }
          }
        ]
      }
    ]
  }'
```

### ✅ Verification

**Test Connection:**
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-cursor-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "local-code-gen",
    "messages": [{"role": "user", "content": "হ্যালো"}]
  }'
```

### 🎨 Features

✅ **Local Models** - সব models আপনার local agents ব্যবহার করে (external dependency নেই)  
✅ **Large Model Support** - `local-code-gen` বড় টাস্কের জন্য optimized  
✅ **Image/Vision Support** - `local-vision` model দিয়ে ইমেজ আপলোড ও প্রসেসিং  
✅ **Direct Agent Routing** - Automatic routing based on query type  
✅ **Bengali Support** - Full Bengali language support  
✅ **Streaming** - Real-time streaming responses  
✅ **Multi-Agent** - Access to all 7 agents  
✅ **Unlimited Access** - Personal API key with unlimited usage  

### 🔐 API Keys

**Personal Keys (Unlimited Access):**
- `sk-sahon-personal-2024` - Main personal key
- `sk-sahon-cursor-2024` - Cursor IDE key
- `sk-sahon-vscode-2024` - VS Code key
- `sk-sahon-test-2024` - Testing key

### 🚀 Quick Start

1. Gateway start করুন: `python zombie_openai_router.py`
2. Cursor IDE settings এ custom API add করুন
3. Model: `local-code-gen` নির্বাচন করুন (coding এর জন্য)
4. Model: `local-vision` নির্বাচন করুন (ইমেজের জন্য)
5. Chat interface থেকে query করুন বা ইমেজ আপলোড করুন
6. Enjoy! 🎉

### ⚠️ Troubleshooting

**Problem:** "Invalid API key" error
**Solution:** Make sure `sk-sahon-cursor-2024` is registered in rate limiter

**Problem:** Gateway not responding
**Solution:** Check if gateway is running on port 8001

**Problem:** Agents not routing correctly
**Solution:** Check agent health: `curl http://localhost:8001/health`

**Problem:** Image upload not working
**Solution:** Use `local-vision` model and ensure content format is correct (array with text + image_url blocks)

### 📌 Model Recommendations

- **Coding Tasks:** `local-code-gen` (বড় কোডের জন্য সবচেয়ে ভালো)
- **Code Review:** `local-code-review`
- **Bengali Queries:** `local-bengali-nlp`
- **Image Processing:** `local-vision` 🖼️
- **Testing:** `local-testing`
- **Documentation:** `local-docs`
- **Deployment:** `local-deploy`
