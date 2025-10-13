# /server/monitor/rt_dashboard_pro.py
# Advanced Unified Dashboard for ZombieCoder System

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
import httpx
import asyncio
import psutil
import time
import os
import json
from pathlib import Path
from datetime import datetime, timedelta

app = FastAPI(title="ZombieCoder Advanced Monitor")

# Service configuration
SERVICES = {
    "gateway": {"port": 8001, "type": "core"},
    "orchestrator": {"port": 8100, "type": "core"},
    "bengali_nlp": {"port": 8002, "type": "agent"},
    "code_generation": {"port": 8003, "type": "agent"},
    "code_review": {"port": 8004, "type": "agent"},
    "documentation": {"port": 8005, "type": "agent"},
    "testing": {"port": 8006, "type": "agent"},
    "deployment": {"port": 8007, "type": "agent"},
}

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ADMIN_DIR = BASE_DIR / "admin"

async def get_advanced_health(service, config):
    """Get detailed health metrics from service"""
    port = config["port"]
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            start = time.time()
            resp = await client.get(f"http://127.0.0.1:{port}/health")
            latency = round((time.time() - start) * 1000, 2)
            
            data = resp.json()
            return {
                "name": service,
                "type": config["type"],
                "status": data.get("status", "unknown"),
                "model": data.get("model", "N/A"),
                "latency_ms": latency,
                "memory_hit": data.get("memory_hit", 0),
                "routing_count": data.get("routing_count", 0),
                "last_task": data.get("last_task", "idle"),
                "load_percent": data.get("load_percent", 0),
                "success_rate": data.get("success_rate", 100.0),
                "timestamp": data.get("timestamp", ""),
            }
    except Exception as e:
        return {
            "name": service,
            "type": config["type"],
            "status": "down",
            "model": "N/A",
            "latency_ms": None,
            "memory_hit": 0,
            "routing_count": 0,
            "last_task": "N/A",
            "load_percent": 0,
            "success_rate": 0,
            "timestamp": "",
            "error": str(e)
        }

def scan_admin_folder():
    """Scan admin folder for file audit"""
    if not ADMIN_DIR.exists():
        return {
            "error": "Admin folder not found",
            "path": str(ADMIN_DIR)
        }
    
    files_data = []
    total_files = 0
    empty_files = 0
    outdated_files = 0
    
    cutoff_date = datetime.now() - timedelta(days=7)
    
    for root, dirs, files in os.walk(ADMIN_DIR):
        # Skip node_modules, venv, etc.
        dirs[:] = [d for d in dirs if d not in ['node_modules', 'venv', '__pycache__', '.git']]
        
        for file in files:
            if file.startswith('.'):
                continue
                
            filepath = Path(root) / file
            try:
                stat = filepath.stat()
                size = stat.st_size
                mtime = datetime.fromtimestamp(stat.st_mtime)
                
                total_files += 1
                
                # Check if empty
                is_empty = size == 0
                if is_empty:
                    empty_files += 1
                
                # Check if outdated
                is_outdated = mtime < cutoff_date
                if is_outdated:
                    outdated_files += 1
                
                status = "active"
                if is_empty:
                    status = "empty"
                elif is_outdated:
                    status = "outdated"
                
                files_data.append({
                    "name": file,
                    "path": str(filepath.relative_to(BASE_DIR)),
                    "size": size,
                    "size_human": format_bytes(size),
                    "modified": mtime.strftime("%Y-%m-%d %H:%M:%S"),
                    "days_ago": (datetime.now() - mtime).days,
                    "status": status
                })
            except Exception as e:
                continue
    
    # Sort by modification time (newest first)
    files_data.sort(key=lambda x: x["days_ago"])
    
    return {
        "total_files": total_files,
        "empty_files": empty_files,
        "outdated_files": outdated_files,
        "active_files": total_files - empty_files - outdated_files,
        "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "files": files_data[:50]  # Limit to 50 files for display
    }

def format_bytes(bytes):
    """Convert bytes to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes < 1024.0:
            return f"{bytes:.1f} {unit}"
        bytes /= 1024.0
    return f"{bytes:.1f} TB"

@app.get("/monitor/data")
async def monitor_data():
    """Get all real-time system data"""
    start = time.time()
    
    # Gather service health
    results = await asyncio.gather(*[
        get_advanced_health(s, c) for s, c in SERVICES.items()
    ])
    
    # System metrics
    sys = psutil.virtual_memory()
    cpu = psutil.cpu_percent(interval=0.1)
    
    # Calculate smart routing efficiency
    total_routes = sum(r["routing_count"] for r in results)
    avg_success = sum(r["success_rate"] for r in results) / len(results) if results else 0
    
    duration = round((time.time() - start) * 1000, 2)
    
    return JSONResponse({
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "cpu_percent": round(cpu, 1),
        "memory_percent": round(sys.percent, 1),
        "memory_used_gb": round(sys.used / (1024**3), 2),
        "memory_total_gb": round(sys.total / (1024**3), 2),
        "services": results,
        "smart_routing": {
            "total_routes": total_routes,
            "avg_success_rate": round(avg_success, 1),
            "active_agents": sum(1 for r in results if r["status"] != "down" and r["type"] == "agent")
        },
        "response_time_ms": duration
    })

@app.get("/monitor/admin-report")
async def admin_report():
    """Get admin folder scan report"""
    report = scan_admin_folder()
    return JSONResponse(report)

@app.post("/monitor/chat")
async def chat_with_ai(request: Request):
    """Real-time chat with local AI gateway - Smart Routing Enabled"""
    try:
        body = await request.json()
        user_message = body.get("content", "")
        
        if not user_message:
            return JSONResponse({
                "error": "No message provided",
                "reply": "⚠️ Please enter a message",
                "success": False
            }, status_code=400)
        
        # Call real local gateway with smart routing
        async with httpx.AsyncClient(timeout=20.0) as client:
            start = time.time()
            
            # Request to local gateway (port 8001) with personal API key
            resp = await client.post(
                "http://127.0.0.1:8001/v1/chat/completions",
                headers={
                    "Authorization": "Bearer sk-sahon-personal-2024",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-3.5-turbo",
                    "messages": [{"role": "user", "content": user_message}],
                    "temperature": 0.7,
                    "max_tokens": 200,
                    "stream": False
                }
            )
            
            latency = round((time.time() - start) * 1000, 2)
            
            # Parse response
            if resp.status_code == 200:
                data = resp.json()
                reply = data.get("choices", [{}])[0].get("message", {}).get("content", "No response")
                model_used = data.get("model", "unknown")
                agent_used = data.get("agent", "unknown")
                
                return JSONResponse({
                    "status": "success",
                    "reply": reply,
                    "model": model_used,
                    "agent": agent_used,
                    "latency_ms": latency,
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "success": True,
                    "source": "local_gateway"
                })
            else:
                return JSONResponse({
                    "error": f"Gateway returned {resp.status_code}",
                    "reply": f"⚠️ Gateway error: {resp.status_code}",
                    "success": False
                }, status_code=resp.status_code)
            
    except httpx.ConnectError:
        return JSONResponse({
            "error": "Gateway not running on port 8001",
            "reply": "⚠️ Local AI Gateway is offline. Please start with: python3 zombie_openai_router.py",
            "success": False,
            "source": "error"
        }, status_code=503)
    except httpx.TimeoutException:
        return JSONResponse({
            "error": "Request timeout",
            "reply": "⏱️ Request timed out. Gateway might be overloaded.",
            "success": False,
            "source": "error"
        }, status_code=504)
    except Exception as e:
        return JSONResponse({
            "error": str(e),
            "reply": f"❌ Error: {str(e)}",
            "success": False,
            "source": "error"
        }, status_code=500)

@app.get("/monitor/export")
async def export_data():
    """Export current system data as JSON file"""
    data = await monitor_data()
    admin_data = await admin_report()
    
    export = {
        "export_time": datetime.now().isoformat(),
        "system_data": json.loads(data.body),
        "admin_audit": json.loads(admin_data.body)
    }
    
    # Save to file
    export_path = BASE_DIR / "logs" / f"export_{int(time.time())}.json"
    export_path.parent.mkdir(exist_ok=True)
    
    with open(export_path, 'w') as f:
        json.dump(export, f, indent=2)
    
    return FileResponse(
        export_path,
        media_type="application/json",
        filename=f"zombiecoder_export_{int(time.time())}.json"
    )

@app.get("/monitor", response_class=HTMLResponse)
def monitor_ui():
    """Advanced unified dashboard UI"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>ZombieCoder Advanced Dashboard</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: 'Courier New', monospace;
                background: linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%);
                color: #00ff00;
                padding: 20px;
                min-height: 100vh;
            }
            .container { max-width: 1800px; margin: 0 auto; }
            h1 {
                text-align: center;
                color: #00ff00;
                text-shadow: 0 0 20px #00ff00;
                margin-bottom: 10px;
                font-size: 2.5em;
            }
            .subtitle {
                text-align: center;
                color: #00aa00;
                margin-bottom: 30px;
                font-size: 0.9em;
            }
            
            /* Grid Layout */
            .dashboard-grid {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 20px;
                margin-bottom: 20px;
            }
            
            /* Cards */
            .card {
                background: rgba(0, 40, 0, 0.5);
                border: 2px solid #00ff00;
                border-radius: 10px;
                padding: 20px;
                box-shadow: 0 0 20px rgba(0, 255, 0, 0.3);
            }
            .card h2 {
                color: #00ff00;
                margin-bottom: 15px;
                font-size: 1.3em;
                border-bottom: 1px solid #00ff00;
                padding-bottom: 10px;
            }
            
            /* System Stats */
            .stat-row {
                display: flex;
                justify-content: space-between;
                padding: 8px 0;
                border-bottom: 1px solid #003300;
            }
            .stat-label { color: #00aa00; }
            .stat-value { color: #00ff00; font-weight: bold; }
            
            /* Services Table */
            table {
                width: 100%;
                border-collapse: collapse;
                font-size: 0.85em;
            }
            th, td {
                padding: 10px;
                text-align: left;
                border: 1px solid #003300;
            }
            th {
                background: #002200;
                color: #00ff00;
                font-weight: bold;
            }
            tr:hover { background: rgba(0, 255, 0, 0.05); }
            
            .status-up { color: #00ff00; }
            .status-down { color: #ff0000; }
            .status-warn { color: #ffaa00; }
            
            /* Chat Box */
            .chat-container {
                background: #000;
                border: 2px solid #00ff00;
                border-radius: 10px;
                padding: 15px;
                height: 400px;
                display: flex;
                flex-direction: column;
            }
            #chat-log {
                flex: 1;
                overflow-y: auto;
                margin-bottom: 15px;
                padding: 10px;
                background: #0a0a0a;
                border: 1px solid #003300;
                border-radius: 5px;
            }
            .chat-message {
                margin: 10px 0;
                padding: 8px;
                border-radius: 5px;
            }
            .chat-user {
                background: rgba(0, 100, 255, 0.2);
                color: #00aaff;
            }
            .chat-ai {
                background: rgba(0, 255, 0, 0.2);
                color: #00ff00;
            }
            .chat-input-area {
                display: flex;
                gap: 10px;
            }
            #chat-input {
                flex: 1;
                background: #0a0a0a;
                border: 1px solid #00ff00;
                color: #00ff00;
                padding: 10px;
                border-radius: 5px;
                font-family: 'Courier New', monospace;
            }
            #chat-send {
                background: #00ff00;
                color: #000;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                cursor: pointer;
                font-weight: bold;
                font-family: 'Courier New', monospace;
            }
            #chat-send:hover {
                background: #00aa00;
                box-shadow: 0 0 10px #00ff00;
            }
            
            /* Buttons */
            .btn {
                background: #00ff00;
                color: #000;
                border: none;
                padding: 12px 24px;
                border-radius: 5px;
                cursor: pointer;
                font-weight: bold;
                font-family: 'Courier New', monospace;
                margin: 5px;
                transition: all 0.3s;
            }
            .btn:hover {
                background: #00aa00;
                box-shadow: 0 0 15px #00ff00;
                transform: translateY(-2px);
            }
            
            /* Chart Container */
            .chart-container {
                background: #000;
                padding: 20px;
                border-radius: 10px;
                border: 1px solid #003300;
            }
            
            /* Admin Files */
            .file-list {
                max-height: 300px;
                overflow-y: auto;
            }
            .file-item {
                padding: 8px;
                border-bottom: 1px solid #003300;
                font-size: 0.85em;
            }
            .file-status-active { color: #00ff00; }
            .file-status-empty { color: #ff0000; }
            .file-status-outdated { color: #ffaa00; }
            
            /* Loading */
            .loading {
                text-align: center;
                color: #00aa00;
                padding: 20px;
            }
            
            /* Scrollbar */
            ::-webkit-scrollbar { width: 8px; }
            ::-webkit-scrollbar-track { background: #0a0a0a; }
            ::-webkit-scrollbar-thumb {
                background: #00ff00;
                border-radius: 4px;
            }
            
            /* Responsive */
            @media (max-width: 1400px) {
                .dashboard-grid { grid-template-columns: repeat(2, 1fr); }
            }
            @media (max-width: 900px) {
                .dashboard-grid { grid-template-columns: 1fr; }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🧠 ZombieCoder Advanced Dashboard</h1>
            <p class="subtitle">Real-Time System Monitoring | Smart Routing | AI Chat | Admin Audit</p>
            
            <div style="text-align: center; margin-bottom: 20px;">
                <button class="btn" onclick="refreshAll()">🔄 Refresh Now</button>
                <button class="btn" onclick="exportData()">📦 Export JSON</button>
                <button class="btn" onclick="toggleAutoRefresh()">⏸️ <span id="auto-status">Auto ON</span></button>
            </div>
            
            <div class="dashboard-grid">
                <!-- System Metrics -->
                <div class="card">
                    <h2>⚙️ System Metrics</h2>
                    <div class="stat-row">
                        <span class="stat-label">CPU Usage:</span>
                        <span class="stat-value" id="cpu">--</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Memory Usage:</span>
                        <span class="stat-value" id="memory">--</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Memory Used:</span>
                        <span class="stat-value" id="memory-used">--</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Last Update:</span>
                        <span class="stat-value" id="timestamp">--</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Response Time:</span>
                        <span class="stat-value" id="response-time">--</span>
                    </div>
                </div>
                
                <!-- Smart Routing -->
                <div class="card">
                    <h2>🧩 Smart Routing</h2>
                    <div class="stat-row">
                        <span class="stat-label">Total Routes:</span>
                        <span class="stat-value" id="total-routes">--</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Success Rate:</span>
                        <span class="stat-value" id="success-rate">--</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Active Agents:</span>
                        <span class="stat-value" id="active-agents">--</span>
                    </div>
                    <div class="chart-container" style="margin-top: 20px; height: 200px;">
                        <canvas id="routingChart"></canvas>
                    </div>
                </div>
                
                <!-- Admin Audit -->
                <div class="card">
                    <h2>📁 Admin Audit</h2>
                    <div class="stat-row">
                        <span class="stat-label">Total Files:</span>
                        <span class="stat-value" id="admin-total">--</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Active Files:</span>
                        <span class="stat-value file-status-active" id="admin-active">--</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Empty Files:</span>
                        <span class="stat-value file-status-empty" id="admin-empty">--</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Outdated Files:</span>
                        <span class="stat-value file-status-outdated" id="admin-outdated">--</span>
                    </div>
                    <button class="btn" style="width: 100%; margin-top: 10px;" onclick="showAdminDetails()">
                        View Details
                    </button>
                </div>
            </div>
            
            <!-- Services Table -->
            <div class="card" style="margin-bottom: 20px;">
                <h2>🔧 Services & Agents Status</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Service</th>
                            <th>Type</th>
                            <th>Status</th>
                            <th>Model</th>
                            <th>Latency</th>
                            <th>Memory Hit</th>
                            <th>Routes</th>
                            <th>Load</th>
                            <th>Success</th>
                            <th>Last Task</th>
                        </tr>
                    </thead>
                    <tbody id="services-table">
                        <tr><td colspan="10" class="loading">Loading services...</td></tr>
                    </tbody>
                </table>
            </div>
            
            <!-- Memory & Load Chart -->
            <div class="card" style="margin-bottom: 20px;">
                <h2>📊 Agent Performance Chart</h2>
                <div class="chart-container">
                    <canvas id="performanceChart"></canvas>
                </div>
            </div>
            
            <!-- AI Chat Box -->
            <div class="card">
                <h2>💬 AI Chat (Live)</h2>
                <div class="chat-container">
                    <div id="chat-log">
                        <div class="chat-message chat-ai">
                            <strong>🧠 ZombieCoder:</strong> Hello! I'm connected to your local AI gateway. Ask me anything!
                        </div>
                    </div>
                    <div class="chat-input-area">
                        <input 
                            type="text" 
                            id="chat-input" 
                            placeholder="Type your message here..." 
                            onkeypress="if(event.key==='Enter') sendChat()"
                        />
                        <button id="chat-send" onclick="sendChat()">Send</button>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            let autoRefresh = true;
            let refreshInterval;
            let routingChart, performanceChart;
            
            // Initialize charts
            function initCharts() {
                // Routing Chart
                const routingCtx = document.getElementById('routingChart').getContext('2d');
                routingChart = new Chart(routingCtx, {
                    type: 'doughnut',
                    data: {
                        labels: ['Success', 'Failed'],
                        datasets: [{
                            data: [0, 0],
                            backgroundColor: ['#00ff00', '#ff0000']
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { labels: { color: '#00ff00' } }
                        }
                    }
                });
                
                // Performance Chart
                const perfCtx = document.getElementById('performanceChart').getContext('2d');
                performanceChart = new Chart(perfCtx, {
                    type: 'bar',
                    data: {
                        labels: [],
                        datasets: [
                            {
                                label: 'Memory Hits',
                                data: [],
                                backgroundColor: '#00ff00',
                                yAxisID: 'y'
                            },
                            {
                                label: 'Latency (ms)',
                                data: [],
                                backgroundColor: '#00aaff',
                                yAxisID: 'y1'
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { labels: { color: '#00ff00' } }
                        },
                        scales: {
                            y: {
                                type: 'linear',
                                position: 'left',
                                ticks: { color: '#00ff00' },
                                grid: { color: '#003300' }
                            },
                            y1: {
                                type: 'linear',
                                position: 'right',
                                ticks: { color: '#00aaff' },
                                grid: { display: false }
                            },
                            x: {
                                ticks: { color: '#00ff00' },
                                grid: { color: '#003300' }
                            }
                        }
                    }
                });
            }
            
            // Update dashboard
            async function updateDashboard() {
                try {
                    const res = await fetch('/monitor/data');
                    const data = await res.json();
                    
                    // System metrics
                    document.getElementById('cpu').textContent = data.cpu_percent + '%';
                    document.getElementById('memory').textContent = data.memory_percent + '%';
                    document.getElementById('memory-used').textContent = 
                        data.memory_used_gb + ' / ' + data.memory_total_gb + ' GB';
                    document.getElementById('timestamp').textContent = data.timestamp;
                    document.getElementById('response-time').textContent = data.response_time_ms + ' ms';
                    
                    // Smart routing
                    document.getElementById('total-routes').textContent = data.smart_routing.total_routes;
                    document.getElementById('success-rate').textContent = data.smart_routing.avg_success_rate + '%';
                    document.getElementById('active-agents').textContent = data.smart_routing.active_agents;
                    
                    // Update routing chart
                    const successRate = data.smart_routing.avg_success_rate;
                    routingChart.data.datasets[0].data = [successRate, 100 - successRate];
                    routingChart.update();
                    
                    // Services table
                    const tbody = document.getElementById('services-table');
                    tbody.innerHTML = data.services.map(s => {
                        const statusClass = s.status === 'down' ? 'status-down' : 'status-up';
                        const statusIcon = s.status === 'down' ? '🔴' : '🟢';
                        return `<tr>
                            <td><strong>${s.name}</strong></td>
                            <td>${s.type}</td>
                            <td class="${statusClass}">${statusIcon} ${s.status}</td>
                            <td>${s.model}</td>
                            <td>${s.latency_ms !== null ? s.latency_ms + ' ms' : '-'}</td>
                            <td>${s.memory_hit}</td>
                            <td>${s.routing_count}</td>
                            <td>${s.load_percent}%</td>
                            <td>${s.success_rate}%</td>
                            <td><small>${s.last_task}</small></td>
                        </tr>`;
                    }).join('');
                    
                    // Update performance chart
                    const agents = data.services.filter(s => s.type === 'agent' && s.status !== 'down');
                    performanceChart.data.labels = agents.map(a => a.name);
                    performanceChart.data.datasets[0].data = agents.map(a => a.memory_hit);
                    performanceChart.data.datasets[1].data = agents.map(a => a.latency_ms || 0);
                    performanceChart.update();
                    
                } catch (error) {
                    console.error('Error updating dashboard:', error);
                }
            }
            
            // Update admin audit
            async function updateAdminAudit() {
                try {
                    const res = await fetch('/monitor/admin-report');
                    const data = await res.json();
                    
                    if (data.error) {
                        document.getElementById('admin-total').textContent = 'N/A';
                        return;
                    }
                    
                    document.getElementById('admin-total').textContent = data.total_files;
                    document.getElementById('admin-active').textContent = data.active_files;
                    document.getElementById('admin-empty').textContent = data.empty_files;
                    document.getElementById('admin-outdated').textContent = data.outdated_files;
                } catch (error) {
                    console.error('Error updating admin audit:', error);
                }
            }
            
            // Chat functionality
            async function sendChat() {
                const input = document.getElementById('chat-input');
                const message = input.value.trim();
                
                if (!message) return;
                
                // Add user message
                const log = document.getElementById('chat-log');
                log.innerHTML += `<div class="chat-message chat-user"><strong>You:</strong> ${message}</div>`;
                log.scrollTop = log.scrollHeight;
                input.value = '';
                
                // Send to AI
                try {
                    const btn = document.getElementById('chat-send');
                    btn.textContent = 'Thinking...';
                    btn.disabled = true;
                    
                    const res = await fetch('/monitor/chat', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({content: message})
                    });
                    
                    const data = await res.json();
                    
                    log.innerHTML += `<div class="chat-message chat-ai">
                        <strong>🧠 ZombieCoder (${data.model || 'N/A'}):</strong> ${data.reply}
                        <br><small style="color: #00aa00;">Latency: ${data.latency_ms || '-'} ms</small>
                    </div>`;
                    log.scrollTop = log.scrollHeight;
                    
                    btn.textContent = 'Send';
                    btn.disabled = false;
                } catch (error) {
                    log.innerHTML += `<div class="chat-message chat-ai" style="color: #ff0000;">
                        <strong>Error:</strong> ${error.message}
                    </div>`;
                    log.scrollTop = log.scrollHeight;
                    
                    document.getElementById('chat-send').textContent = 'Send';
                    document.getElementById('chat-send').disabled = false;
                }
            }
            
            // Export data
            async function exportData() {
                window.location.href = '/monitor/export';
            }
            
            // Show admin details
            async function showAdminDetails() {
                try {
                    const res = await fetch('/monitor/admin-report');
                    const data = await res.json();
                    
                    if (data.error) {
                        alert('Admin folder not found');
                        return;
                    }
                    
                    let html = '<h3>Recent Files:</h3><div class="file-list">';
                    data.files.slice(0, 20).forEach(f => {
                        const statusClass = 'file-status-' + f.status;
                        html += `<div class="file-item">
                            <span class="${statusClass}">●</span> ${f.name} 
                            <small>(${f.size_human}, ${f.days_ago} days ago)</small>
                        </div>`;
                    });
                    html += '</div>';
                    
                    const div = document.createElement('div');
                    div.innerHTML = html;
                    div.style.cssText = 'position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);background:#0a0a0a;border:2px solid #00ff00;padding:30px;border-radius:10px;max-width:80%;max-height:80%;overflow:auto;z-index:1000;';
                    
                    const overlay = document.createElement('div');
                    overlay.style.cssText = 'position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.8);z-index:999;';
                    overlay.onclick = () => {
                        document.body.removeChild(div);
                        document.body.removeChild(overlay);
                    };
                    
                    document.body.appendChild(overlay);
                    document.body.appendChild(div);
                } catch (error) {
                    alert('Error loading admin details: ' + error.message);
                }
            }
            
            // Toggle auto-refresh
            function toggleAutoRefresh() {
                autoRefresh = !autoRefresh;
                document.getElementById('auto-status').textContent = autoRefresh ? 'Auto ON' : 'Auto OFF';
                
                if (autoRefresh) {
                    startAutoRefresh();
                } else {
                    clearInterval(refreshInterval);
                }
            }
            
            // Refresh all
            function refreshAll() {
                updateDashboard();
                updateAdminAudit();
            }
            
            // Start auto-refresh
            function startAutoRefresh() {
                refreshInterval = setInterval(refreshAll, 2000);
            }
            
            // Initialize on load
            window.onload = () => {
                initCharts();
                refreshAll();
                startAutoRefresh();
            };
        </script>
    </body>
    </html>
    """

@app.get("/")
def root():
    return {
        "message": "ZombieCoder Advanced Monitor API",
        "version": "2.0",
        "endpoints": {
            "dashboard": "/monitor",
            "data": "/monitor/data",
            "admin_report": "/monitor/admin-report",
            "chat": "/monitor/chat (POST)",
            "export": "/monitor/export"
        }
    }

if __name__ == "__main__":
    import uvicorn
    print("🧠 Starting ZombieCoder Advanced Dashboard...")
    print("📊 Dashboard: http://127.0.0.1:8200/monitor")
    print("📡 API: http://127.0.0.1:8200/monitor/data")
    uvicorn.run(app, host="127.0.0.1", port=8200, log_level="info")

