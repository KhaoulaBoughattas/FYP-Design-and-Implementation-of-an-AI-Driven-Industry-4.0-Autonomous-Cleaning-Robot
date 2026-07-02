#!/usr/bin/env python3
"""
analytics_node.py — CRÉÉ (était vide)
Calcule les KPIs en temps réel et publie des rapports.
Analyse: couverture, batterie, déchets, efficacité mission.
"""
import json, time, sqlite3, os, datetime
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32

DB = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')


class AnalyticsNode(Node):

    def __init__(self):
        super().__init__('analytics_node')

        # Publishers
        self.kpi_pub     = self.create_publisher(
            String, '/analytics/kpi', 10)
        self.report_pub  = self.create_publisher(
            String, '/analytics/report', 10)
        self.waste_pub   = self.create_publisher(
            String, '/analytics/waste_summary', 10)

        # KPI toutes les 10s
        self.create_timer(10.0, self._compute_kpi)
        # Rapport toutes les 5 minutes
        self.create_timer(300.0, self._compute_report)

        self.get_logger().info('Analytics Node démarré ✅')

    def _compute_kpi(self):
        """Calcule les KPIs en temps réel depuis la DB."""
        try:
            conn = sqlite3.connect(DB)

            # Dernière heure
            since = time.time() - 3600

            # Métriques robot
            r = conn.execute("""
                SELECT
                    AVG(battery)      AS avg_battery,
                    MIN(battery)      AS min_battery,
                    MAX(coverage_pct) AS max_coverage,
                    MAX(distance)     AS total_dist,
                    SUM(human_nearby) AS human_events,
                    COUNT(*)          AS total_rows
                FROM robot_metrics
                WHERE timestamp > ?
            """, (since,)).fetchone()

            # Déchets dernière heure
            w = conn.execute("""
                SELECT COUNT(*) AS total,
                       SUM(is_alert) AS alerts,
                       COUNT(DISTINCT object_class) AS classes
                FROM waste_detections
                WHERE timestamp > ?
            """, (since,)).fetchone()

            # Score de santé maintenance
            m = conn.execute("""
                SELECT AVG(anomaly_score), MAX(anomaly_score)
                FROM maintenance_predictions
                WHERE timestamp > ?
            """, (since,)).fetchone()

            conn.close()

            if not r or r[5] == 0:
                return

            avg_bat  = round(r[0] or 0, 1)
            coverage = round(r[2] or 0, 1)
            dist     = round(r[3] or 0, 2)
            health   = round(
                max(0, (1 - (m[0] or 0)) * 100), 1)
            efficiency = round(
                (coverage / 100) * (avg_bat / 100) * 100, 1)

            kpi = {
                'avg_battery':       avg_bat,
                'min_battery':       round(r[1] or 0, 1),
                'coverage_pct':      coverage,
                'total_distance':    dist,
                'human_events_1h':   r[4] or 0,
                'waste_detected_1h': w[0] or 0,
                'waste_alerts_1h':   w[1] or 0,
                'waste_classes':     w[2] or 0,
                'health_score':      health,
                'efficiency_score':  efficiency,
                'timestamp':         time.time()
            }

            msg = String(); msg.data = json.dumps(kpi)
            self.kpi_pub.publish(msg)

            # Résumé déchets
            waste_summary = {
                'total':     w[0] or 0,
                'alerts':    w[1] or 0,
                'classes':   w[2] or 0,
                'timestamp': time.time()
            }
            wm = String(); wm.data = json.dumps(waste_summary)
            self.waste_pub.publish(wm)

            self.get_logger().info(
                f'KPI: bat={avg_bat}% cov={coverage}% '
                f'dist={dist}m health={health}% '
                f'efficiency={efficiency}%')

        except Exception as e:
            self.get_logger().warn(f'KPI erreur: {e}')

    def _compute_report(self):
        """Rapport journalier toutes les 5 minutes."""
        today = datetime.date.today().isoformat()
        try:
            conn = sqlite3.connect(DB)

            # Sessions today
            sessions = conn.execute("""
                SELECT COUNT(*), AVG(coverage_pct),
                       SUM(total_distance), AVG(battery_used)
                FROM mission_sessions
                WHERE date(start_time,'unixepoch') = ?
                  AND status = 'completed'
            """, (today,)).fetchone()

            # Waste today
            waste = conn.execute("""
                SELECT object_class, COUNT(*) as cnt
                FROM waste_detections
                WHERE date(timestamp,'unixepoch') = ?
                GROUP BY object_class
                ORDER BY cnt DESC
            """, (today,)).fetchall()

            # Safety events today
            safety = conn.execute("""
                SELECT event_type, COUNT(*)
                FROM safety_events
                WHERE date(timestamp,'unixepoch') = ?
                GROUP BY event_type
            """, (today,)).fetchall()

            conn.close()

            report = {
                'date':              today,
                'missions_completed': sessions[0] or 0,
                'avg_coverage':      round(sessions[1] or 0, 1),
                'total_distance':    round(sessions[2] or 0, 2),
                'avg_battery_used':  round(sessions[3] or 0, 1),
                'waste_by_class':    {r[0]: r[1] for r in waste},
                'safety_events':     {r[0]: r[1] for r in safety},
                'timestamp':         time.time()
            }

            msg = String(); msg.data = json.dumps(report)
            self.report_pub.publish(msg)

            self.get_logger().info(
                f'RAPPORT {today}: '
                f'{report["missions_completed"]} missions, '
                f'couverture={report["avg_coverage"]}%, '
                f'déchets={sum(report["waste_by_class"].values())}')

        except Exception as e:
            self.get_logger().warn(f'Rapport erreur: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = AnalyticsNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
