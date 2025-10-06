# OpenAI Gateway Project

এটি একটি সংগঠিত OpenAI Gateway প্রজেক্ট যা বিভিন্ন এজেন্ট এবং সার্ভিস নিয়ে গঠিত।

## 📁 প্রজেক্ট স্ট্রাকচার

### 🧪 Tests
- `tests/` - সকল টেস্ট স্ক্রিপ্ট এখানে সংরক্ষিত
- `test_agents.py` - এজেন্ট টেস্টিং
- `test_gateway.py` - গেটওয়ে টেস্টিং
- `test_streaming.py` - স্ট্রিমিং টেস্টিং
- `load_test_agents.py` - লোড টেস্টিং

### 📚 Documentation
- `docs/` - সকল ডকুমেন্টেশন এখানে সংরক্ষিত
- `audio_documentation/` - অডিও সম্পর্কিত ডকুমেন্টেশন
- API ডকুমেন্টেশন, আর্কিটেকচার গাইড ইত্যাদি

### 📊 Reports
- `reports/` - সকল টেস্ট রিপোর্ট এবং বিশ্লেষণ
- JSON ফরম্যাটে টেস্ট রেজাল্ট
- পারফরমেন্স রিপোর্ট

### 🛠 Scripts
- `scripts/` - সকল ইউটিলিটি স্ক্রিপ্ট
- রাউটার স্ক্রিপ্ট
- মনিটরিং স্ক্রিপ্ট
- স্টার্ট/স্টপ স্ক্রিপ্ট

### 🤖 Core Components
- `agents/` - বিভিন্ন এজেন্ট (Bengali NLP, Code Generation, Code Review ইত্যাদি)
- `core/` - মূল সার্ভিস (API Gateway, Auth Service, Orchestrator)
- `services/` - সহায়ক সার্ভিস
- `models/` - মডেল ম্যানেজমেন্ট
- `frontend/` - ফ্রন্টএন্ড কম্পোনেন্ট

## 🚀 Quick Start

```bash
# Dependencies install করুন
pip install -r docs/requirements.txt

# Agents start করুন
./scripts/start_agents.sh

# Tests run করুন
python tests/test_gateway.py
```

## 📋 Features

- ✅ সংগঠিত টেস্ট স্ট্রাকচার
- ✅ সম্পূর্ণ ডকুমেন্টেশন
- ✅ পারফরমেন্স মনিটরিং
- ✅ লোড টেস্টিং
- ✅ মাল্টি-এজেন্ট সিস্টেম
- ✅ Bengali NLP সাপোর্ট

## 🔧 Maintenance

প্রজেক্টটি সম্পূর্ণভাবে সংগঠিত এবং সব ফাইল তাদের উপযুক্ত স্থানে রয়েছে।
