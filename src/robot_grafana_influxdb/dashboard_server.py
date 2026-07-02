#!/usr/bin/env python3
"""
dashboard_server.py — CORRIGÉ
Fix: ModuleNotFoundError: No module named 'dashboard_bridge'
Solution: dashboard_bridge intégré directement ici (pas import séparé)
"""
import json, threading, time, sqlite3, os
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32, Bool
from nav_msgs.msg import Odometry
from flask import Flask, render_template_string, jsonify, request
from flask_socketio import SocketIO

DB = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')

app      = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins='*',
                    async_mode='threading')

# ── HTML Dashboard ───────────────────────────────────────────
HTML = '''<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Leoni Robot — Dashboard</title>
<script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4/dist/chart.umd.min.js"></script>
<style>
:root{--bg:#0a0e17;--card:#111827;--border:#1e3a5f;
  --cyan:#00d4ff;--green:#00ff88;--yellow:#ffd700;
  --red:#ff4757;--orange:#ff6b35;--text:#c8d6e5;--dim:#4a5568}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);
  font-family:'Segoe UI',sans-serif;min-height:100vh}
.header{display:flex;align-items:center;justify-content:space-between;
  padding:14px 24px;background:var(--card);
  border-bottom:1px solid var(--border)}
.header h1{font-size:20px;font-weight:700;color:var(--cyan);
  letter-spacing:2px;text-transform:uppercase}
.live{display:flex;align-items:center;gap:6px;font-size:13px}
.dot{width:8px;height:8px;border-radius:50%;background:var(--green);
  animation:pulse 1.5s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
.grid{display:grid;grid-template-columns:2fr 1fr;gap:14px;
  padding:14px;max-width:1600px;margin:0 auto}
.col{display:flex;flex-direction:column;gap:14px}
.card{background:var(--card);border:1px solid var(--border);
  border-radius:8px;padding:14px;position:relative;overflow:hidden}
.card::before{content:'';position:absolute;top:0;left:0;right:0;
  height:2px;background:linear-gradient(90deg,var(--cyan),var(--green))}
.card-title{font-size:11px;font-weight:600;color:var(--dim);
  letter-spacing:2px;text-transform:uppercase;margin-bottom:12px}
#mapCanvas{width:100%;height:400px;background:#060a12;
  border:1px solid var(--border);border-radius:4px;display:block}
.kpis{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.kpi{background:#0d1520;border:1px solid var(--border);
  border-radius:6px;padding:12px;text-align:center}
.kpi-v{font-size:26px;font-weight:700;font-family:monospace;
  line-height:1;margin-bottom:3px}
.kpi-l{font-size:10px;color:var(--dim);letter-spacing:1px;
  text-transform:uppercase}
.bat-bar{height:18px;background:#0d1520;border:1px solid var(--border);
  border-radius:4px;overflow:hidden;position:relative;margin:6px 0}
.bat-fill{height:100%;border-radius:3px;transition:width .5s,background .5s}
.bat-txt{position:absolute;inset:0;display:flex;align-items:center;
  justify-content:center;font-family:monospace;font-size:12px}
.badge{display:inline-block;padding:5px 14px;border-radius:20px;
  font-size:12px;font-weight:600;letter-spacing:1px;
  text-transform:uppercase;font-family:monospace}
.alerts{max-height:200px;overflow-y:auto}
.al{display:flex;gap:8px;padding:5px 0;
  border-bottom:1px solid #1a2535;font-size:12px}
.al-time{color:var(--dim);font-size:10px;flex-shrink:0}
table{width:100%;border-collapse:collapse;font-size:12px}
th{text-align:left;color:var(--dim);font-size:10px;
  letter-spacing:1px;text-transform:uppercase;padding:4px 6px;
  border-bottom:1px solid var(--border)}
td{padding:5px 6px;border-bottom:1px solid #1a2535;font-family:monospace}
.ind{display:flex;align-items:center;gap:6px;font-size:12px}
.ind-d{width:9px;height:9px;border-radius:50%;background:var(--dim);
  transition:background .3s}
.ind-d.on{background:var(--green);box-shadow:0 0 6px var(--green)}
.ind-d.alert{background:var(--red);box-shadow:0 0 6px var(--red);
  animation:pulse .5s infinite}
.tabs{display:flex;gap:4px;margin-bottom:12px}
.tab{padding:6px 12px;border-radius:4px;cursor:pointer;font-size:12px;
  border:1px solid var(--border);color:var(--dim);background:#0d1520}
.tab.active{background:var(--cyan);color:#000;border-color:var(--cyan)}
.tab-content{display:none}.tab-content.active{display:block}
</style>
</head>
<body>
<div class="header">
  <h1>🤖 Leoni Robot — Industry 4.0</h1>
  <div style="display:flex;gap:20px;align-items:center">
    <div class="live"><div class="dot"></div>LIVE</div>
    <span id="ts" style="font-family:monospace;font-size:12px;color:var(--dim)">--:--:--</span>
    <a href="http://localhost:3000" target="_blank"
       style="color:var(--cyan);font-size:12px;text-decoration:none">
      📊 Grafana</a>
  </div>
</div>

<div class="grid">
 <div class="col">

  <!-- Tabs -->
  <div class="card">
   <div class="tabs">
    <div class="tab active" onclick="showTab('map')">📍 Carte</div>
    <div class="tab" onclick="showTab('bat')">🔋 Batterie</div>
    <div class="tab" onclick="showTab('waste')">🗑️ Déchets</div>
   </div>
   <div id="tab-map" class="tab-content active">
    <canvas id="mapCanvas"></canvas>
   </div>
   <div id="tab-bat" class="tab-content">
    <canvas id="batChart" height="200"></canvas>
   </div>
   <div id="tab-waste" class="tab-content">
    <table>
     <thead><tr>
      <th>Heure</th><th>Objet</th><th>Matériau</th>
      <th>Conf.</th><th>Alerte</th>
     </tr></thead>
     <tbody id="waste_tb">
      <tr><td colspan="5" style="color:var(--dim);padding:10px">
       En attente...</td></tr>
     </tbody>
    </table>
   </div>
  </div>

 </div>
 <div class="col">

  <!-- KPIs -->
  <div class="card">
   <div class="card-title">📊 KPIs Temps Réel</div>
   <div class="kpis">
    <div class="kpi">
     <div class="kpi-v" id="k_bat" style="color:var(--green)">100%</div>
     <div class="kpi-l">Batterie</div>
    </div>
    <div class="kpi">
     <div class="kpi-v" id="k_cov" style="color:var(--cyan)">0%</div>
     <div class="kpi-l">Couverture</div>
    </div>
    <div class="kpi">
     <div class="kpi-v" id="k_dist" style="color:var(--yellow)">0m</div>
     <div class="kpi-l">Distance</div>
    </div>
    <div class="kpi">
     <div class="kpi-v" id="k_waste" style="color:var(--red)">0</div>
     <div class="kpi-l">Déchets</div>
    </div>
    <div class="kpi">
     <div class="kpi-v" id="k_health" style="color:var(--green)">100%</div>
     <div class="kpi-l">Santé</div>
    </div>
    <div class="kpi">
     <div class="kpi-v" id="k_area" style="color:var(--orange)">0m²</div>
     <div class="kpi-l">Surface</div>
    </div>
   </div>
  </div>

  <!-- Mission -->
  <div class="card">
   <div class="card-title">🎯 Mission</div>
   <div style="margin-bottom:10px">
    <span class="badge" id="mission_badge"
     style="background:#1a2535;color:var(--dim)">IDLE</span>
   </div>
   <div class="bat-bar">
    <div class="bat-fill" id="bat_fill"
     style="width:100%;background:var(--green)"></div>
    <div class="bat-txt" id="bat_txt">100%</div>
   </div>
   <div style="display:flex;gap:14px;margin-top:10px;flex-wrap:wrap">
    <div class="ind">
     <div class="ind-d" id="spray_d"></div><span>Spray</span>
    </div>
    <div class="ind">
     <div class="ind-d" id="human_d"></div><span>Humain</span>
    </div>
   </div>
   <div style="margin-top:8px;font-family:monospace;font-size:11px;color:var(--dim)">
    X=<span id="px">0.00</span> Y=<span id="py">0.00</span>
    V=<span id="spd">0.00</span>m/s
   </div>
  </div>

  <!-- Alertes -->
  <div class="card">
   <div class="card-title">🚨 Alertes</div>
   <div class="alerts" id="al_feed">
    <div class="al"><div>
     <div class="al-time">Système</div>
     <div>Dashboard démarré ✅</div>
    </div></div>
   </div>
  </div>

  <!-- Maintenance -->
  <div class="card">
   <div class="card-title">🔧 Maintenance IA</div>
   <div style="display:flex;align-items:center;gap:12px">
    <div id="anom_v"
     style="font-family:monospace;font-size:34px;font-weight:700;color:var(--green)">
     0.00</div>
    <div>
     <div id="anom_s" style="font-size:13px;color:var(--green)">✅ NORMAL</div>
     <div id="anom_r" style="font-size:11px;color:var(--dim);margin-top:3px">
      Système sain</div>
    </div>
   </div>
  </div>

 </div>
</div>

<script>
const socket = io();
let wasteCount = 0;

function showTab(name) {
  document.querySelectorAll('.tab-content').forEach(t=>t.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));
  document.getElementById('tab-'+name).classList.add('active');
  event.target.classList.add('active');
}

// ── Carte ─────────────────────────────────────────────────
const canvas = document.getElementById('mapCanvas');
const ctx = canvas.getContext('2d');
function resize(){canvas.width=canvas.offsetWidth;canvas.height=canvas.offsetHeight}
resize(); window.addEventListener('resize',resize);
const FW=40,FH=30;
function w2c(wx,wy){
  const m=30,s=Math.min((canvas.width-2*m)/FW,(canvas.height-2*m)/FH);
  return{cx:m+wx*s,cy:canvas.height-m-wy*s};
}
function drawMap(s){
  const W=canvas.width,H=canvas.height;
  ctx.clearRect(0,0,W,H);
  ctx.fillStyle='#060a12';ctx.fillRect(0,0,W,H);
  const m=30,sc=Math.min((W-2*m)/FW,(H-2*m)/FH);
  ctx.strokeStyle='#0d1a2e';ctx.lineWidth=1;
  for(let x=0;x<=FW;x+=5){ctx.beginPath();ctx.moveTo(m+x*sc,m);ctx.lineTo(m+x*sc,H-m);ctx.stroke()}
  const tl=w2c(0,FH),br=w2c(FW,0);
  ctx.strokeStyle='#1e3a5f';ctx.lineWidth=2;
  ctx.strokeRect(tl.cx,tl.cy,br.cx-tl.cx,br.cy-tl.cy);
  [[10,8],[18,8],[26,8],[10,16],[18,16],[26,16],[10,24],[18,24],[26,24]].forEach(([mx,my])=>{
    const{cx,cy}=w2c(mx,my),sz=2.2*sc;
    ctx.fillStyle='rgba(133,112,0,.35)';ctx.strokeStyle='#856e00';ctx.lineWidth=1;
    ctx.fillRect(cx-sz/2,cy-sz/2,sz,sz);ctx.strokeRect(cx-sz/2,cy-sz/2,sz,sz);
  });
  const dk=w2c(1.5,1.5);
  ctx.fillStyle='rgba(0,200,80,.25)';ctx.strokeStyle='#00c850';ctx.lineWidth=2;
  ctx.beginPath();ctx.arc(dk.cx,dk.cy,10,0,Math.PI*2);ctx.fill();ctx.stroke();
  if(s.path&&s.path.length>1){
    ctx.strokeStyle='rgba(0,212,255,.35)';ctx.lineWidth=1.5;ctx.beginPath();
    s.path.forEach((p,i)=>{const{cx,cy}=w2c(p.x,p.y);i===0?ctx.moveTo(cx,cy):ctx.lineTo(cx,cy)});
    ctx.stroke();
  }
  const rp=w2c(s.x,s.y);
  ctx.fillStyle='#ff4757';ctx.strokeStyle='#fff';ctx.lineWidth=2;
  ctx.beginPath();ctx.arc(rp.cx,rp.cy,9,0,Math.PI*2);ctx.fill();ctx.stroke();
  ctx.strokeStyle='#fff';ctx.lineWidth=2;ctx.beginPath();
  ctx.moveTo(rp.cx,rp.cy);
  ctx.lineTo(rp.cx+18*Math.cos(s.theta||0),rp.cy-18*Math.sin(s.theta||0));
  ctx.stroke();
  ctx.fillStyle='#00d4ff';ctx.font='11px monospace';
  ctx.fillText(`(${s.x.toFixed(1)},${s.y.toFixed(1)})`,rp.cx+12,rp.cy-12);
}

// ── Batterie chart ────────────────────────────────────────
const batCtx=document.getElementById('batChart').getContext('2d');
const batData={labels:[],datasets:[{label:'Batterie %',data:[],
  borderColor:'#00ff88',backgroundColor:'rgba(0,255,136,.08)',
  borderWidth:2,tension:.4,fill:true,pointRadius:0}]};
const batChart=new Chart(batCtx,{type:'line',data:batData,
  options:{responsive:true,animation:false,
    scales:{x:{display:false},
      y:{min:0,max:100,grid:{color:'#1a2535'},ticks:{color:'#4a5568',font:{size:10}}}},
    plugins:{legend:{display:false}}}});

const MC={idle:'#1a2535',cleaning:'rgba(0,255,136,.15)',
  return_to_dock:'rgba(255,215,0,.15)',safe_stop:'rgba(255,71,87,.15)',
  charging:'rgba(0,212,255,.15)'};
const MT={idle:'var(--dim)',cleaning:'var(--green)',
  return_to_dock:'var(--yellow)',safe_stop:'var(--red)',charging:'var(--cyan)'};

socket.on('robot_state',s=>{
  drawMap(s);
  document.getElementById('k_bat').textContent=s.battery.toFixed(1)+'%';
  document.getElementById('k_bat').style.color=s.battery>40?'var(--green)':s.battery>20?'var(--yellow)':'var(--red)';
  document.getElementById('k_cov').textContent=(s.coverage_pct||0).toFixed(1)+'%';
  document.getElementById('k_dist').textContent=(s.distance_traveled||0).toFixed(1)+'m';
  document.getElementById('k_area').textContent=(s.cleaned_area||0).toFixed(1)+'m²';
  const b=s.battery;
  const f=document.getElementById('bat_fill');
  f.style.width=b+'%';
  f.style.background=b>40?'var(--green)':b>20?'var(--yellow)':'var(--red)';
  document.getElementById('bat_txt').textContent=b.toFixed(1)+'%';
  const m=s.mission;
  const badge=document.getElementById('mission_badge');
  badge.style.background=MC[m]||'#1a2535';
  badge.style.color=MT[m]||'var(--text)';
  badge.textContent=m.toUpperCase().replace(/_/g,' ');
  document.getElementById('spray_d').className='ind-d'+(s.spray_active?' on':'');
  document.getElementById('human_d').className='ind-d'+(s.human_nearby?' alert':' on');
  document.getElementById('spd').textContent=(s.speed||0).toFixed(2);
  document.getElementById('px').textContent=s.x.toFixed(2);
  document.getElementById('py').textContent=s.y.toFixed(2);
  const now=new Date().toLocaleTimeString('fr');
  batData.labels.push(now);batData.datasets[0].data.push(s.battery);
  if(batData.labels.length>60){batData.labels.shift();batData.datasets[0].data.shift()}
  batChart.update('none');
  document.getElementById('ts').textContent=new Date(s.timestamp*1000).toLocaleTimeString();
});

socket.on('waste_detection',w=>{
  wasteCount++;
  document.getElementById('k_waste').textContent=wasteCount;
  const tb=document.getElementById('waste_tb');
  if(tb.rows[0]&&tb.rows[0].cells.length===1)tb.deleteRow(0);
  const row=tb.insertRow(0);
  const al=w.is_alert;
  row.innerHTML=`<td>${new Date((w.timestamp||Date.now()/1000)*1000).toLocaleTimeString()}</td>
    <td style="color:var(--cyan)">${w.class||w.object_class||'?'}</td>
    <td>${w.material||'?'}</td>
    <td style="color:${(w.confidence||0)>.8?'var(--green)':'var(--yellow)'}">
      ${((w.confidence||0)*100).toFixed(0)}%</td>
    <td style="color:var(--red)">${al?'🚨':'—'}</td>`;
  while(tb.rows.length>10)tb.deleteRow(-1);
});

socket.on('alert',a=>{
  const feed=document.getElementById('al_feed');
  const icons={WASTE_ALERT:'🗑️',HUMAN_DETECTED:'👤',MAINTENANCE:'🔧',BATTERY_LOW:'🔋'};
  const cols={danger:'var(--red)',warning:'var(--yellow)',info:'var(--cyan)'};
  const div=document.createElement('div');div.className='al';
  div.innerHTML=`<span style="font-size:14px">${icons[a.type]||'⚠️'}</span>
    <div><div class="al-time">${new Date().toLocaleTimeString()}</div>
    <div style="color:${cols[a.severity]||'var(--orange)'}">${a.message||a.type}</div></div>`;
  feed.insertBefore(div,feed.firstChild);
  if(feed.children.length>15)feed.removeChild(feed.lastChild);
});

socket.on('anomaly_score',d=>{
  const sc=d.score||0;
  const el=document.getElementById('anom_v');
  el.textContent=sc.toFixed(3);
  el.style.color=sc>.7?'var(--red)':sc>.4?'var(--yellow)':'var(--green)';
  document.getElementById('anom_s').textContent=sc>.7?'⚠️ CRITIQUE':sc>.4?'⚡ ATTENTION':'✅ NORMAL';
});

socket.on('kpi_update',d=>{
  if(d.health_score!==undefined){
    const h=d.health_score;
    document.getElementById('k_health').textContent=h.toFixed(0)+'%';
    document.getElementById('k_health').style.color=h>70?'var(--green)':h>40?'var(--yellow)':'var(--red)';
  }
  if(d.recommendation)document.getElementById('anom_r').textContent=d.recommendation;
});
</script>
</body>
</html>'''


# ── Bridge ROS2 → SocketIO (intégré, pas d'import externe) ──
class DashboardNode(Node):

    def __init__(self):
        super().__init__('dashboard_node')

        self.create_subscription(
            String, '/digital_twin/state', self._state_cb, 10)
        self.create_subscription(
            String, '/waste_alert',         self._waste_alert_cb, 10)
        self.create_subscription(
            String, '/waste_detection',     self._waste_det_cb, 10)
        self.create_subscription(
            String, '/maintenance_alert',   self._maint_cb, 10)
        self.create_subscription(
            Bool,   '/human_detected',      self._human_cb, 10)
        self.create_subscription(
            String, '/analytics/kpi',       self._kpi_cb, 10)
        self.create_subscription(
            Float32,'/anomaly_score',       self._anomaly_cb, 10)
        self.create_subscription(
            Float32,'/battery_level',       self._battery_cb, 10)
        self.create_subscription(
            String, '/mission_state',       self._mission_cb, 10)

        self.get_logger().info(
            'Dashboard Node démarré → http://localhost:5000 ✅')

    def _emit(self, event, data):
        try:
            socketio.emit(event, data)
        except Exception:
            pass

    def _state_cb(self, msg):
        try:
            self._emit('robot_state', json.loads(msg.data))
        except Exception:
            pass

    def _waste_alert_cb(self, msg):
        try:
            d = json.loads(msg.data)
            self._emit('waste_detection', d)
            self._emit('alert', {
                'type': 'WASTE_ALERT',
                'message': f'⚠️ {d.get("class","?")} détecté!',
                'severity': 'warning'})
        except Exception:
            pass

    def _waste_det_cb(self, msg):
        try:
            self._emit('waste_detection', json.loads(msg.data))
        except Exception:
            pass

    def _maint_cb(self, msg):
        try:
            d = json.loads(msg.data)
            self._emit('maintenance_alert', d)
            self._emit('alert', {
                'type': 'MAINTENANCE',
                'message': f'🔧 {d.get("recommendation","")}',
                'severity': d.get('severity','warning').lower()})
        except Exception:
            pass

    def _human_cb(self, msg):
        if msg.data:
            self._emit('alert', {
                'type': 'HUMAN_DETECTED',
                'message': '👤 Humain détecté — robot arrêté!',
                'severity': 'danger'})

    def _kpi_cb(self, msg):
        try:
            self._emit('kpi_update', json.loads(msg.data))
        except Exception:
            pass

    def _anomaly_cb(self, msg):
        self._emit('anomaly_score', {
            'score': round(msg.data, 3),
            'ts':    time.time()})

    def _battery_cb(self, msg):
        if msg.data < 20:
            self._emit('alert', {
                'type': 'BATTERY_LOW',
                'message': f'🔋 Batterie faible: {msg.data:.0f}%',
                'severity': 'warning'})

    def _mission_cb(self, msg):
        self._emit('mission_state', {
            'state': msg.data, 'ts': time.time()})


# ── API REST ─────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template_string(HTML)


@app.route('/api/metrics')
def api_metrics():
    try:
        conn = sqlite3.connect(DB)
        cur  = conn.execute(
            "SELECT * FROM robot_metrics ORDER BY timestamp DESC LIMIT 1")
        cols = [d[0] for d in cur.description]
        row  = cur.fetchone()
        conn.close()
        return jsonify(dict(zip(cols, row)) if row else {})
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/api/waste')
def api_waste():
    try:
        conn = sqlite3.connect(DB)
        cur  = conn.execute(
            "SELECT * FROM waste_detections ORDER BY timestamp DESC LIMIT 50")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        conn.close()
        return jsonify([dict(zip(cols, r)) for r in rows])
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/api/kpi')
def api_kpi():
    try:
        conn = sqlite3.connect(DB)
        cur  = conn.execute(
            "SELECT * FROM kpi_daily ORDER BY date DESC LIMIT 30")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        conn.close()
        return jsonify([dict(zip(cols, r)) for r in rows])
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/api/alerts')
def api_alerts():
    try:
        conn = sqlite3.connect(DB)
        cur  = conn.execute("""
            SELECT * FROM safety_events
            WHERE resolved=0
            ORDER BY timestamp DESC LIMIT 20""")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        conn.close()
        return jsonify([dict(zip(cols, r)) for r in rows])
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/api/maintenance')
def api_maintenance():
    try:
        conn = sqlite3.connect(DB)
        cur  = conn.execute("""
            SELECT * FROM maintenance_predictions
            ORDER BY timestamp DESC LIMIT 20""")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        conn.close()
        return jsonify([dict(zip(cols, r)) for r in rows])
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/api/waste/summary')
def api_waste_summary():
    try:
        conn = sqlite3.connect(DB)
        by_class = conn.execute("""
            SELECT object_class, COUNT(*) as count
            FROM waste_detections
            GROUP BY object_class""").fetchall()
        by_mat = conn.execute("""
            SELECT material, COUNT(*) as count
            FROM waste_detections
            GROUP BY material""").fetchall()
        conn.close()
        return jsonify({
            'by_class':    {r[0]: r[1] for r in by_class},
            'by_material': {r[0]: r[1] for r in by_mat}
        })
    except Exception as e:
        return jsonify({'error': str(e)})


# ── Main ─────────────────────────────────────────────────────
def ros_spin():
    rclpy.init()
    node = DashboardNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


def main():
    print('╔══════════════════════════════════════════╗')
    print('║  Leoni Robot Dashboard                   ║')
    print('║  http://localhost:5000                   ║')
    print('║  API: /api/metrics /api/waste /api/kpi   ║')
    print('╚══════════════════════════════════════════╝')

    t = threading.Thread(target=ros_spin, daemon=True)
    t.start()
    socketio.run(app, host='0.0.0.0', port=5000,
                 debug=False, use_reloader=False)


if __name__ == '__main__':
    main()
