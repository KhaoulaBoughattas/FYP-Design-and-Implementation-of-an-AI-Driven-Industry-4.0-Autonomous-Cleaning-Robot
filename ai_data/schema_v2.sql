-- ============================================================
-- schema_v2.sql — Schéma unifié Leoni Robot
-- CHEMIN UNIQUE: ~/cleaning_robot_ws/ai_data/robot.db
-- Commande: sqlite3 ~/cleaning_robot_ws/ai_data/robot.db < schema_v2.sql
-- ============================================================

CREATE TABLE IF NOT EXISTS robot_metrics (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp    REAL    NOT NULL,
    x            REAL    DEFAULT 0,
    y            REAL    DEFAULT 0,
    theta        REAL    DEFAULT 0,
    battery      REAL    DEFAULT 100,
    speed        REAL    DEFAULT 0,
    angular_vel  REAL    DEFAULT 0,
    spray_active INTEGER DEFAULT 0,
    liquid_level REAL    DEFAULT 100,
    coverage_pct REAL    DEFAULT 0,
    distance     REAL    DEFAULT 0,
    human_nearby INTEGER DEFAULT 0,
    mission      TEXT    DEFAULT 'idle'
);

CREATE TABLE IF NOT EXISTS waste_detections (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp    REAL    NOT NULL,
    object_class TEXT    NOT NULL,
    confidence   REAL    NOT NULL,
    robot_x      REAL    DEFAULT 0,
    robot_y      REAL    DEFAULT 0,
    image_path   TEXT    DEFAULT '',
    is_alert     INTEGER DEFAULT 0,
    material     TEXT    DEFAULT 'unknown'
);

CREATE TABLE IF NOT EXISTS safety_events (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp    REAL    NOT NULL,
    event_type   TEXT    NOT NULL,
    duration_sec REAL    DEFAULT 0,
    robot_x      REAL    DEFAULT 0,
    robot_y      REAL    DEFAULT 0,
    resolved     INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS maintenance_predictions (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp      REAL    NOT NULL,
    component      TEXT    NOT NULL,
    anomaly_score  REAL    NOT NULL,
    health_score   REAL    DEFAULT 100,
    recommendation TEXT    DEFAULT '',
    status         TEXT    DEFAULT 'NORMAL',
    acknowledged   INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS mission_sessions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    start_time      REAL    NOT NULL,
    end_time        REAL    DEFAULT 0,
    total_distance  REAL    DEFAULT 0,
    coverage_pct    REAL    DEFAULT 0,
    battery_used    REAL    DEFAULT 0,
    waste_detected  INTEGER DEFAULT 0,
    humans_detected INTEGER DEFAULT 0,
    status          TEXT    DEFAULT 'running'
);

CREATE TABLE IF NOT EXISTS kpi_daily (
    date           TEXT    PRIMARY KEY,
    missions_count INTEGER DEFAULT 0,
    total_distance REAL    DEFAULT 0,
    avg_coverage   REAL    DEFAULT 0,
    waste_total    INTEGER DEFAULT 0,
    alerts_total   INTEGER DEFAULT 0,
    uptime_hours   REAL    DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_m_ts ON robot_metrics(timestamp);
CREATE INDEX IF NOT EXISTS idx_w_ts ON waste_detections(timestamp);
CREATE INDEX IF NOT EXISTS idx_s_ts ON safety_events(timestamp);

INSERT OR IGNORE INTO kpi_daily(date) VALUES(date('now'));

SELECT 'DB OK — ' ||
  (SELECT COUNT(*) FROM sqlite_master WHERE type='table') ||
  ' tables créées' AS status;
