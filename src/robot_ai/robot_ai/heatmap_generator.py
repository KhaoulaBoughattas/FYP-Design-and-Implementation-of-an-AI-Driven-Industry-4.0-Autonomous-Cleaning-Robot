#!/usr/bin/env python3
"""
heatmap_generator.py — CORRIGÉ
Problèmes corrigés:
  1. SELECT FROM heatmap_data → table n'existe pas dans schema → utilise robot_metrics
  2. plt.show() bloque le thread ROS2 → sauvegarde fichier PNG au lieu
  3. Génère toutes les 60s (pas à chaque détection)
  4. Publie le chemin de l'image sur /vision/heatmap
"""
import os, time, sqlite3
import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

DB      = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')
IMG_DIR = os.path.expanduser('~/cleaning_robot_ws/ai_data/heatmaps/')


class HeatmapGenerator(Node):

    def __init__(self):
        super().__init__('heatmap_generator')

        os.makedirs(IMG_DIR, exist_ok=True)

        self.pub = self.create_publisher(
            String, '/vision/heatmap', 10)

        # CORRIGÉ: génère toutes les 60s, pas à chaque détection
        self.create_timer(60.0, self._generate)

        self.get_logger().info('Heatmap Generator démarré ✅')

    def _generate(self):
        try:
            import matplotlib
            matplotlib.use('Agg')  # CORRIGÉ: pas de fenêtre GUI
            import matplotlib.pyplot as plt
        except ImportError:
            self.get_logger().error(
                'matplotlib manquant: pip3 install matplotlib '
                '--break-system-packages')
            return

        try:
            conn = sqlite3.connect(DB)
            # CORRIGÉ: utilise robot_metrics (pas heatmap_data)
            cur = conn.execute("""
                SELECT x, y FROM robot_metrics
                WHERE x != 0 OR y != 0
                ORDER BY timestamp DESC LIMIT 2000
            """)
            rows = cur.fetchall()

            # Aussi les détections de déchets
            cur2 = conn.execute("""
                SELECT robot_x, robot_y FROM waste_detections
                ORDER BY timestamp DESC LIMIT 500
            """)
            waste_rows = cur2.fetchall()
            conn.close()
        except Exception as e:
            self.get_logger().warn(f'DB erreur: {e}')
            return

        if len(rows) < 5:
            self.get_logger().info(
                'Pas assez de données pour heatmap '
                f'({len(rows)} points)')
            return

        xs = [r[0] for r in rows]
        ys = [r[1] for r in rows]
        wx = [r[0] for r in waste_rows]
        wy = [r[1] for r in waste_rows]

        fig, axes = plt.subplots(1, 2, figsize=(14, 6),
                                  facecolor='#0a0e17')
        fig.suptitle('Leoni Robot — Heatmaps',
                     color='white', fontsize=14)

        # ── Heatmap trajectoire ──────────────────────────
        ax1 = axes[0]
        ax1.set_facecolor('#060a12')
        h, xe, ye = np.histogram2d(xs, ys, bins=40)
        ax1.imshow(h.T, origin='lower', cmap='hot',
                   extent=[min(xs), max(xs), min(ys), max(ys)],
                   aspect='auto')
        ax1.set_title('Trajectoire Robot', color='white')
        ax1.set_xlabel('X (m)', color='#4a5568')
        ax1.set_ylabel('Y (m)', color='#4a5568')
        ax1.tick_params(colors='#4a5568')

        # ── Heatmap déchets ──────────────────────────────
        ax2 = axes[1]
        ax2.set_facecolor('#060a12')
        if len(wx) > 2:
            h2, xe2, ye2 = np.histogram2d(wx, wy, bins=20)
            ax2.imshow(h2.T, origin='lower', cmap='YlOrRd',
                       extent=[min(wx), max(wx),
                                min(wy), max(wy)],
                       aspect='auto')
        ax2.set_title('Zones de Déchets', color='white')
        ax2.set_xlabel('X (m)', color='#4a5568')
        ax2.set_ylabel('Y (m)', color='#4a5568')
        ax2.tick_params(colors='#4a5568')

        plt.tight_layout()

        # CORRIGÉ: sauvegarde fichier, pas plt.show()
        fname = f'heatmap_{int(time.time())}.png'
        fpath = os.path.join(IMG_DIR, fname)
        plt.savefig(fpath, dpi=100,
                    facecolor='#0a0e17', bbox_inches='tight')
        plt.close()

        # Publie le chemin
        msg = String()
        msg.data = fpath
        self.pub.publish(msg)

        self.get_logger().info(
            f'Heatmap générée: {fpath} '
            f'({len(rows)} pts trajectoire, '
            f'{len(waste_rows)} pts déchets)')


def main(args=None):
    rclpy.init(args=args)
    node = HeatmapGenerator()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
