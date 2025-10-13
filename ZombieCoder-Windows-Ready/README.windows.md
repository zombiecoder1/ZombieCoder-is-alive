# ZombieCoder Windows Ready

## Windows-এ কিভাবে চালাবেন

### ১. Python Install
- Python 3.10+ ডাউনলোড করুন: https://www.python.org/downloads/windows/
- Install করার সময় 'Add to PATH' টিক দিন।

### ২. VirtualEnv তৈরি ও একটিভ
```cmd
python -m venv venv
venv\Scripts\activate
```

### ৩. ডিপেন্ডেন্সি ইন্সটল
```cmd
pip install -r requirements.txt
pip install -r orchestration.requirements.txt
```

### ৪. এজেন্ট/গেটওয়ে চালু

#### Gateway চালু করুন:
```cmd
python zombie_openai_router.py
```

#### Orchestrator চালু করুন:
```cmd
cd orchestration
python services\orchestrator_main.py
```

#### এজেন্টগুলো চালু করুন:
```cmd
cd agents\bengali-nlp
python main.py
```
(এভাবে প্রতিটি agent-এর main.py চালু করুন)

---

## Fast Run (Batch script):
আপনি চাইলে সহজ করার জন্য windows-এ .bat ফাইল বানাতে পারেন:
```cmd
REM start_gateway.bat
@echo off
call venv\Scripts\activate
python zombie_openai_router.py
```

আরো সহজ করতে README বা .bat customize করতে পারেন!
