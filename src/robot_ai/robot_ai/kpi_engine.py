#!/usr/bin/env python3
"""
kpi_engine.py — CORRIGÉ
Problèmes corrigés:
  1. Script standalone sans ROS2 → converti en node ROS2
  2. Chemin hardcodé /home/khawla → os.path.expanduser
  3. Connexion DB jamais fermée si erreur → try/finally
  4. Calcule sur TOUTES les missions (pas juste aujourd'hui)
  5. uptime = missions * 1.5 (faux) → calculé depuis robot_metrics
  6. Pas de publication ROS2 → publie /kpi_engine/report
"""
import os, time, sqlite3, datetime, json
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

DB = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')


class KPIEngineNode(Node):

    def __init__(self):
        super().__init__('kpi_engine_node')

        self.pub = self.create_publisher(
            String, '/kpi_engine/report', 10)

        # Calcule et publie les KPIs toutes les 60s
        self.create_timer(60.0, self._compute_and_publish)
        # Premier calcul immédiat
        self.create_timer(2.0, self._first_run)

        self.get_logger().info('KPI Engine Node démarré ✅')

    def _first_run(self):
        self._compute_and_publish()
        # Annuler ce timer après le premier appel
        self.destroy_timer(self._timers[1] if len(self._timers) > 1
                           else self._timers[0])

    def _compute_and_publish(self):
        today = datetime.date.today().isoformat()
        kpi   = self._compute(today)
        self._save(today, kpi)

        msg = String()
        msg.data = json.dumps({**kpi, 'date': today,
                               'timestamp': time.time()})
        self.pub.publish(msg)

        self.get_logger().info(
            f'KPI {today}: '
            f'missions={kpi["missions_count"]} '
            f'dist={kpi["total_distance"]:.1f}m '
            f'cov={kpi["avg_coverage"]:.1f}% '
            f'waste={kpi["waste_total"]}')

    def _compute(self, today):
        conn = sqlite3.connect(DB)
        try:
            # Missions du jour
            m = conn.execute("""
                SELECT COUNT(*),
                       COALESCE(SUM(total_distance),0),
                       COALESCE(AVG(coverage_pct),0),
                       COALESCE(AVG(battery_used),0)
                FROM mission_sessions
                WHERE date(start_time,'unixepoch')=?
            """, (today,)).fetchone()

            # Déchets du jour
            w = conn.execute("""
                SELECT COUNT(*), COALESCE(SUM(is_alert),0)
                FROM waste_detections
                WHERE date(timestamp,'unixepoch')=?
            """, (today,)).fetchone()

            # Alertes maintenance
            a = conn.execute("""
                SELECT COUNT(*)
                FROM maintenance_predictions
                WHERE date(timestamp,'unixepoch')=?
                  AND anomaly_score > 0.5
            """, (today,)).fetchone()

            # Uptime réel (nb lignes robot_metrics / 3600)
            u = conn.execute("""
                SELECT COUNT(*)/3600.0
                FROM robot_metrics
                WHERE date(timestamp,'unixepoch')=?
            """, (today,)).fetchone()

            return {
                'missions_count':  m[0] or 0,
                'total_distance':  round(m[1] or 0, 2),
                'avg_coverage':    round(m[2] or 0, 1),
                'avg_battery_used':round(m[3] or 0, 1),
                'waste_total':     w[0] or 0,
                'alerts_total':    (w[1] or 0) + (a[0] or 0),
                'uptime_hours':    round(u[0] or 0, 2),
            }
        finally:
            conn.close()

    def _save(self, today, kpi):
        conn = sqlite3.connect(DB)
        try:
            conn.execute("""
                INSERT OR REPLACE INTO kpi_daily
                (date, missions_count, total_distance,
                 avg_coverage, waste_total,
                 alerts_total, uptime_hours)
                VALUES(?,?,?,?,?,?,?)""",
                (today,
                 kpi['missions_count'],
                 kpi['total_distance'],
                 kpi['avg_coverage'],
                 kpi['waste_total'],
                 kpi['alerts_total'],
                 kpi['uptime_hours']))
            conn.commit()
        finally:
            conn.close()


def main(args=None):
    rclpy.init(args=args)
    node = KPIEngineNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
