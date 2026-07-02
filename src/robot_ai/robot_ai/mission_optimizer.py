#!/usr/bin/env python3
"""
mission_optimizer.py — CORRIGÉ
Problèmes corrigés:
  1. Script standalone → node ROS2
  2. pd.read_csv("~/...") → ~ non résolu → os.path.expanduser
  3. Division par zéro si distance=0 → protégé
  4. Crash si cleaned_area colonne absente
  5. Pas de publication ROS2 → publie /mission_optimizer/strategy
"""
import os, time, json
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32
import pandas as pd


DB  = os.path.expanduser(
    '~/cleaning_robot_ws/ai_data/robot.db')

csv = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot_dataset.csv')
df = pd.read_csv(csv, on_bad_lines='skip')
df.to_csv(csv, index=False)
print(f'CSV fixed: {len(df)} rows, {len(df.columns)} columns')
print('Columns:', df.columns.tolist())

class MissionOptimizerNode(Node):

    def __init__(self):
        super().__init__('mission_optimizer_node')

        self.current_battery  = 100.0
        self.current_coverage = 0.0
        self.current_distance = 0.0

        # Subscribers
        self.create_subscription(
            Float32, '/battery_level',
            lambda m: setattr(self, 'current_battery', m.data), 10)
        self.create_subscription(
            Float32, '/coverage_percentage',
            lambda m: setattr(self, 'current_coverage', m.data), 10)
        self.create_subscription(
            String, '/digital_twin/kpi',
            self._kpi_cb, 10)

        # Publishers
        self.strategy_pub = self.create_publisher(
            String, '/mission_optimizer/strategy', 10)
        self.advice_pub = self.create_publisher(
            String, '/mission_optimizer/advice', 10)

        # Optimise toutes les 60s
        self.create_timer(60.0, self._optimize)

        self.get_logger().info('Mission Optimizer démarré ✅')

    def _kpi_cb(self, msg):
        try:
            data = json.loads(msg.data)
            self.current_distance = data.get('distance', 0)
        except Exception:
            pass

    def _optimize(self):
        try:
            import pandas as pd
        except ImportError:
            self.get_logger().error(
                'pandas manquant: pip3 install pandas --break-system-packages')
            return

        strategy = self._rule_based_strategy()

        # Améliore avec données CSV si disponibles
        if os.path.exists(CSV):
            try:
                df = pd.read_csv(CSV)
                if not df.empty and 'battery' in df.columns:
                    strategy = self._data_driven_strategy(df, strategy)
            except Exception as e:
                self.get_logger().warn(f'CSV erreur: {e}')

        msg = String()
        msg.data = json.dumps(strategy)
        self.strategy_pub.publish(msg)

        advice = String()
        advice.data = strategy.get('advice', 'Continuer la mission')
        self.advice_pub.publish(advice)

        self.get_logger().info(
            f'STRATÉGIE: mode={strategy["mode"]} '
            f'priorité={strategy["priority"]} '
            f'conseil={strategy["advice"]}')

    def _rule_based_strategy(self):
        """Stratégie basée sur règles métier."""
        bat = self.current_battery
        cov = self.current_coverage

        if bat < 10:
            return {
                'mode':     'emergency_dock',
                'priority': 'critical',
                'advice':   'Retour dock immédiat — batterie critique',
                'speed':    0.1,
                'timestamp': time.time()
            }
        elif bat < 20:
            return {
                'mode':     'return_to_dock',
                'priority': 'high',
                'advice':   'Terminer zone actuelle et revenir au dock',
                'speed':    0.2,
                'timestamp': time.time()
            }
        elif cov >= 95:
            return {
                'mode':     'complete',
                'priority': 'low',
                'advice':   'Mission complète — retourner au dock',
                'speed':    0.2,
                'timestamp': time.time()
            }
        elif bat > 70 and cov < 50:
            return {
                'mode':     'full_coverage',
                'priority': 'normal',
                'advice':   'Batterie suffisante — couvrir toute la surface',
                'speed':    0.3,
                'timestamp': time.time()
            }
        elif bat > 40:
            return {
                'mode':     'standard',
                'priority': 'normal',
                'advice':   'Mission standard — continuer la couverture',
                'speed':    0.25,
                'timestamp': time.time()
            }
        else:
            return {
                'mode':     'efficient',
                'priority': 'medium',
                'advice':   'Optimiser la trajectoire — batterie faible',
                'speed':    0.2,
                'timestamp': time.time()
            }

    def _data_driven_strategy(self, df, base_strategy):
        """Améliore la stratégie avec les données historiques."""
        try:
            cols = df.columns.tolist()

            # Calculer efficacité si colonnes disponibles
            if 'cleaned_area' in cols and 'distance' in cols:
                df = df.copy()
                # CORRIGÉ: éviter division par zéro
                df['efficiency'] = df.apply(
                    lambda r: r['cleaned_area'] / r['distance']
                    if r['distance'] > 0.01 else 0, axis=1)
                best = df.loc[df['efficiency'].idxmax()]
                base_strategy['optimal_battery'] = round(
                    float(best.get('battery', 70)), 1)
                base_strategy['optimal_speed']   = round(
                    float(best.get('speed', 0.2)), 3)
                base_strategy['best_efficiency'] = round(
                    float(best['efficiency']), 3)

            # Temps de mission moyen
            if 'timestamp' in cols and len(df) > 1:
                duration = (df['timestamp'].max() -
                            df['timestamp'].min()) / 60.0
                base_strategy['avg_mission_min'] = round(duration, 1)

        except Exception as e:
            self.get_logger().warn(f'Data strategy erreur: {e}')

        return base_strategy


def main(args=None):
    rclpy.init(args=args)
    node = MissionOptimizerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
