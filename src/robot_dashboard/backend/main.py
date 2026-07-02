"""
backend/main.py — CORRIGÉ
Problèmes corrigés:
  1. /robot/latest: distance hardcodée 183.4 → calculé depuis DB
  2. /robot/latest: uptime hardcodé "3h 42m" → calculé
  3. Pas de routes waste/alerts/kpi/maintenance/sessions → ajoutées
  4. WebSocket envoie seulement robot_latest → envoie état complet
  5. Pas de gestion erreur DB propre
  6. Static data battery = random → prévisible
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import sqlite3, os, asyncio, json, time, datetime

app = FastAPI(title="LEONI Robot API", version="4.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB = os.path.expanduser("~/cleaning_robot_ws/ai_data/robot.db")

# ── Fallback data quand DB absente ──────────────────────────
FALLBACK = {
    "battery": 85.0, "speed": 0.0, "coverage": 0.0,
    "distance": 0.0, "x": 1.5, "y": 1.5,
    "mission": "idle", "spray_active": False,
    "liquid_level": 100.0, "human_nearby": False,
    "anomaly_score": 0.0, "uptime": "0h 0m",
    "timestamp": time.time(), "mode": "offline"
}


def get_db():
    if not os.path.exists(DB):
        return None
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def calc_uptime(conn):
    """Calcule uptime depuis nombre de rows robot_metrics."""
    try:
        r = conn.execute("""
            SELECT COUNT(*)/3600.0 as h
            FROM robot_metrics
            WHERE date(timestamp,'unixepoch') = date('now')
        """).fetchone()
        h = r["h"] or 0
        return f"{int(h)}h {int((h % 1)*60)}m"
    except Exception:
        return "0h 0m"


@app.get("/")
def root():
    return {"status": "online", "system": "LEONI Dashboard API v4",
            "database": os.path.exists(DB)}


@app.get("/health")
def health():
    return {"api": "running", "database": os.path.exists(DB),
            "timestamp": time.time()}


@app.get("/robot/latest")
def robot_latest():
    conn = get_db()
    if conn is None:
        return {**FALLBACK, "mode": "offline"}
    try:
        r = conn.execute("""
            SELECT timestamp, x, y, battery, speed,
                   coverage_pct, distance, mission,
                   spray_active, liquid_level, human_nearby
            FROM robot_metrics
            ORDER BY timestamp DESC LIMIT 1
        """).fetchone()

        if r is None:
            return {**FALLBACK, "mode": "empty"}

        # CORRIGÉ: distance depuis DB, pas hardcodé
        uptime = calc_uptime(conn)
        conn.close()

        return {
            "battery":      round(r["battery"] or 0, 1),
            "speed":        round(r["speed"] or 0, 3),
            "coverage":     round(r["coverage_pct"] or 0, 1),
            "distance":     round(r["distance"] or 0, 2),
            "x":            round(r["x"] or 0, 3),
            "y":            round(r["y"] or 0, 3),
            "mission":      r["mission"] or "idle",
            "spray_active": bool(r["spray_active"]),
            "liquid_level": round(r["liquid_level"] or 100, 1),
            "human_nearby": bool(r["human_nearby"]),
            "uptime":       uptime,
            "timestamp":    r["timestamp"],
            "mode":         "live"
        }
    except Exception as e:
        if conn: conn.close()
        return {**FALLBACK, "error": str(e)}


@app.get("/robot/history")
def robot_history(limit: int = 100):
    """Historique métriques pour graphiques."""
    conn = get_db()
    if conn is None:
        return []
    try:
        rows = conn.execute("""
            SELECT timestamp, battery, speed,
                   coverage_pct, distance, x, y, mission
            FROM robot_metrics
            ORDER BY timestamp DESC LIMIT ?
        """, (limit,)).fetchall()
        conn.close()
        return [dict(r) for r in reversed(rows)]
    except Exception:
        if conn: conn.close()
        return []


@app.get("/waste")
def get_waste(limit: int = 50):
    """Dernières détections de déchets."""
    conn = get_db()
    if conn is None:
        return []
    try:
        rows = conn.execute("""
            SELECT id, timestamp, object_class, confidence,
                   robot_x, robot_y, image_path,
                   is_alert, material
            FROM waste_detections
            ORDER BY timestamp DESC LIMIT ?
        """, (limit,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        if conn: conn.close()
        return []


@app.get("/waste/summary")
def waste_summary():
    """Résumé déchets par classe et matériau."""
    conn = get_db()
    if conn is None:
        return {"by_class": [], "by_material": []}
    try:
        by_class = conn.execute("""
            SELECT object_class as name, COUNT(*) as count
            FROM waste_detections
            GROUP BY object_class ORDER BY count DESC
        """).fetchall()
        by_mat = conn.execute("""
            SELECT material as name, COUNT(*) as count
            FROM waste_detections
            GROUP BY material ORDER BY count DESC
        """).fetchall()
        conn.close()
        return {
            "by_class":    [dict(r) for r in by_class],
            "by_material": [dict(r) for r in by_mat]
        }
    except Exception:
        if conn: conn.close()
        return {"by_class": [], "by_material": []}


@app.get("/alerts")
def get_alerts(limit: int = 20):
    """Alertes sécurité actives."""
    conn = get_db()
    if conn is None:
        return []
    try:
        rows = conn.execute("""
            SELECT id, timestamp, event_type,
                   duration_sec, robot_x, robot_y, resolved
            FROM safety_events
            ORDER BY timestamp DESC LIMIT ?
        """, (limit,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        if conn: conn.close()
        return []


@app.get("/maintenance")
def get_maintenance(limit: int = 20):
    """Prédictions maintenance IA."""
    conn = get_db()
    if conn is None:
        return []
    try:
        rows = conn.execute("""
            SELECT id, timestamp, component,
                   anomaly_score, health_score,
                   recommendation, status, acknowledged
            FROM maintenance_predictions
            ORDER BY timestamp DESC LIMIT ?
        """, (limit,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        if conn: conn.close()
        return []


@app.get("/kpi")
def get_kpi(days: int = 30):
    """KPIs journaliers pour graphiques."""
    conn = get_db()
    if conn is None:
        return []
    try:
        rows = conn.execute("""
            SELECT date, missions_count, total_distance,
                   avg_coverage, waste_total,
                   alerts_total, uptime_hours
            FROM kpi_daily
            ORDER BY date DESC LIMIT ?
        """, (days,)).fetchall()
        conn.close()
        return [dict(r) for r in reversed(rows)]
    except Exception:
        if conn: conn.close()
        return []


@app.get("/kpi/today")
def get_kpi_today():
    """KPI du jour."""
    conn = get_db()
    if conn is None:
        return {}
    try:
        today = datetime.date.today().isoformat()
        r = conn.execute(
            "SELECT * FROM kpi_daily WHERE date=?",
            (today,)).fetchone()
        conn.close()
        return dict(r) if r else {}
    except Exception:
        if conn: conn.close()
        return {}


@app.get("/sessions")
def get_sessions(limit: int = 10):
    """Historique sessions de mission."""
    conn = get_db()
    if conn is None:
        return []
    try:
        rows = conn.execute("""
            SELECT id, start_time, end_time,
                   total_distance, coverage_pct,
                   battery_used, waste_detected,
                   humans_detected, status
            FROM mission_sessions
            ORDER BY start_time DESC LIMIT ?
        """, (limit,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        if conn: conn.close()
        return []


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket: envoie état complet toutes les secondes."""
    await websocket.accept()
    print("WebSocket connecté")
    try:
        while True:
            # CORRIGÉ: envoie état complet, pas seulement robot_latest
            robot = robot_latest()
            waste = await asyncio.to_thread(
                lambda: get_waste(5))
            alerts = await asyncio.to_thread(
                lambda: get_alerts(5))

            payload = {
                "robot":    robot,
                "waste":    waste,
                "alerts":   alerts,
                "timestamp": time.time()
            }
            await websocket.send_text(json.dumps(payload))
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        print("WebSocket déconnecté")
    except Exception as e:
        print(f"WebSocket erreur: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0",
                port=8000, reload=True)
