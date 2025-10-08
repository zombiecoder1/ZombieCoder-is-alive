# 🧟 ZombieCoder Open-AI-Gateway (Windows Edition)

**"যেখানে কোড ও কথা বলে"**

A complete OpenAI-compatible Gateway with multiple AI agents for Windows.

---

## 📋 প্রয়োজনীয় সফটওয়্যার

### ✅ Python 3.8 বা তার উপরে
- **Download**: https://www.python.org/downloads/
- ⚠️ Installation এর সময় **"Add Python to PATH"** অবশ্যই চেক করুন!

### ✅ curl (Optional - for status checks)
- Windows 10+ এ built-in আছে
- যদি না থাকে: https://curl.se/windows/

---

## 🚀 দ্রুত শুরু করুন (Quick Start)

### 1️⃣ প্রথমবার Setup
1. এই ফোল্ডারটি খুলুন
2. `START_ALL.bat` ডাবল ক্লিক করুন
3. স্বয়ংক্রিয়ভাবে সব install এবং start হবে!

### 2️⃣ পরবর্তীতে ব্যবহার
- **চালু করুন**: `START_ALL.bat` ডাবল ক্লিক করুন
- **বন্ধ করুন**: `STOP_ALL.bat` ডাবল ক্লিক করুন
- **স্ট্যাটাস দেখুন**: `CHECK_STATUS.bat` ডাবল ক্লিক করুন

---

## 📊 সার্ভিস এন্ডপয়েন্টস

| Service | Port | URL |
|---------|------|-----|
| 🌐 **Gateway** | 8001 | http://localhost:8001 |
| 🇧🇩 **Bengali NLP** | 8002 | http://localhost:8002 |
| 💻 **Code Generation** | 8003 | http://localhost:8003 |
| 🔍 **Code Review** | 8004 | http://localhost:8004 |
| 📝 **Documentation** | 8005 | http://localhost:8005 |
| 🧪 **Testing** | 8006 | http://localhost:8006 |
| 🚀 **Deployment** | 8007 | http://localhost:8007 |

---

## 🎯 ফোল্ডার স্ট্রাকচার

```
ZombieCoder-Windows/
├── START_ALL.bat          # সব সার্ভিস চালু করুন
├── STOP_ALL.bat           # সব সার্ভিস বন্ধ করুন
├── CHECK_STATUS.bat       # স্ট্যাটাস চেক করুন
├── requirements.txt       # Python dependencies
├── README.md              # এই ফাইল
├── zombie_openai_router.py # Main Gateway
├── agents/                # All AI Agents
│   ├── bengali-nlp/
│   ├── code-generation/
│   ├── code-review/
│   ├── documentation/
│   ├── testing/
│   └── deployment/
└── logs/                  # Log files
```

---

## 🔧 ম্যানুয়াল Setup (যদি প্রয়োজন হয়)

### Python Virtual Environment তৈরি করুন:
```cmd
python -m venv venv
venv\Scripts\activate
```

### Dependencies Install করুন:
```cmd
pip install -r requirements.txt
```

### Gateway চালু করুন:
```cmd
python zombie_openai_router.py
```

### Individual Agent চালু করুন:
```cmd
cd agents\bengali-nlp
python main.py
```

---

## 🩺 সমস্যা সমাধান (Troubleshooting)

### ❌ "Python not found"
- Python install করুন এবং PATH-এ add করুন
- Command Prompt খুলে `python --version` চেক করুন

### ❌ Port already in use
1. `STOP_ALL.bat` চালান
2. Task Manager খুলে Python processes kill করুন
3. আবার `START_ALL.bat` চালান

### ❌ Dependencies install হচ্ছে না
```cmd
python -m pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

### ❌ Services start হচ্ছে না
1. Firewall check করুন
2. Antivirus temporarily disable করুন
3. `logs/` folder-এ log files দেখুন

---

## 📝 উদাহরণ ব্যবহার

### Gateway Health Check:
```cmd
curl http://localhost:8001/health
```

### Bengali NLP Test:
```cmd
curl -X POST http://localhost:8002/api/process ^
  -H "Content-Type: application/json" ^
  -d "{\"text\":\"আমি বাংলায় লিখছি\"}"
```

### Code Generation Test:
```cmd
curl -X POST http://localhost:8003/api/generate ^
  -H "Content-Type: application/json" ^
  -d "{\"prompt\":\"Create a Python function\",\"language\":\"python\"}"
```

---

## 🎨 Features

✅ OpenAI-compatible API Gateway  
✅ 6 Specialized AI Agents  
✅ Bengali Language Support  
✅ Code Generation & Review  
✅ Documentation Generator  
✅ Testing Automation  
✅ Deployment Assistant  
✅ Easy Windows Setup  
✅ No Docker Required  
✅ Portable (Can run from USB)  

---

## 👨‍💻 তৈরি করেছেন

**ZombieCoder**  
- 🌐 Website: https://zombiecoder.my.id/  
- 📧 Email: infi@zombiecoder.my.id  
- 📞 Contact: +880 1323-626282  
- 🏢 Company: Developer Zone  
- 👤 Owner: Sahon Srabon  

---

## 📄 License

This is a proprietary software created by ZombieCoder.

---

## 🔄 Update History

- **v1.0.0** (2025-10-07): Initial Windows Release
  - All 6 agents working
  - Gateway fully functional
  - Complete batch scripts
  - Bengali support included

---

## 💡 Tips

1. **প্রথমবার চালানোর সময়** 2-3 মিনিট সময় লাগতে পারে (dependencies install এর জন্য)
2. **Firewall popup** আসলে "Allow access" দিন
3. **Log files** দেখতে `logs/` folder check করুন
4. **একসাথে multiple projects** চালাতে পারবেন না (port conflict হবে)
5. **Browser-এ** http://localhost:8001 visit করুন Gateway দেখতে

---

## 🆘 Support

যদি কোনো সমস্যা হয়, আমাদের সাথে যোগাযোগ করুন:
- Email: infi@zombiecoder.my.id
- Phone: +880 1323-626282

---

**🎉 Enjoy coding with ZombieCoder! 🧟‍♂️**

