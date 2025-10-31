# Cursor API Integration Guide

## 🔑 Cursor User API Key

### API Key Information:
- **Key:** `key_abc3d29f7d1c01f63bee53979a3f56f6`
- **Type:** User API Key
- **Purpose:** Cursor Agent CLI and Cloud Agent API access

### ⚠️ Important Security Note:
- **এই key শুধুমাত্র একবার দেখানো হয়**
- **যদি হারিয়ে যায়, নতুন key তৈরি করতে হবে**
- **Copy করে safe place-এ রাখুন**

---

## 🎯 What Can You Do with This API Key?

### 1. **Cursor Agent CLI**
- Command line থেকে Cursor platform access
- Scripts এবং automation
- Project management

### 2. **Cloud Agent API**
- Programmatic access to Cursor Cloud Agents
- Integration with external tools
- Custom workflows

### 3. **Project Management**
- Cursor projects access
- File operations
- Code analysis

---

## 🔧 Environment Variable Setup

### Option 1: System Environment Variable
```bash
export CURSOR_API_KEY=key_abc3d29f7d1c01f63bee53979a3f56f6
```

### Option 2: .env File (Recommended)
```bash
# Create .env file in project root
echo "CURSOR_API_KEY=key_abc3d29f7d1c01f63bee53979a3f56f6" >> .env
```

### Option 3: Project-Specific .env
```bash
# In admin/ folder
cd admin
echo "NEXT_PUBLIC_CURSOR_API_KEY=key_abc3d29f7d1c01f63bee53979a3f56f6" >> .env.local
```

---

## 📋 ENV Variable Names (Common Patterns)

### For Next.js/React:
```env
NEXT_PUBLIC_CURSOR_API_KEY=key_abc3d29f7d1c01f63bee53979a3f56f6
CURSOR_API_KEY=key_abc3d29f7d1c01f63bee53979a3f56f6
```

### For Python:
```python
# .env file
CURSOR_API_KEY=key_abc3d29f7d1c01f63bee53979a3f56f6

# In code
import os
from dotenv import load_dotenv
load_dotenv()
CURSOR_API_KEY = os.getenv('CURSOR_API_KEY')
```

### For Shell Scripts:
```bash
export CURSOR_API_KEY=key_abc3d29f7d1c01f63bee53979a3f56f6
```

---

## 🔗 Integration with Our Gateway

### Option 1: Add as Provider
আমাদের gateway-এ Cursor API作为一个新的provider যোগ করা যাবে:

```python
# core/provider/cursor_provider.py
class CursorProvider(BaseProvider):
    def __init__(self):
        self.api_key = os.getenv('CURSOR_API_KEY')
        self.base_url = 'https://api.cursor.com/v1'
    
    def generate(self, prompt, options=None):
        # Call Cursor API
        pass
```

### Option 2: Use in Admin Panel
Admin panel-এ Cursor API integration:

```typescript
// admin/lib/cursor-api.ts
const CURSOR_API_KEY = process.env.NEXT_PUBLIC_CURSOR_API_KEY
const CURSOR_API_URL = 'https://api.cursor.com/v1'

export async function callCursorAPI(endpoint: string, data: any) {
  const response = await fetch(`${CURSOR_API_URL}/${endpoint}`, {
    headers: {
      'Authorization': `Bearer ${CURSOR_API_KEY}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(data)
  })
  return response.json()
}
```

---

## 📖 Cursor API Documentation

**Official Docs:** Dashboard → "Docs" (left sidebar)

**Common Endpoints:**
- `/v1/agents` - List agents
- `/v1/projects` - Project management
- `/v1/chat` - Chat completions
- `/v1/code` - Code operations

---

## ⚠️ Important Notes

1. **API Key Security:**
   - ✅ `.env` file-এ রাখুন
   - ✅ `.gitignore`-এ add করুন
   - ❌ কোডে hardcode করবেন না

2. **Rate Limits:**
   - Cursor API-এর rate limits check করুন
   - আমাদের gateway-এর rate limiter use করুন

3. **Integration:**
   - Cursor API আমাদের gateway-এর সাথে integrate করা যাবে
   - Separate provider হিসেবে add করা যাবে

---

## 🔄 Next Steps

1. **API Key Setup:**
   ```bash
   # Project root-এ .env file তৈরি করুন
   echo "CURSOR_API_KEY=key_abc3d29f7d1c01f63bee53979a3f56f6" >> .env
   ```

2. **Documentation Check:**
   - Cursor Dashboard → Docs
   - API endpoints এবং usage দেখুন

3. **Integration Decision:**
   - Gateway-এ provider হিসেবে add করবেন?
   - অথবা admin panel-এ direct use করবেন?

**API Key:** `key_abc3d29f7d1c01f63bee53979a3f56f6`  
**ENV Variable:** `CURSOR_API_KEY`

