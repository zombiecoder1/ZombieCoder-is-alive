# Unnecessary Files Backup

এই ফোল্ডারে প্রজেক্টের অপ্রয়োজনীয় কিন্তু সংরক্ষিত ফাইল/ফোল্ডার রয়েছে।

## ফোল্ডার স্ট্রাকচার

### 📋 test-files/ (1.0M)
- Test scripts এবং validation files
- Old/duplicate Python scripts
- Projects folder (development/test projects)
- Monitoring folder
- Tests folder

**কনটেন্ট:**
- `test.py`, `comprehensive_system_test.py`, `enhanced_system_test.py`, `system_validation_test.py`
- `test_results.log`
- `cache_warmup.py`, `simple_router.py`, `run.py` (old versions)
- `scripts/` folder (duplicate files)
- `projects/` folder
- `monitoring/` folder
- `tests/` folder

### 📝 docs-backup/ (544K)
- Documentation এবং setup guides
- Optimization reports
- Test summaries
- docs/ folder

**কনটেন্ট:**
- `SETUP_COMPLETE.md`
- `VALIDATION_SUMMARY.md`
- `final_optimization_report.json`
- `final_test_summary.json`
- `docs/` folder

### 📊 logs-backup/ (44K)
- Root level log files (agents-এর নিজস্ব logs আলাদা আছে)

**কনটেন্ট:**
- `deployment.log`
- `documentation.log`
- `testing.log`
- `system.log`

### 💾 databases-backup/ (68K)
- Root level memory databases (agents-এর নিজস্ব DB আলাদা আছে)

**কনটেন্ট:**
- `deployment_memory.db`
- `documentation_memory.db`
- `testing_memory.db`

### 📈 reports-backup/ (184K)
- Test এবং performance reports

### 🪟 windows-build/ (540K)
- Windows platform জন্য build files
- `ZombieCoder-Windows/` folder
- `ZombieCoder-Windows-v1.0.0.zip`

### 🛠️ development-files/ (624K)
- Extra development folders যা বর্তমানে ব্যবহার হচ্ছে না

**কনটেন্ট:**
- `core/` - Extra core services
- `services/` - Additional services
- `models/` - Model configurations
- `data/` - Development data
- `tools/` - Extra tools
- `deployment/` - Deployment scripts

## মোট সংরক্ষিত: ~3.0MB

## কখন ব্যবহার করবেন?

- 🔧 **Development**: Test/debug করার সময়
- 📊 **Analysis**: পুরনো reports দেখার জন্য
- 🪟 **Windows**: Windows platform-এ deploy করতে
- 🔍 **Reference**: পুরনো implementation দেখার জন্য

## নিরাপদে মুছে ফেলা যাবে?

হ্যাঁ, যদি:
- ✅ Current system সঠিকভাবে চলছে
- ✅ সব agents healthy
- ✅ API সঠিকভাবে কাজ করছে
- ✅ আর কোনো debugging/development প্রয়োজন নেই

তবে, সাবধানতার জন্য এটি রাখাই ভালো।

---
**Created:** 2025-10-08
**Backup Size:** ~3.0 MB
**Status:** Safe to keep or delete

