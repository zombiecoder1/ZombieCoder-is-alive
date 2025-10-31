# Cursor IDE - Models Add করার Complete Guide

## ✅ হ্যাঁ, এভাবে add করলে কাজ করবে!

### **Cursor Settings → Models** tab-এ যে model add করবেন:

**Model Name:** `local-bengali-nlp`  
**API Base:** `http://localhost:8001/v1`  
**API Key:** `sk-sahon-cursor-2024`

---

## 📋 Step-by-Step Guide (সহজ বাংলায়)

### **Step 1: Cursor Settings খুলুন**

1. Cursor IDE-এ যান
2. **Settings** (Ctrl+, বা Cmd+,)
3. **Models** tab select করুন

---

### **Step 2: Custom Model Add করুন**

#### **Option 1: "+ Add Custom Model" Button Click করুন**

1. **"+ Add Custom Model"** button click করুন
2. এই information fill করুন:

```
Model Name: local-bengali-nlp
API Base URL: http://localhost:8001/v1
API Key: sk-sahon-cursor-2024
```

3. **Save** করুন

---

#### **Option 2: Input Field-এ Direct Add**

1. Model input field-এ `local-bengali-nlp` type করুন
2. Toggle **ON** করুন (green হবে)
3. Settings save হবে automatically

---

### **Step 3: Verify Setup**

#### **Check করুন:**
1. Model list-এ `local-bengali-nlp` দেখবেন
2. Green toggle **ON** থাকবে
3. Trash icon আছে (delete করতে)

---

## 🎯 Available Models (সব add করতে পারেন)

### **Local Models (Recommended):**

1. **`local-code-gen`** ⭐
   - Code generation
   - Default for coding

2. **`local-bengali-nlp`**
   - Bengali language
   - General queries

3. **`local-code-review`**
   - Code review
   - Bug detection

4. **`local-vision`** 🖼️
   - Image processing
   - Vision analysis

5. **`local-testing`**
   - Test cases
   - Testing

6. **`local-docs`**
   - Documentation
   - README

7. **`local-deploy`**
   - Deployment
   - Infrastructure

---

## 🔧 Complete Configuration

### **For Each Model:**

#### **Model 1: local-bengali-nlp**
```
Model Name: local-bengali-nlp
API Base: http://localhost:8001/v1
API Key: sk-sahon-cursor-2024
```

#### **Model 2: local-code-gen**
```
Model Name: local-code-gen
API Base: http://localhost:8001/v1
API Key: sk-sahon-cursor-2024
```

#### **Model 3: local-vision**
```
Model Name: local-vision
API Base: http://localhost:8001/v1
API Key: sk-sahon-cursor-2024
```

**(সব models-এর জন্য same API Base এবং API Key)**

---

## ✅ Test করুন (কাজ করছে কিনা)

### **Step 1: Gateway Check**
```bash
curl http://localhost:8001/health
```
**Expected:** `{"status":"healthy"}`

---

### **Step 2: Model Available Check**
```bash
curl http://localhost:8001/v1/models | grep local-bengali-nlp
```
**Expected:** `"local-bengali-nlp"` দেখবেন

---

### **Step 3: Cursor IDE-এ Test করুন**

1. Cursor IDE-এ chat box open করুন
2. Model select করুন: `local-bengali-nlp`
3. Question করুন: "Hello" বা "তুমি কেমন আছো?"
4. Response দেখুন

---

## 🎯 কি কাজ করবে?

### **✅ যেগুলো কাজ করবে:**

1. **Model Selection**
   - Cursor IDE-এ model select করতে পারবেন
   - Response পাবেন

2. **Bengali Language**
   - `local-bengali-nlp` select করলে বাংলায় question করতে পারবেন
   - Bengali response পাবেন

3. **Code Generation**
   - `local-code-gen` select করলে code generate হবে
   - Python, JavaScript, etc.

4. **Image Processing**
   - `local-vision` select করলে image upload করতে পারবেন
   - Image analysis হবে

---

## ⚠️ Important Notes

### **1. Gateway Running থাকতে হবে**
```bash
# Gateway check
curl http://localhost:8001/health
```

**যদি running না থাকে:**
```bash
cd /home/sahon/Desktop/Open-AI-Gateway
python zombie_openai_router.py
```

---

### **2. API Base URL ঠিক থাকতে হবে**
```
http://localhost:8001/v1
```

**Important:**
- ✅ `/v1` add করতে হবে
- ❌ Trailing slash (`/`) দিবেন না

---

### **3. API Key ঠিক থাকতে হবে**
```
sk-sahon-cursor-2024
```

**Alternative Keys:**
- `sk-sahon-personal-2024` (unlimited)
- `sk-sahon-vscode-2024`
- `sk-sahon-test-2024`

---

## 🔍 Troubleshooting

### **Problem 1: Model Select করলে Response নেই**

**Check করুন:**
1. Gateway running আছে কিনা
2. API Base URL ঠিক আছে কিনা
3. API Key correct আছে কিনা

**Solution:**
```bash
# Gateway restart
cd /home/sahon/Desktop/Open-AI-Gateway
pkill -f zombie_openai_router
python zombie_openai_router.py
```

---

### **Problem 2: "Connection refused" Error**

**কারণ:** Gateway running নেই

**Solution:**
```bash
cd /home/sahon/Desktop/Open-AI-Gateway
python zombie_openai_router.py
```

---

### **Problem 3: "Invalid API key" Error**

**কারণ:** API key ভুল

**Solution:** `sk-sahon-cursor-2024` use করুন

---

## 📊 Expected Behavior

### **After Adding Model:**

1. ✅ Model list-এ দেখবেন
2. ✅ Toggle ON করতে পারবেন
3. ✅ Select করে use করতে পারবেন
4. ✅ Response পাবেন

### **What You'll See:**

- **Model Name:** `local-bengali-nlp`
- **Status:** Active (green toggle)
- **Usage:** Cursor IDE chat-এ select করতে পারবেন

---

## 🎓 Complete Example

### **Adding local-bengali-nlp:**

1. **Cursor Settings → Models**
2. **"+ Add Custom Model"** click
3. **Fill Information:**
   ```
   Model Name: local-bengali-nlp
   API Base: http://localhost:8001/v1
   API Key: sk-sahon-cursor-2024
   ```
4. **Save**
5. **Toggle ON** করুন
6. **Test:** Chat-এ select করে question করুন

---

## ✅ Summary

### **হ্যাঁ, কাজ করবে!** ✅

**কি করতে হবে:**
1. ✅ Gateway running রাখুন
2. ✅ Cursor Settings → Models
3. ✅ Model add করুন (`local-bengali-nlp`)
4. ✅ API Base: `http://localhost:8001/v1`
5. ✅ API Key: `sk-sahon-cursor-2024`
6. ✅ Toggle ON করুন
7. ✅ Test করুন

**সব ready!** 🎉

