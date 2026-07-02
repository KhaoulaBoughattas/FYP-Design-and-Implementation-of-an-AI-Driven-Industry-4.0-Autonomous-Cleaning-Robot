#!/usr/bin/env python3
"""
data_logger.py — CORRIGÉ
Problèmes corrigés:
  1. Double def main() → supprimé
  2. state_callback orphelin après main() → intégré
  3. /mission_status → /mission_state (bon topic)
  4. Écrit dans SQLite ET CSV
  5. Subscrit à tous les topics robot
"""
import csv, os, time, math, sqlite3, datetime
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from std_msgs.msg import Float32, String, Bool
from geometry_msgs.msg import Twist

DB  = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')
CSV = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot_dataset.csv')


class DataLogger(Node):

    def __init__(self):
        super().__init__('data_logger')

        os.makedirs(os.path.dirname(DB), exist_ok=True)
        self._init_db()
        self._init_csv()

        # État
        self.x = 0.0; self.y = 0.0
        self.px = 0.0; self.py = 0.0
        self.speed = 0.0; self.angular_vel = 0.0
        self.battery = 100.0
        self.mission = 'idle'
        self.spray = False
        self.liquid = 100.0
        self.coverage = 0.0
        self.human = False
        self.distance = 0.0

        # Subscribers — tous les topics robot
        self.create_subscription(Odometry, '/odom',
            self._odom_cb, 10)
        self.create_subscription(Float32, '/battery_level',
            self._bat_cb, 10)
        self.create_subscription(String, '/mission_state',  # CORRIGÉ: était /mission_status
            self._mission_cb, 10)
        self.create_subscription(Bool, '/spray_active',
            self._spray_cb, 10)
        self.create_subscription(Float32, '/liquid_level',
            self._liquid_cb, 10)
        self.create_subscription(Float32, '/coverage_percentage',
            self._cov_cb, 10)
        self.create_subscription(Bool, '/human_detected',
            self._human_cb, 10)
        self.create_subscription(Twist, '/cmd_vel',
            self._vel_cb, 10)

        self.create_timer(1.0,  self._save)
        self.create_timer(60.0, self._update_kpi)

        self.get_logger().info(f'DataLogger démarré → {DB}')

    def _init_db(self):
        conn = sqlite3.connect(DB)
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS robot_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                x REAL DEFAULT 0, y REAL DEFAULT 0,
                theta REAL DEFAULT 0,
                battery REAL DEFAULT 100,
                speed REAL DEFAULT 0,
                angular_vel REAL DEFAULT 0,
                spray_active INTEGER DEFAULT 0,
                liquid_level REAL DEFAULT 100,
                coverage_pct REAL DEFAULT 0,
                distance REAL DEFAULT 0,
                human_nearby INTEGER DEFAULT 0,
                mission TEXT DEFAULT 'idle'
            );
            CREATE TABLE IF NOT EXISTS waste_detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                object_class TEXT NOT NULL,
                confidence REAL NOT NULL,
                robot_x REAL DEFAULT 0, robot_y REAL DEFAULT 0,
                image_path TEXT DEFAULT '',
                is_alert INTEGER DEFAULT 0,
                material TEXT DEFAULT 'unknown'
            );
            CREATE TABLE IF NOT EXISTS safety_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                event_type TEXT NOT NULL,
                duration_sec REAL DEFAULT 0,
                robot_x REAL DEFAULT 0, robot_y REAL DEFAULT 0,
                resolved INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS maintenance_predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                component TEXT NOT NULL,
                anomaly_score REAL NOT NULL,
                health_score REAL DEFAULT 100,
                recommendation TEXT DEFAULT '',
                status TEXT DEFAULT 'NORMAL',
                acknowledged INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS mission_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time REAL NOT NULL,
                end_time REAL DEFAULT 0,
                total_distance REAL DEFAULT 0,
                coverage_pct REAL DEFAULT 0,
                battery_used REAL DEFAULT 0,
                waste_detected INTEGER DEFAULT 0,
                humans_detected INTEGER DEFAULT 0,
                status TEXT DEFAULT 'running'
            );
            CREATE TABLE IF NOT EXISTS kpi_daily (
                date TEXT PRIMARY KEY,
                missions_count INTEGER DEFAULT 0,
                total_distance REAL DEFAULT 0,
                avg_coverage REAL DEFAULT 0,
                waste_total INTEGER DEFAULT 0,
                alerts_total INTEGER DEFAULT 0,
                uptime_hours REAL DEFAULT 0
            );
            CREATE INDEX IF NOT EXISTS idx_m_ts
                ON robot_metrics(timestamp);
            INSERT OR IGNORE INTO kpi_daily(date)
                VALUES(date('now'));
        """)
        conn.commit(); conn.close()
        self.get_logger().info('DB initialisée ✅')

    def _init_csv(self):
        if not os.path.exists(CSV):
            with open(CSV, 'w', newline='') as f:
                csv.writer(f).writerow([
                    'timestamp','x','y','battery','speed',
                    'angular_vel','spray_active','liquid_level',
                    'coverage_pct','distance','human_nearby','mission'
                ])

    # ── Callbacks ────────────────────────────────────────
    def _odom_cb(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        dx = self.x - self.px; dy = self.y - self.py
        d  = math.sqrt(dx*dx + dy*dy)
        if d > 0.005:
            self.distance += d
            self.px = self.x; self.py = self.y
        self.speed       = abs(msg.twist.twist.linear.x)
        self.angular_vel = msg.twist.twist.angular.z

    def _bat_cb(self, msg):    self.battery  = msg.data
    def _mission_cb(self, msg):self.mission  = msg.data.lower()
    def _spray_cb(self, msg):  self.spray    = msg.data
    def _liquid_cb(self, msg): self.liquid   = msg.data
    def _cov_cb(self, msg):    self.coverage = msg.data
    def _vel_cb(self, msg):    self.speed    = abs(msg.linear.x)

    def _human_cb(self, msg):
        prev = self.human; self.human = msg.data
        if msg.data and not prev:
            self._save_event('HUMAN_DETECTED')
        if not msg.data and prev:
            self._save_event('HUMAN_CLEARED')

    # ── Sauvegarde ───────────────────────────────────────
    def _save(self):
        ts = time.time()
        try:
            conn = sqlite3.connect(DB)
            conn.execute("""
                INSERT INTO robot_metrics
                (timestamp,x,y,battery,mission,speed,
                 angular_vel,spray_active,liquid_level,
                 coverage_pct,distance,human_nearby)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                (ts, round(self.x,4), round(self.y,4),
                 round(self.battery,2), self.mission,
                 round(self.speed,4), round(self.angular_vel,4),
                 1 if self.spray else 0,
                 round(self.liquid,2), round(self.coverage,2),
                 round(self.distance,4),
                 1 if self.human else 0))
            conn.commit(); conn.close()
        except Exception as e:
            self.get_logger().warn(f'DB erreur: {e}')

        try:
            with open(CSV, 'a', newline='') as f:
                csv.writer(f).writerow([
                    round(ts,3), round(self.x,4),
                    round(self.y,4), round(self.battery,2),
                    round(self.speed,4), round(self.angular_vel,4),
                    1 if self.spray else 0,
                    round(self.liquid,2), round(self.coverage,2),
                    round(self.distance,4),
                    1 if self.human else 0, self.mission])
        except Exception as e:
            self.get_logger().warn(f'CSV erreur: {e}')

        self.get_logger().info(
            f'LOG: bat={self.battery:.0f}% '
            f'cov={self.coverage:.0f}% '
            f'dist={self.distance:.1f}m '
            f'mission={self.mission}')

    def _save_event(self, etype):
        try:
            conn = sqlite3.connect(DB)
            conn.execute("""INSERT INTO safety_events
                (timestamp,event_type,robot_x,robot_y)
                VALUES(?,?,?,?)""",
                (time.time(),etype,self.x,self.y))
            conn.commit(); conn.close()
        except Exception as e:
            self.get_logger().warn(f'Event erreur: {e}')

    def _update_kpi(self):
        today = datetime.date.today().isoformat()
        try:
            conn = sqlite3.connect(DB)
            r = conn.execute("""
                SELECT AVG(coverage_pct), MAX(distance),
                       SUM(human_nearby), COUNT(*)/3600.0
                FROM robot_metrics
                WHERE date(timestamp,'unixepoch')=?
            """, (today,)).fetchone()
            w = conn.execute("""
                SELECT COUNT(*) FROM waste_detections
                WHERE date(timestamp,'unixepoch')=?
            """, (today,)).fetchone()
            if r:
                conn.execute("""
                    INSERT OR REPLACE INTO kpi_daily
                    (date,avg_coverage,total_distance,
                     alerts_total,waste_total,uptime_hours)
                    VALUES(?,?,?,?,?,?)""",
                    (today,
                     round(r[0] or 0,1), round(r[1] or 0,2),
                     r[2] or 0, w[0] or 0, round(r[3] or 0,2)))
                conn.commit()
            conn.close()
        except Exception as e:
            self.get_logger().warn(f'KPI erreur: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = DataLogger()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
