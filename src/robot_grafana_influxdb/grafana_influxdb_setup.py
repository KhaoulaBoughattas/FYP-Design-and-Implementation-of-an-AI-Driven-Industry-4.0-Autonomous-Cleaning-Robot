#!/usr/bin/env python3
"""
grafana_influxdb_setup.py — Phase: Grafana BI Dashboards
Installe Grafana + InfluxDB, écrit les métriques en temps réel
Run: python3 grafana_influxdb_setup.py
"""
import os, time, sqlite3, json, threading
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32, Bool

DB = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')

# ── InfluxDB config ──────────────────────────────────────────
INFLUX_URL    = 'http://localhost:8086'
INFLUX_TOKEN  = 'leoni_robot_token'
INFLUX_ORG    = 'leoni'
INFLUX_BUCKET = 'robot_metrics'


class InfluxDBWriter(Node):
    """Écrit toutes les métriques ROS2 → InfluxDB en temps réel."""

    def __init__(self):
        super().__init__('influxdb_writer')

        try:
            from influxdb_client import InfluxDBClient, Point
            from influxdb_client.client.write_api import SYNCHRONOUS
            self.client = InfluxDBClient(
                url=INFLUX_URL, token=INFLUX_TOKEN,
                org=INFLUX_ORG)
            self.write_api = self.client.write_api(
                write_options=SYNCHRONOUS)
            self.Point     = Point
            self.influx_ok = True
            self.get_logger().info('InfluxDB connecté ✅')
        except Exception as e:
            self.influx_ok = False
            self.get_logger().warn(
                f'InfluxDB non disponible: {e}\n'
                'Installer: pip3 install influxdb-client '
                '--break-system-packages')

        # État robot
        self.battery  = 100.0
        self.coverage = 0.0
        self.distance = 0.0
        self.mission  = 'idle'
        self.speed    = 0.0
        self.anomaly  = 0.0
        self.x        = 0.0
        self.y        = 0.0

        # Subscribers
        self.create_subscription(
            Float32, '/battery_level',
            lambda m: setattr(self, 'battery', m.data), 10)
        self.create_subscription(
            Float32, '/coverage_percentage',
            lambda m: setattr(self, 'coverage', m.data), 10)
        self.create_subscription(
            Float32, '/anomaly_score',
            lambda m: setattr(self, 'anomaly', m.data), 10)
        self.create_subscription(
            String, '/mission_state',
            lambda m: setattr(self, 'mission', m.data), 10)
        self.create_subscription(
            String, '/digital_twin/state',
            self._state_cb, 10)

        # Écrire dans InfluxDB toutes les 5s
        self.create_timer(5.0, self._write_influx)
        # Sync SQLite → InfluxDB toutes les 60s
        self.create_timer(60.0, self._sync_from_sqlite)

        self.get_logger().info('InfluxDB Writer démarré ✅')

    def _state_cb(self, msg):
        try:
            d = json.loads(msg.data)
            self.x        = d.get('x', 0)
            self.y        = d.get('y', 0)
            self.speed    = d.get('speed', 0)
            self.distance = d.get('distance_traveled', 0)
        except Exception:
            pass

    def _write_influx(self):
        if not self.influx_ok:
            return
        try:
            p = (self.Point('robot_state')
                 .tag('robot', 'leoni_01')
                 .tag('mission', self.mission)
                 .field('battery',       round(self.battery, 2))
                 .field('coverage_pct',  round(self.coverage, 2))
                 .field('speed',         round(self.speed, 3))
                 .field('distance',      round(self.distance, 2))
                 .field('anomaly_score', round(self.anomaly, 3))
                 .field('pos_x',         round(self.x, 2))
                 .field('pos_y',         round(self.y, 2)))
            self.write_api.write(
                bucket=INFLUX_BUCKET, org=INFLUX_ORG, record=p)
            self.get_logger().debug(
                f'InfluxDB écrit: bat={self.battery:.0f}%')
        except Exception as e:
            self.get_logger().warn(f'InfluxDB write erreur: {e}')

    def _sync_from_sqlite(self):
        """Sync dernières données SQLite → InfluxDB."""
        if not self.influx_ok:
            return
        try:
            conn  = sqlite3.connect(DB)
            since = time.time() - 65
            rows  = conn.execute("""
                SELECT timestamp, battery, coverage_pct,
                       speed, distance, x, y, mission
                FROM robot_metrics
                WHERE timestamp > ?
                ORDER BY timestamp ASC
            """, (since,)).fetchall()
            conn.close()

            points = []
            for r in rows:
                import datetime
                ts = datetime.datetime.utcfromtimestamp(r[0])
                p  = (self.Point('robot_history')
                      .tag('robot', 'leoni_01')
                      .tag('mission', r[7] or 'idle')
                      .field('battery',      r[1] or 0)
                      .field('coverage_pct', r[2] or 0)
                      .field('speed',        r[3] or 0)
                      .field('distance',     r[4] or 0)
                      .field('pos_x',        r[5] or 0)
                      .field('pos_y',        r[6] or 0)
                      .time(ts))
                points.append(p)

            if points:
                self.write_api.write(
                    bucket=INFLUX_BUCKET,
                    org=INFLUX_ORG,
                    record=points)
                self.get_logger().info(
                    f'InfluxDB sync: {len(points)} points')
        except Exception as e:
            self.get_logger().warn(f'Sync erreur: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = InfluxDBWriter()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
