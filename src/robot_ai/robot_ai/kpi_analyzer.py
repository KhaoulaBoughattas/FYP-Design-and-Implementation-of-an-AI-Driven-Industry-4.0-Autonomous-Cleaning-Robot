#!/usr/bin/env python3
"""
kpi_analyzer.py — CORRIGÉ
Problèmes corrigés:
  1. Script standalone → node ROS2
  2. ~ non résolu dans pd.read_csv → os.path.expanduser
  3. Crash si CSV vide ou colonnes manquantes
  4. Pas de publication ROS2
  5. Division par zéro si distance=0
"""
import os, time, json
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

CSV = os.path.expanduser(
    '~/cleaning_robot_ws/ai_data/robot_dataset.csv')


class KPIAnalyzerNode(Node):

    def __init__(self):
        super().__init__('kpi_analyzer_node')

        self.pub = self.create_publisher(
            String, '/kpi_analyzer/metrics', 10)

        # Analyse toutes les 30s
        self.create_timer(30.0, self._analyze)

        self.get_logger().info('KPI Analyzer Node démarré ✅')

    def _analyze(self):
        try:
            import pandas as pd
        except ImportError:
            self.get_logger().error(
                'pandas manquant: pip3 install pandas '
                '--break-system-packages')
            return

        if not os.path.exists(CSV):
            self.get_logger().warn(
                f'CSV introuvable: {CSV}\n'
                'Lance data_logger pour créer les données')
            return

        try:
            df = pd.read_csv(CSV)
        except Exception as e:
            self.get_logger().warn(f'Lecture CSV erreur: {e}')
            return

        if df.empty or len(df) < 2:
            self.get_logger().info('CSV insuffisant (<2 lignes)')
            return

        # Colonnes disponibles
        cols = df.columns.tolist()
        result = {'timestamp': time.time(), 'rows': len(df)}

        # Distance totale
        if 'distance' in cols:
            total_dist = float(df['distance'].max() or 0)
            result['total_distance'] = round(total_dist, 2)

        # Surface nettoyée
        if 'cleaned_area' in cols:
            total_area = float(df['cleaned_area'].max() or 0)
            result['total_area'] = round(total_area, 2)
        elif 'distance' in cols:
            # Estimation si cleaned_area absent
            total_area = float(df['distance'].max() or 0) * 0.4
            result['total_area'] = round(total_area, 2)

        # Batterie consommée
        if 'battery' in cols:
            bat_max = float(df['battery'].max() or 100)
            bat_min = float(df['battery'].min() or 0)
            result['battery_used'] = round(bat_max - bat_min, 1)
            result['avg_battery']  = round(
                float(df['battery'].mean()), 1)

        # Efficacité (area/distance)
        if 'distance' in cols:
            d = result.get('total_distance', 0)
            a = result.get('total_area', 0)
            result['efficiency'] = round(a / d, 3) if d > 0 else 0

        # Couverture moyenne
        if 'coverage_pct' in cols:
            result['avg_coverage'] = round(
                float(df['coverage_pct'].mean()), 1)

        # Vitesse moyenne
        if 'speed' in cols:
            result['avg_speed'] = round(
                float(df['speed'].mean()), 3)

        # Événements humains
        if 'human_nearby' in cols:
            result['human_events'] = int(
                df['human_nearby'].sum())

        # Publier
        msg = String(); msg.data = json.dumps(result)
        self.pub.publish(msg)

        self.get_logger().info(
            f'KPI Analyzer: dist={result.get("total_distance",0):.1f}m '
            f'area={result.get("total_area",0):.1f}m² '
            f'efficiency={result.get("efficiency",0):.2f} '
            f'rows={len(df)}')


def main(args=None):
    rclpy.init(args=args)
    node = KPIAnalyzerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
