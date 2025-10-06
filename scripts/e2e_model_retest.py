#!/usr/bin/env python3
import json
import sys
import time

GATEWAY = "http://127.0.0.1:8001"
MODELS = [
    "gpt-3.5-turbo",
    "gpt-4",
    "gpt-4-turbo",
    "codex",
    "davinci-codex",
    "claude-instant",
    "claude",
    "tts-1",
    "whisper-1",
]

OUTFILE = "full_e2e_models_retest.json"

# Try requests, then httpx, then urllib
client = None
client_name = None
try:
    import requests
    client = requests
    client_name = 'requests'
except Exception:
    try:
        import httpx
        client = httpx
        client_name = 'httpx'
    except Exception:
        import urllib.request
        import urllib.error
        client = None
        client_name = 'urllib'

print(f"Using HTTP client: {client_name}")
results = {"timestamp": time.ctime(), "tests": []}

for m in MODELS:
    payload = {
        "model": m,
        "messages": [{"role": "user", "content": f"End-to-end retest for model {m}"}],
        "max_tokens": 200
    }
    entry = {"model": m, "ok": False, "status_code": None, "response": None, "error": None}
    try:
        if client_name == 'requests':
            resp = requests.post(f"{GATEWAY}/v1/chat/completions", json=payload, headers={"Authorization": "Bearer test-token"}, timeout=20)
            entry['status_code'] = resp.status_code
            try:
                entry['response'] = resp.json()
            except Exception:
                entry['response'] = resp.text
            entry['ok'] = resp.status_code == 200
            if not entry['ok']:
                entry['error'] = entry['response']
        elif client_name == 'httpx':
            resp = httpx.post(f"{GATEWAY}/v1/chat/completions", json=payload, headers={"Authorization": "Bearer test-token"}, timeout=20.0)
            entry['status_code'] = resp.status_code
            try:
                entry['response'] = resp.json()
            except Exception:
                entry['response'] = resp.text
            entry['ok'] = resp.status_code == 200
            if not entry['ok']:
                entry['error'] = entry['response']
        else:
            import urllib.request, urllib.error
            data = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(f"{GATEWAY}/v1/chat/completions", data=data, headers={"Content-Type": "application/json", "Authorization": "Bearer test-token"}, method='POST')
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = resp.read().decode('utf-8')
                entry['status_code'] = resp.getcode()
                try:
                    entry['response'] = json.loads(body)
                except Exception:
                    entry['response'] = body
                entry['ok'] = entry['status_code'] == 200
    except Exception as e:
        entry['error'] = str(e)
    results['tests'].append(entry)
    # small pause
    time.sleep(0.2)

with open(OUTFILE, 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"Wrote {OUTFILE}")
