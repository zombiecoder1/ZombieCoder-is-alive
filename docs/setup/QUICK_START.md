# 🎓 Gateway ব্যবহার - সহজ বাংলায় (Step-by-Step)

## ✅ Gateway Reload করা হয়েছে!

**Status:** ✅ Running  
**Port:** 8001  
**Models:** 19 available

---

## 🎯 এখন কি করবেন? (Very Simple)

### **Step 1: Terminal খুলুন**

আপনার terminal/command prompt খুলুন।

---

### **Step 2: এই Command Copy করুন**

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"local-code-gen","messages":[{"role":"user","content":"Hello, test"}]}'
```

---

### **Step 3: Command Paste করুন এবং Enter Press করুন**

Terminal-এ paste করুন এবং Enter দিন।

---

### **Step 4: Response দেখুন**

আপনি একটি JSON response দেখবেন যা AI-এর answer contain করবে।

---

## 💡 Command-এর Meaning (সহজ ভাষায়)

### **curl -X POST**
- **curl** = একটা tool (computer-এ request পাঠানোর জন্য)
- **POST** = Data পাঠাচ্ছি (like form submit করার মতো)

### **http://localhost:8001/v1/chat/completions**
- **localhost:8001** = আপনার কম্পিউটারে Gateway (port 8001)
- **/v1/chat/completions** = AI chat করার API endpoint

### **-H "Authorization: Bearer sk-sahon-personal-2024"**
- এটা আপনার identity proof (like password)
- Gateway বুঝবে আপনি authorized user

### **-H "Content-Type: application/json"**
- এটা বলে দেয় আমি JSON format-এ data পাঠাচ্ছি
- **এইটা খুবই important** - না দিলে error হবে!

### **-d '{"model":"local-code-gen",...}'**
- **-d** = Data (আমি কি পাঠাচ্ছি)
- **"model":"local-code-gen"** = কোন AI model use করব
- **"messages":[...]** = আমার question/request

---

## 🎨 Examples (আসল ব্যবহার)

### **Example 1: Simple Question**

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"local-code-gen","messages":[{"role":"user","content":"Hello"}]}'
```

**কি হবে:** AI "Hello" এর উত্তর দেবে

---

### **Example 2: বাংলায় প্রশ্ন**

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"local-bengali-nlp","messages":[{"role":"user","content":"তুমি কেমন আছো?"}]}'
```

**কি হবে:** Bengali NLP agent বাংলায় উত্তর দেবে

---

### **Example 3: Code Generate**

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Authorization: Bearer sk-sahon-personal-2024" \
  -H "Content-Type: application/json" \
  -d '{"model":"local-code-gen","messages":[{"role":"user","content":"Python function লিখো যা two numbers add করে"}]}'
```

**কি হবে:** Code Generation agent Python function তৈরি করবে

---

## 📋 Model List (কোন Model কখন Use করবেন)

### **Local Models (Free & Fast):**

| Model | কখন Use করবেন |
|-------|---------------|
| `local-code-gen` | Code লেখার জন্য |
| `local-bengali-nlp` | বাংলা প্রশ্নের জন্য |
| `local-code-review` | Code check করার জন্য |
| `local-testing` | Test case লেখার জন্য |
| `local-docs` | Documentation লেখার জন্য |
| `local-deploy` | Deployment config করার জন্য |

### **Cursor Models (Cloud - Advanced):**

| Model | কখন Use করবেন |
|-------|---------------|
| `cursor-default` | Advanced features চাইলে |
| `cursor-agent` | Cursor-specific features |
| `cursor-cloud` | Cloud capabilities |

---

## ⚠️ Common Problems & Solutions

### **Problem 1: "Connection refused" Error**

**কারণ:** Gateway চলছে না

**Solution:**
```bash
cd /home/sahon/Desktop/Open-AI-Gateway
python zombie_openai_router.py
```

---

### **Problem 2: "Invalid authorization" Error**

**কারণ:** API key ভুল

**Solution:** Command-এ `sk-sahon-personal-2024` ব্যবহার করুন

---

### **Problem 3: "Input should be a valid dictionary" Error**

**কারণ:** Content-Type header missing

**Solution:** Command-এ `-H "Content-Type: application/json"` add করুন

---

### **Problem 4: JSON Parse Error**

**কারণ:** JSON format ভুল

**Solution:** 
- Single quotes (`'`) use করুন outside
- Double quotes (`"`) use করুন inside JSON
- Example: `-d '{"key":"value"}'`

---

## 🔄 Complete Workflow (শুরু থেকে শেষ)

### **1. Gateway Start করুন**
```bash
cd /home/sahon/Desktop/Open-AI-Gateway
python zombie_openai_router.py
```

**Wait করুন:** "Gateway started" message দেখবেন

---

### **2. New Terminal খুলুন**

**Terminal 1:** Gateway running রাখবেন  
**Terminal 2:** Commands run করবেন

---

### **3. Health Check করুন**
```bash
# Terminal 2-এ
curl http://localhost:8001/health
```

**Expected:** `{"status":"healthy"}`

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
- Success হলে advanced command try করুন

### **2. Error Message পড়ুন**
- Error দেখলে panic করবেন না
- Error message carefully পড়ুন
- সে বলে দেবে কি সমস্যা

### **3. Copy-Paste Carefully**
- Command copy করার সময় সব character copy করুন
- Space, quotes, backslash সব ঠিক থাকতে হবে

### **4. Gateway Logs দেখুন**
```bash
# Gateway logs দেখতে
tail -f /tmp/gateway.log
```

---

## 🎓 Learning Progress

### **Day 1: Basic**
- ✅ Gateway কি
- ✅ curl command কি
- ✅ Simple request পাঠানো

### **Day 2: Model Selection**
- ✅ কোন model কখন use করবেন
- ✅ Local vs Cursor API

### **Day 3: Advanced**
- ✅ Complex queries
- ✅ Multiple messages

---

## 📞 Quick Reference

### **Gateway Health:**
```bash
curl http://localhost:8001/health
```

### **List Models:**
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

1. **Gateway** = আপনার AI service (port 8001)
2. **curl** = Request পাঠানোর tool
3. **JSON** = Data format
4. **Headers** = Extra information (authorization, content type)
5. **Models** = Different AI types

**Gateway reloaded!** ✅  
**এখন test করুন!** 🚀

**Full Guide:** `BEGINNER_GUIDE.md`

