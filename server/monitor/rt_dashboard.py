# /server/monitor/rt_dashboard.py
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
import httpx
import asyncio
import psutil
import time

app = FastAPI(title="ZombieCoder Real-Time Monitor")

SERVICES = {
    "gateway": 8001,
    "orchestrator": 8100,
    "bengali_nlp": 8002,
    "code_generation": 8003,
    "code_review": 8004,
    "documentation": 8005,
    "testing": 8006,
    "deployment": 8007,
}

async def get_health(service, port):
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            resp = await client.get(f"http://127.0.0.1:{port}/health")
            data = resp.json()
            return {
                "name": service,
                "status": data.get("status", "unknown"),
                "timestamp": data.get("timestamp"),
                "latency_ms": round(resp.elapsed.total_seconds() * 1000, 2),
                "model": data.get("model", "N/A")
            }
    except Exception:
        return {"name": service, "status": "down", "latency_ms": None, "model": "N/A"}

@app.get("/monitor/data")
async def monitor_data():
    start = time.time()
    results = await asyncio.gather(*[
        get_health(s, p) for s, p in SERVICES.items()
    ])
    sys = psutil.virtual_memory()
    cpu = psutil.cpu_percent()
    duration = round((time.time() - start) * 1000, 2)
    return JSONResponse({
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "cpu_percent": cpu,
        "memory_percent": sys.percent,
        "services": results,
        "response_time_ms": duration
    })

@app.get("/monitor", response_class=HTMLResponse)
def monitor_ui():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>ZombieCoder Live Monitor</title>
        <style>
            body {
                font-family: 'Courier New', monospace;
                background: #1a1a1a;
                color: #00ff00;
                padding: 20px;
                margin: 0;
            }
            h2 {
                color: #00ff00;
                text-shadow: 0 0 10px #00ff00;
            }
            .stats {
                background: #2a2a2a;
                padding: 15px;
                border-radius: 5px;
                margin: 20px 0;
                border: 1px solid #00ff00;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                background: #2a2a2a;
                margin: 20px 0;
            }
            th, td {
                padding: 12px;
                text-align: left;
                border: 1px solid #00ff00;
            }
            th {
                background: #003300;
                color: #00ff00;
                font-weight: bold;
            }
            .status-up { color: #00ff00; }
            .status-down { color: #ff0000; }
            .footer {
                margin-top: 20px;
                font-size: 12px;
                color: #666;
            }
        </style>
        <script>
        async function update() {
            try {
                const res = await fetch('/monitor/data');
                const data = await res.json();
                document.getElementById('cpu').innerText = data.cpu_percent.toFixed(1) + '%';
                document.getElementById('mem').innerText = data.memory_percent.toFixed(1) + '%';
                document.getElementById('timestamp').innerText = data.timestamp;
                document.getElementById('response_time').innerText = data.response_time_ms + ' ms';
                
                const list = data.services.map(s => {
                    const statusClass = s.status === 'down' ? 'status-down' : 'status-up';
                    const statusIcon = s.status === 'down' ? '🔴' : '🟢';
                    return `<tr>
                        <td>${s.name}</td>
                        <td class="${statusClass}">${statusIcon} ${s.status}</td>
                        <td>${s.latency_ms !== null ? s.latency_ms + ' ms' : '-'}</td>
                        <td>${s.model}</td>
                    </tr>`;
                }).join('');
                document.getElementById('services').innerHTML = list;
            } catch (error) {
                console.error('Error fetching data:', error);
            }
        }
        setInterval(update, 2000);
        window.onload = update;
        </script>
    </head>
    <body>
        <h2>🧠 ZombieCoder Real-Time Server Dashboard</h2>
        
        <div class="stats">
            <p><strong>System Resources:</strong></p>
            <p>CPU Usage: <span id='cpu'>--</span> | Memory Usage: <span id='mem'>--</span></p>
            <p>Dashboard Response Time: <span id='response_time'>--</span></p>
            <p>Last Updated: <span id='timestamp'>--</span></p>
        </div>
        
        <table>
            <thead>
                <tr>
                    <th>Service Name</th>
                    <th>Status</th>
                    <th>Latency</th>
                    <th>Model/Provider</th>
                </tr>
            </thead>
            <tbody id='services'>
                <tr><td colspan="4">Loading...</td></tr>
            </tbody>
        </table>
        
        <div class="footer">
            <p>⚡ Auto-refresh every 2 seconds | Real server data only | No hallucinations</p>
            <p>🔧 ZombieCoder System Monitor v1.0</p>
        </div>
    </body>
    </html>
    """

@app.get("/")
def root():
    return {"message": "ZombieCoder Monitor API", "endpoints": ["/monitor", "/monitor/data"]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8200, log_level="info")

