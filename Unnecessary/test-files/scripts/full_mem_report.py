import psutil
from datetime import datetime

print('Snapshot at', datetime.now().isoformat())
vm = psutil.virtual_memory()
print(f"Total: {vm.total/1024/1024:.2f} MB, Used: {vm.used/1024/1024:.2f} MB, Free: {vm.available/1024/1024:.2f} MB, Percent: {vm.percent}%")

procs = []
for p in psutil.process_iter(['pid','name','username','memory_info','create_time','cmdline']):
    try:
        mem = p.info['memory_info'].rss
        procs.append((mem, p.info['pid'], p.info['name'], p.info.get('username'), p.info.get('create_time'), p.info.get('cmdline')))
    except Exception:
        pass

procs.sort(reverse=True)
print('\nTop 20 processes by RSS:')
for mem,pid,name,user,ctime,cmd in procs[:20]:
    cmdstr = ' '.join(cmd) if cmd else ''
    print(f"{pid:6} {name:25} {mem/1024/1024:8.2f} MB {user:20} {cmdstr}")

print('\nTop Python processes:')
for mem,pid,name,user,ctime,cmd in [p for p in procs if p[2].lower().startswith('python')][:20]:
    cmdstr = ' '.join(cmd) if cmd else ''
    print(f"{pid:6} {name:25} {mem/1024/1024:8.2f} MB {user:20} {cmdstr}")
