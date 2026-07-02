#!/usr/bin/env python3
"""
predictive_cleaning.py — CORRIGÉ
Problèmes corrigés:
  1. SELECT FROM heatmap_data → table inexistante → utilise robot_metrics
  2. msg.data = str(result) → pas du JSON valide → json.dumps
  3. KMeans crash si < n_clusters points → vérification ajoutée
  4. Pas de subscription pour déclencher → timer 60s
  5. Publie les zones prioritaires en JSON propre
"""
import os, time, json, sqlite3
import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

DB = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')


class PredictiveCleaningNode(Node):

    def __init__(self):
        super().__init__('predictive_cleaning_node')

        self.pub = self.create_publisher(
            String, '/ai/predicted_zones', 10)

        self.create_timer(60.0, self._predict)

        self.get_logger().info('Predictive Cleaning démarré ✅')

    def _predict(self):
        try:
            from sklearn.cluster import KMeans
        except ImportError:
            self.get_logger().error(
                'scikit-learn manquant: pip3 install scikit-learn '
                '--break-system-packages')
            return

        try:
            conn = sqlite3.connect(DB)
            # CORRIGÉ: robot_metrics au lieu de heatmap_data
            rows = conn.execute("""
                SELECT x, y, coverage_pct, human_nearby
                FROM robot_metrics
                WHERE (x != 0 OR y != 0)
                  AND coverage_pct < 100
                ORDER BY timestamp DESC LIMIT 1000
            """).fetchall()
            conn.close()
        except Exception as e:
            self.get_logger().warn(f'DB erreur: {e}')
            return

        if len(rows) < 5:
            self.get_logger().info(
                f'Données insuffisantes ({len(rows)} lignes)')
            return

        data = np.array([[r[0], r[1]] for r in rows])
        cov  = np.array([r[2] for r in rows])

        # CORRIGÉ: n_clusters adaptatif selon les données
        n_clusters = min(3, len(data))

        try:
            model = KMeans(n_clusters=n_clusters,
                           random_state=42, n_init=10)
            model.fit(data)
            centers   = model.cluster_centers_
            labels    = model.labels_
        except Exception as e:
            self.get_logger().warn(f'KMeans erreur: {e}')
            return

        zones = []
        for i, center in enumerate(centers):
            mask        = labels == i
            cluster_cov = float(cov[mask].mean()) if mask.any() else 0
            # Priorité: zones peu couvertes = priorité haute
            priority = ('HIGH'   if cluster_cov < 30 else
                        'MEDIUM' if cluster_cov < 70 else
                        'LOW')
            zones.append({
                'zone_id':   i,
                'x':         round(float(center[0]), 2),
                'y':         round(float(center[1]), 2),
                'coverage':  round(cluster_cov, 1),
                'priority':  priority,
                'timestamp': time.time()
            })

        # Trier par priorité
        prio_order = {'HIGH': 0, 'MEDIUM': 1, 'LOW': 2}
        zones.sort(key=lambda z: prio_order[z['priority']])

        # CORRIGÉ: json.dumps au lieu de str()
        msg = String()
        msg.data = json.dumps(zones)
        self.pub.publish(msg)

        self.get_logger().info(
            f'Zones prédites: {len(zones)} clusters\n' +
            '\n'.join([f"  Zone {z['zone_id']}: "
                       f"({z['x']:.1f},{z['y']:.1f}) "
                       f"cov={z['coverage']:.0f}% "
                       f"→ {z['priority']}"
                       for z in zones]))


def main(args=None):
    rclpy.init(args=args)
    node = PredictiveCleaningNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
