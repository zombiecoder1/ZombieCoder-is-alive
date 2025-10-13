#!/bin/bash

# ZombieCoder Portable Snapshot Creator
# Creates a deployment-ready ZIP archive

echo "🧠 ZombieCoder Snapshot Creator"
echo "================================"
echo ""

# Configuration
SNAPSHOT_NAME="ZombieCoder_Stable_Snapshot_$(date +%Y%m%d_%H%M%S).zip"
PROJECT_DIR="/home/sahon/Desktop/Open-AI-Gateway"
OUTPUT_DIR="/home/sahon/Desktop"

cd "$PROJECT_DIR" || exit 1

echo "📦 Creating portable snapshot..."
echo "Output: $OUTPUT_DIR/$SNAPSHOT_NAME"
echo ""

# Create ZIP with exclusions
zip -r "$OUTPUT_DIR/$SNAPSHOT_NAME" . \
    -x "*/__pycache__/*" \
    -x "*/node_modules/*" \
    -x "*/.next/*" \
    -x "*/dist/*" \
    -x "*/build/*" \
    -x "*.log" \
    -x "*.tmp" \
    -x "*/.cache/*" \
    -x "*/.idea/*" \
    -x "*/.vscode/*" \
    -x "*.env.local" \
    -x "*/.git/*" \
    -x "*.pyc" \
    -x "*/.DS_Store" \
    -x "*/venv/lib/python*/site-packages/*" \
    -x "*/logs/*" \
    -q

if [ $? -eq 0 ]; then
    FILESIZE=$(du -h "$OUTPUT_DIR/$SNAPSHOT_NAME" | cut -f1)
    echo ""
    echo "✅ Snapshot created successfully!"
    echo ""
    echo "📊 Details:"
    echo "   Location: $OUTPUT_DIR/$SNAPSHOT_NAME"
    echo "   Size: $FILESIZE"
    echo ""
    echo "📋 What's included:"
    echo "   ✅ server/monitor/rt_dashboard_pro.py"
    echo "   ✅ server/monitor/start_dashboard_pro.sh"
    echo "   ✅ admin/ (Next.js panel)"
    echo "   ✅ zombie_openai_router.py"
    echo "   ✅ Configuration files"
    echo "   ✅ Documentation"
    echo ""
    echo "🚫 Excluded:"
    echo "   ❌ __pycache__, node_modules"
    echo "   ❌ Log files, cache"
    echo "   ❌ Large venv site-packages"
    echo ""
    echo "🧪 Next steps:"
    echo "   1. Extract: unzip $SNAPSHOT_NAME"
    echo "   2. Setup: cd Open-AI-Gateway && python3 -m venv venv"
    echo "   3. Install: source venv/bin/activate && pip install -r requirements.txt"
    echo "   4. Run: ./server/monitor/start_dashboard_pro.sh"
    echo ""
else
    echo "❌ Error creating snapshot"
    exit 1
fi

