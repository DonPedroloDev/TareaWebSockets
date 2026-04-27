from flask import Flask, request, jsonify
from flask_socketio import SocketIO

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IoT Dashboard</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.7.4/socket.io.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg:        #080c14;
            --surface:   #0d1520;
            --border:    #1a2a3a;
            --cyan:      #00e5ff;
            --green:     #00ff88;
            --yellow:    #ffd600;
            --red:       #ff3b5c;
            --dim:       #4a6a8a;
            --text:      #cce8ff;
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            background: var(--bg);
            color: var(--text);
            font-family: 'Share Tech Mono', monospace;
            min-height: 100vh;
            padding: 24px;
            background-image:
                radial-gradient(ellipse 80% 50% at 50% -20%, rgba(0,229,255,0.08) 0%, transparent 70%);
        }

        /* ── Header ── */
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 28px;
            padding-bottom: 16px;
            border-bottom: 1px solid var(--border);
        }

        header h1 {
            font-family: 'Orbitron', sans-serif;
            font-size: 1.4rem;
            font-weight: 900;
            letter-spacing: 4px;
            color: var(--cyan);
            text-shadow: 0 0 20px rgba(0,229,255,0.5);
        }

        .header-right { display: flex; align-items: center; gap: 20px; }

        #msg-counter {
            font-size: 0.75rem;
            color: var(--dim);
        }
        #msg-counter span { color: var(--cyan); }

        /* ── Status badge ── */
        #status {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.72rem;
            letter-spacing: 2px;
            text-transform: uppercase;
        }
        .dot {
            width: 8px; height: 8px;
            border-radius: 50%;
            background: var(--dim);
            transition: background 0.3s, box-shadow 0.3s;
        }
        .dot.online  { background: var(--green); box-shadow: 0 0 10px var(--green); }
        .dot.offline { background: var(--red);   box-shadow: 0 0 10px var(--red);   }
        #status-text { color: var(--dim); }
        #status-text.online  { color: var(--green); }
        #status-text.offline { color: var(--red);   }

        /* ── Server grid ── */
        #server-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }

        .server-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 20px;
            position: relative;
            overflow: hidden;
            transition: border-color 0.3s;
        }
        .server-card::before {
            content: '';
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 2px;
            background: linear-gradient(90deg, transparent, var(--cyan), transparent);
            opacity: 0;
            transition: opacity 0.4s;
        }
        .server-card.active::before { opacity: 1; }
        .server-card.alert { border-color: var(--red); }

        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
        }
        .device-id {
            font-family: 'Orbitron', sans-serif;
            font-size: 0.9rem;
            font-weight: 700;
            color: var(--cyan);
        }
        .card-time { font-size: 0.7rem; color: var(--dim); }

        .metrics { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }

        .metric { }
        .metric-label {
            font-size: 0.65rem;
            color: var(--dim);
            text-transform: uppercase;
            letter-spacing: 2px;
            margin-bottom: 4px;
        }
        .metric-value {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--text);
            transition: color 0.3s;
        }
        .metric-value.hot   { color: var(--red);    text-shadow: 0 0 12px var(--red); }
        .metric-value.warm  { color: var(--yellow);  text-shadow: 0 0 12px var(--yellow); }
        .metric-value.cool  { color: var(--green);   }
        .metric-unit { font-size: 0.75rem; color: var(--dim); margin-left: 2px; }

        /* ── Chart ── */
        .chart-container {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 24px;
        }
        .chart-title {
            font-family: 'Orbitron', sans-serif;
            font-size: 0.75rem;
            letter-spacing: 3px;
            color: var(--dim);
            margin-bottom: 14px;
        }
        canvas { max-height: 200px; }

        /* ── Log ── */
        .log-container {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 20px;
        }
        .log-title {
            font-family: 'Orbitron', sans-serif;
            font-size: 0.75rem;
            letter-spacing: 3px;
            color: var(--dim);
            margin-bottom: 14px;
        }
        #log-list {
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 6px;
            max-height: 200px;
            overflow-y: auto;
        }
        #log-list::-webkit-scrollbar { width: 4px; }
        #log-list::-webkit-scrollbar-track { background: transparent; }
        #log-list::-webkit-scrollbar-thumb { background: var(--border); border-radius: 2px; }

        .log-item {
            font-size: 0.72rem;
            color: var(--dim);
            padding: 6px 10px;
            background: rgba(0,229,255,0.03);
            border-left: 2px solid var(--border);
            border-radius: 0 4px 4px 0;
            animation: fadeIn 0.3s ease;
        }
        .log-item .log-device { color: var(--cyan); }
        .log-item .log-temp.hot  { color: var(--red); }
        .log-item .log-temp.warm { color: var(--yellow); }

        @keyframes fadeIn { from { opacity:0; transform: translateX(-6px); } to { opacity:1; transform:none; } }

        /* ── Waiting state ── */
        #waiting {
            text-align: center;
            padding: 60px 20px;
            color: var(--dim);
            font-size: 0.85rem;
            letter-spacing: 2px;
        }
        .blink { animation: blink 1.2s step-end infinite; }
        @keyframes blink { 50% { opacity: 0; } }
    </style>
</head>
<body>

<header>
    <h1>⬡ IOT DASHBOARD</h1>
    <div class="header-right">
        <div id="msg-counter">MENSAJES: <span id="count">0</span></div>
        <div id="status">
            <div class="dot offline" id="dot"></div>
            <span id="status-text" class="offline">DESCONECTADO</span>
        </div>
    </div>
</header>

<div id="server-grid">
    <div id="waiting"><span class="blink">▌</span> ESPERANDO DATOS DEL SENSOR...</div>
</div>

<div class="chart-container">
    <div class="chart-title">▸ TEMPERATURA EN TIEMPO REAL</div>
    <canvas id="tempChart"></canvas>
</div>

<div class="log-container">
    <div class="log-title">▸ LOG DE LECTURAS</div>
    <ul id="log-list"></ul>
</div>

<script>
    const socket = io();
    const servers = {};
    let msgCount = 0;

    // ── Chart setup ──
    const ctx = document.getElementById('tempChart').getContext('2d');
    const chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: []
        },
        options: {
            animation: false,
            responsive: true,
            plugins: { legend: { labels: { color: '#4a6a8a', font: { family: 'Share Tech Mono', size: 11 } } } },
            scales: {
                x: { ticks: { color: '#4a6a8a', font: { family: 'Share Tech Mono', size: 10 } }, grid: { color: '#1a2a3a' } },
                y: { ticks: { color: '#4a6a8a', font: { family: 'Share Tech Mono', size: 10 } }, grid: { color: '#1a2a3a' } }
            }
        }
    });

    const COLORS = ['#00e5ff', '#00ff88', '#ffd600', '#ff3b5c', '#bf00ff'];
    function getDataset(deviceId) {
        let ds = chart.data.datasets.find(d => d.label === deviceId);
        if (!ds) {
            const color = COLORS[chart.data.datasets.length % COLORS.length];
            ds = { label: deviceId, data: [], borderColor: color, backgroundColor: color + '18',
                   borderWidth: 2, pointRadius: 0, tension: 0.4, fill: true };
            chart.data.datasets.push(ds);
        }
        return ds;
    }

    // ── Connection status ──
    socket.on('connect', () => {
        document.getElementById('dot').className = 'dot online';
        const st = document.getElementById('status-text');
        st.textContent = 'CONECTADO';
        st.className = 'online';
    });
    socket.on('disconnect', () => {
        document.getElementById('dot').className = 'dot offline';
        const st = document.getElementById('status-text');
        st.textContent = 'DESCONECTADO';
        st.className = 'offline';
    });

    // ── Sensor data ──
    socket.on('sensor_update', (data) => {
        msgCount++;
        document.getElementById('count').textContent = msgCount;

        // Remove waiting message
        const waiting = document.getElementById('waiting');
        if (waiting) waiting.remove();

        updateCard(data);
        updateChart(data);
        addLog(data);
    });

    function tempClass(t) {
        if (t >= 35) return 'hot';
        if (t >= 30) return 'warm';
        return 'cool';
    }

    function updateCard(data) {
        const grid = document.getElementById('server-grid');
        let card = document.getElementById('card-' + data.device_id);

        if (!card) {
            card = document.createElement('div');
            card.className = 'server-card';
            card.id = 'card-' + data.device_id;
            card.innerHTML = `
                <div class="card-header">
                    <span class="device-id">${data.device_id}</span>
                    <span class="card-time" id="time-${data.device_id}">--:--:--</span>
                </div>
                <div class="metrics">
                    <div class="metric">
                        <div class="metric-label">Temperatura</div>
                        <div class="metric-value" id="temp-${data.device_id}">--<span class="metric-unit">°C</span></div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Consumo</div>
                        <div class="metric-value" id="pow-${data.device_id}">--<span class="metric-unit">W</span></div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">CPU</div>
                        <div class="metric-value" id="cpu-${data.device_id}">--<span class="metric-unit">%</span></div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Fan RPM</div>
                        <div class="metric-value" id="fan-${data.device_id}">--<span class="metric-unit">rpm</span></div>
                    </div>
                </div>
            `;
            grid.appendChild(card);
        }

        const tc = tempClass(data.temperature_c);
        card.className = 'server-card active' + (tc === 'hot' ? ' alert' : '');
        setTimeout(() => card.classList.remove('active'), 600);

        document.getElementById('time-' + data.device_id).textContent = data.timestamp;

        const tempEl = document.getElementById('temp-' + data.device_id);
        tempEl.innerHTML = `${data.temperature_c.toFixed(1)}<span class="metric-unit">°C</span>`;
        tempEl.className = 'metric-value ' + tc;

        document.getElementById('pow-' + data.device_id).innerHTML =
            `${data.power_w.toFixed(1)}<span class="metric-unit">W</span>`;
        document.getElementById('cpu-' + data.device_id).innerHTML =
            `${data.cpu_percent.toFixed(1)}<span class="metric-unit">%</span>`;
        document.getElementById('fan-' + data.device_id).innerHTML =
            `${data.fan_rpm}<span class="metric-unit">rpm</span>`;
    }

    function updateChart(data) {
        // Shared X labels (use last timestamp)
        if (!chart.data.labels.includes(data.timestamp)) {
            chart.data.labels.push(data.timestamp);
            if (chart.data.labels.length > 30) chart.data.labels.shift();
        }

        const ds = getDataset(data.device_id);
        ds.data.push(data.temperature_c);
        if (ds.data.length > 30) ds.data.shift();

        chart.update();
    }

    function addLog(data) {
        const list = document.getElementById('log-list');
        const tc = tempClass(data.temperature_c);
        const li = document.createElement('li');
        li.className = 'log-item';
        li.innerHTML = `[${data.timestamp}] <span class="log-device">${data.device_id}</span>` +
            ` — temp: <span class="log-temp ${tc}">${data.temperature_c.toFixed(1)}°C</span>` +
            ` cpu: ${data.cpu_percent.toFixed(1)}%` +
            ` fan: ${data.fan_rpm}rpm` +
            ` power: ${data.power_w.toFixed(1)}W`;
        list.prepend(li);
        // Keep only last 10
        while (list.children.length > 10) list.removeChild(list.lastChild);
    }
</script>
</body>
</html>"""


# ── Ejercicio 1: endpoint POST ──
@app.route('/api/sensor', methods=['POST'])
def sensor_data():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON recibido'}), 400

    print(f"[{data.get('timestamp','?')}] {data.get('device_id','?')} | "
          f"Temp: {data.get('temperature_c')}°C  CPU: {data.get('cpu_percent')}%  "
          f"Fan: {data.get('fan_rpm')}rpm  Power: {data.get('power_w')}W")

    socketio.emit('sensor_update', data)
    return jsonify({'status': 'ok'}), 200


# ── Ejercicio 2: ruta GET / ──
@app.route('/')
def index():
    return DASHBOARD_HTML


if __name__ == '__main__':
    print("🚀 Servidor IoT corriendo en http://localhost:5001")
    socketio.run(app, port=5001, debug=True)
