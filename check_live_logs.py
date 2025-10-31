#!/usr/bin/env python3
"""
Check live logs automatically - Show what's actually being logged
"""

import os
import time
from pathlib import Path

LOG_DIR = Path("logs")
LOG_FILES = {
    "gateway": "logs/gateway_manual.log",
    "ollama_service": "logs/ollama_service.log",
    "orchestrator": "orchestration/logs/orchestrator.log",
    "bengali_nlp": "logs/bengali_nlp.log"
}

def get_recent_logs(filepath, lines=20):
    """Get recent lines from log file"""
    if not os.path.exists(filepath):
        return f"⚠️ Log file not found: {filepath}"
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            recent = all_lines[-lines:] if len(all_lines) > lines else all_lines
            return ''.join(recent)
    except Exception as e:
        return f"❌ Error reading {filepath}: {str(e)}"

def main():
    print("📋 Auto-Generated Logs Check")
    print("=" * 60)
    print(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    for name, filepath in LOG_FILES.items():
        print(f"\n🔍 {name.upper()}")
        print("-" * 60)
        content = get_recent_logs(filepath, 15)
        print(content)
        print()

if __name__ == "__main__":
    main()

