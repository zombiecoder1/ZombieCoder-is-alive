# Cursor API & Gateway ব্যবহারের সহজ গাইড (Beginner Friendly)

## 🎯 এটা কি?

আপনার **ZombieCoder Gateway** এখন দুটি জায়গা থেকে AI response পেতে পারে:
1. **Local Agents** (আপনার কম্পিউটারে) - ফ্রি, দ্রুত
2. **Cursor API** (Cloud/Internet) - Advanced features

---

## 📖 Basic Concepts (সহজ ভাষায়)

### 1. **API কি?**
- API = Application Programming Interface
- সহজ ভাষায়: একটা service যেখানে request পাঠালে response পাবেন
- Example: Restaurant menu দেখে order করা

### 2. **curl কি?**
- curl = Command line tool (terminal-এ use হয়)
- সহজ ভাষায়: Terminal থেকে website-এ request পাঠানোর tool
- Example: WhatsApp message পাঠানোর মতো, কিন্তু computer-এর জন্য

### 3. **JSON কি?**
- JSON = JavaScript Object Notation
- সহজ ভাষায়: Data পাঠানোর format (like বাংলা/ইংরেজি, কিন্তু computer-এর জন্য)
- Example: 
  ```json
  {
    "name": "আমার নাম",
    "age": 25
  }
  ```

### 4. **HTTP Header কি?**
- HTTP Header = Request-এর সাথে extra information পাঠানো
- সহজ ভাষায়: Envelope-এর উপর address লেখার মতো
- Example: চিঠি পাঠানোর সময় sender address লেখা

---

## 🚀 ব্যবহার করার নিয়ম (Step-by-Step)

### **Step 1: Gateway চালু আছে কিনা Check করুন**

Terminal-এ এই command দিন:
```bash
curl http://localhost:8001/health
```

**কি দেখবেন:**
- যদি `{"status":"healthy"}` বা similar দেখেন = Gateway চলছে ✅
- যদি error দেখেন = Gateway বন্ধ আছে ❌

**Gateway start করতে:**
```bash
cd /home/sahon/Desktop/Open-AI-Gateway
python zombie_openai_router.py
```

---

### **Step 2: Available Models দেখুন**

Terminal-এ এই command দিন:
```bash
curl http://localhost:8001/v1/models
```

**কি দেখবেন:**
- List of models (local-code-gen, cursor-default, etc.)
- এগুলোর মধ্যে যেকোনো একটা use করতে পারবেন

---

### **Step 3: AI-কে Question করুন**

#### **Option A: Local Agent ব্যবহার (Recommended - Free & Fast)**

Terminal-এ এই command দিন:
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"local-code-gen","messages":[{"role":"user","content":"Hello, test"}]}'
```

**কি ঘটবে:**
1. Gateway আপনার request receive করবে
2. Local agent (Ollama) use করে answer দেবে
3. Response terminal-এ দেখবেন

#### **Option B: Cursor API ব্যবহার (Cloud)**

Terminal-এ এই command দিন:
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"cursor-default","messages":[{"role":"user","content":"Hello, test"}]}'
```

**কি ঘটবে:**
1. Gateway আপনার request receive করবে
2. Cursor API (Internet) use করে answer দেবে
3. Response terminal-এ দেখবেন

---

## 🔍 Command Breakdown (আরো সহজ)

### **Command Structure:**
```bash
curl -X POST [URL] \
  -H "Authorization: Bearer [API_KEY]" \
  -H "Content-Type: application/json" \
  -d '[JSON_DATA]'
```

### **একটা একটা করে বুঝুন:**

#### 1. `curl -X POST`
- **curl** = Command (request পাঠানোর tool)
- **-X POST** = POST method use করব (data পাঠাব)

#### 2. `http://localhost:8001/v1/chat/completions`
- **localhost:8001** = আপনার কম্পিউটারে Gateway (port 8001)
- **/v1/chat/completions** = Endpoint (AI chat করার জায়গা)

#### 3. `-H "Authorization: Bearer sk-sahon-personal-2024"`
- **-H** = Header (extra information)
- **Authorization** = আপনার identity proof
- **Bearer sk-sahon-personal-2024** = আপনার API key

#### 4. `-H "Content-Type: application/json"`
- **Content-Type** = আমি কি format-এ data পাঠাচ্ছি
- **application/json** = JSON format

#### 5. `-d '{"model":"local-code-gen",...}'`
- **-d** = Data (আমি কি পাঠাচ্ছি)
- **{"model":"local-code-gen"}** = JSON data (কোন model use করব)

---

## 📝 Real Examples (আসল ব্যবহার)

### **Example 1: বাংলায় প্রশ্ন**

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"local-bengali-nlp","messages":[{"role":"user","content":"তুমি কেমন আছো?"}]}'
```

**কি হবে:** Bengali NLP agent আপনার প্রশ্নের উত্তর দেবে

---

### **Example 2: Code Generate করুন**

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"local-code-gen","messages":[{"role":"user","content":"Python function লিখো যা two numbers add করে"}]}'
```

**কি হবে:** Code Generation agent Python function তৈরি করবে

---

### **Example 3: Cursor API ব্যবহার**

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"cursor-default","messages":[{"role":"user","content":"Explain Python"}]}'
```

**কি হবে:** Cursor API (Internet) থেকে answer আসবে

---

## 🎯 Model Selection Guide

### **কোন Model কখন Use করবেন?**

| Model | কখন Use করবেন | Example |
|-------|---------------|---------|
| `local-code-gen` | Code লেখার জন্য | "Python function লিখো" |
| `local-bengali-nlp` | বাংলা প্রশ্নের জন্য | "তুমি কেমন আছো?" |
| `local-code-review` | Code check করার জন্য | "এই code review করো" |
| `local-testing` | Test case লেখার জন্য | "Test case লিখো" |
| `local-docs` | Documentation লেখার জন্য | "README লিখো" |
| `cursor-default` | Advanced features | "Complex analysis করো" |

---

## ⚠️ Common Mistakes & Solutions

### **Mistake 1: Content-Type Header Missing**
```bash
# ❌ Wrong (Error হবে)
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -d '{"model":"local-code-gen",...}'

# ✅ Correct
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"local-code-gen",...}'
```

### **Mistake 2: JSON Format Wrong**
```bash
# ❌ Wrong (Quote issue)
-d "{"model":"local-code-gen"}"

# ✅ Correct (Single quotes outside)
-d '{"model":"local-code-gen"}'
```

### **Mistake 3: Gateway Not Running**
```bash
# ❌ Error: Connection refused
# Solution: Gateway start করুন
cd /home/sahon/Desktop/Open-AI-Gateway
python zombie_openai_router.py
```

---

## 🔄 Step-by-Step Workflow

### **1. Gateway Start করুন**
```bash
cd /home/sahon/Desktop/Open-AI-Gateway
python zombie_openai_router.py
```

**Wait করুন:** "🚀 Gateway started" message দেখবেন

---

### **2. New Terminal খুলুন (Gateway running রাখবেন)**

**Terminal 1:** Gateway running (leave it running)  
**Terminal 2:** Commands run করবেন

---

### **3. Test করুন**
```bash
# Terminal 2-এ
curl http://localhost:8001/health
```

**Expected:** `{"status":"healthy"}` বা similar

---

### **4. Question করুন**
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"local-code-gen","messages":[{"role":"user","content":"Hello"}]}'
```

**Expected:** JSON response with AI answer

---

## 💡 Tips for Beginners

### **1. একবারে একটা Test করুন**
- প্রথমে simple command test করুন
- Success হলে complex command try করুন

### **2. Error Message পড়ুন**
- Error দেখলে panic করবেন না
- Error message read করুন - সে বলে দেবে কি সমস্যা

### **3. Copy-Paste Carefully**
- Command copy করার সময় সব character copy করুন
- Space, quotes সব ঠিক থাকতে হবে

### **4. Gateway Logs দেখুন**
```bash
# Gateway logs দেখতে
tail -f /tmp/gateway.log
```

---

## 🎓 Learning Path

### **Day 1: Basic Understanding**
- ✅ Gateway কি
- ✅ curl command কি
- ✅ Simple request পাঠানো

### **Day 2: Model Selection**
- ✅ কোন model কখন use করবেন
- ✅ Local vs Cursor API
- ✅ Different use cases

### **Day 3: Advanced Usage**
- ✅ Complex queries
- ✅ Multiple messages
- ✅ Streaming responses

---

## 📞 Quick Reference

### **Gateway Health Check:**
```bash
curl http://localhost:8001/health
```

### **List All Models:**
```bash
curl http://localhost:8001/v1/models
```

### **Simple Question:**
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"local-code-gen","messages":[{"role":"user","content":"test"}]}'
```

---

## ✅ Summary

1. **Gateway = আপনার AI service** (port 8001)
2. **curl = Request পাঠানোর tool** (terminal command)
3. **JSON = Data format** (computer-এর ভাষা)
4. **Headers = Extra information** (authorization, content type)
5. **Models = Different AI types** (code-gen, bengali-nlp, etc.)

**সব ready!** 🎉  
**Gateway reload করা হয়েছে - এখন test করুন!**

