# Cursor IDE - Local Gateway Configuration Fix

## ✅ সমস্যা সমাধান

### সমস্যা:
- Cursor IDE-এ "403 Forbidden" error
- Gateway response দিচ্ছে না

### সমাধান:

#### Step 1: Cursor Settings Configuration
1. **Cursor IDE** open করুন
2. **Settings** (Ctrl+,) → **Models** সেকশনে যান
3. **Override OpenAI Base URL** toggle **ON** করুন
4. **URL field** এ লিখুন: `http://localhost:8001/v1`
5. **OpenAI API Key** field এ লিখুন: `sk-sahon-cursor-2024`

#### Step 2: Model Selection
- **Model dropdown** থেকে `local-code-gen` select করুন
- অথবা `local-bengali-nlp` ব্যবহার করুন

#### Step 3: Verify Gateway
Gateway চলছে কিনা check করুন:
```bash
curl http://localhost:8001/health
```

#### Step 4: Test API Key
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-sahon-cursor-2024" \
  -d '{"model":"local-code-gen","messages":[{"role":"user","content":"test"}],"max_tokens":50}'
```

### Important Notes:
- ✅ Gateway port 8001-এ চলতে হবে
- ✅ সব agents (8002-8007) চলতে হবে
- ✅ API Key: `sk-sahon-cursor-2024` (unlimited access)
- ✅ Base URL: `http://localhost:8001/v1` (no trailing slash)

### Available Models:
- `local-code-gen` - Code Generation (Recommended)
- `local-code-review` - Code Review
- `local-bengali-nlp` - Bengali NLP
- `local-testing` - Testing
- `local-docs` - Documentation
- `local-deploy` - Deployment
- `local-vision` - Vision/Image

### If Still Not Working:
1. Cursor IDE **restart** করুন
2. Gateway **restart** করুন: `python zombie_openai_router.py`
3. Check **Gateway logs**: `tail -f /tmp/gateway.log`

