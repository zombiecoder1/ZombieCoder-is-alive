import psutil
from datetime import datetime
procs = []
for p in psutil.process_iter(['pid','name','memory_info']):
    try:
        mem = p.info['memory_info'].rss
n        procs.append((p.info['pid'], p.info['name'], mem))
    except Exception:
        pass
procs.sort(key=lambda x: x[2], reverse=True)
print('Snapshot at', datetime.now().isoformat())
for pid,name,mem in procs[:15]:
    print(pid, name, f"{mem/1024/1024:.2f} MB")
