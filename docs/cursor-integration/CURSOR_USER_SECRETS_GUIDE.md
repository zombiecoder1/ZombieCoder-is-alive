# Cursor Cloud Agents - User Secrets Setup Guide

## 🔐 User Secrets Setup

### আপনার Cursor Dashboard-এ যা দেখছেন:

#### **User Secrets Section:**
- **Left Input Field:** Secret name (environment variable name)
- **Right Input Field:** Secret value (API key বা value)
- **Buttons:** Refresh, Create

---

## ✅ কি Add করতে হবে?

### Option 1: API Key as Secret (Recommended)

**Secret Name:** `CURSOR_API_KEY`  
**Secret Value:** `key_abc3d29f7d1c01f63bee53979a3f56f6`

**কেন?**
- Cursor Cloud Agents environment-এ automatically inject হবে
- Background agents use করতে পারবে
- Secure storage

---

### Option 2: Gateway API Key (Optional)

**Secret Name:** `ZOMBIECODER_GATEWAY_KEY`  
**Secret Value:** `sk-sahon-personal-2024`

**কেন?**
- যদি Cursor Cloud Agents থেকে আমাদের gateway use করতে চান
- External API access

---

## 📋 Step-by-Step Setup

### Step 1: User Secrets Section-এ যান
```
Cursor Dashboard → Cloud Agents → User Secrets
```

### Step 2: Secret Name Add করুন
```
Left Input Field: CURSOR_API_KEY
```

### Step 3: Secret Value Add করুন
```
Right Input Field: key_abc3d29f7d1c01f63bee53979a3f56f6
```

### Step 4: Create Button Click করুন

---

## ⚠️ Important Notes

### 1. **User Secrets vs Team Secrets**
- **User Secrets:** শুধু আপনার account-এর জন্য
- **Team Secrets:** পুরো team-এর জন্য share

### 2. **Environment Variables**
- User Secrets automatically environment variables হিসেবে inject হয়
- Background agents access করতে পারবে
- `process.env.CURSOR_API_KEY` হিসেবে available

### 3. **Security**
- ✅ Secrets encrypted storage
- ✅ Never share publicly
- ✅ Treat like passwords

---

## 🎯 আমাদের Gateway-এর জন্য

### এখন পর্যন্ত যা করা হয়েছে:

1. ✅ **Gateway-এ Cursor API Key Added:**
   ```bash
   # .env file
   CURSOR_API_KEY=key_abc3d29f7d1c01f63bee53979a3f56f6
   ```

2. ✅ **Cursor Provider Created:**
   - `core/providers/cursor_provider.py`
   - Gateway-এ integrated

3. ✅ **Models Added:**
   - `cursor-default`
   - `cursor-agent`
   - `cursor-cloud`

---

## 💡 User Secrets Add করার প্রয়োজন আছে?

### **Short Answer: না, এখন প্রয়োজন নেই**

### **কারণ:**
1. ✅ **Gateway-এ already configured** - `.env` file-এ আছে
2. ✅ **Local integration working** - Gateway directly Cursor API call করবে
3. ✅ **Cloud Agents separate** - User Secrets শুধু Cursor Cloud Agents-এর জন্য

### **কখন লাগবে:**
- যদি Cursor Cloud Agents থেকে আমাদের gateway call করতে চান
- যদি Cursor Cloud Agents-কে environment variable দিতে চান
- যদি Cloud Agents-এ background processing করতে চান

---

## 🔧 Current Setup Status

### ✅ Gateway Integration:
- Cursor API Key: Configured in `.env`
- Provider: Created and integrated
- Models: Available (`cursor-default`, `cursor-agent`, `cursor-cloud`)
- Auto-fallback: Enabled

### ✅ Cursor Dashboard:
- User API Key: Created (`sk-sahon-cursor-2024`)
- User Secrets: Optional (not needed for gateway)

---

## 📝 Summary

**User Secrets add করতে হবে না এখন:**
- Gateway-এ already configured
- Local integration working
- Cloud Agents separate use case

**যদি add করতে চান:**
- Secret Name: `CURSOR_API_KEY`
- Secret Value: `key_abc3d29f7d1c01f63bee53979a3f56f6`
- Purpose: Cloud Agents environment variable

---

**✅ Gateway Ready!**  
**🎉 এখন Cursor API use করতে পারবেন!**

