#!/usr/bin/env python3
"""
battery_predictor.py — CORRIGÉ
Problèmes corrigés:
  1. Script standalone → node ROS2
  2. ~ non résolu dans pd.read_csv → os.path.expanduser
  3. Crash si CSV vide ou colonnes manquantes
  4. LinearRegression seulement → ajout prédiction temps restant
  5. Pas de publication ROS2 → publie /battery_prediction
  6. Modèle entraîné à chaque callback → entraîné une seule fois
  7. Pas de sauvegarde modèle → joblib.dump
"""
import os, time, json
import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32
import pandas as pd, os

MODEL_PATH = os.path.expanduser('~/cleaning_robot_ws/ai_data/battery_model.pkl')
csv = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot_dataset.csv')
df = pd.read_csv(csv, on_bad_lines='skip')
df.to_csv(csv, index=False)
print(f'CSV fixed: {len(df)} rows, {len(df.columns)} columns')
print('Columns:', df.columns.tolist())

class BatteryPredictorNode(Node):

    def __init__(self):
        super().__init__('battery_predictor_node')

        self.model  = None
        self.scaler = None
        self.current_battery  = 100.0
        self.current_distance = 0.0
        self.current_speed    = 0.0

        # Entraîner ou charger le modèle
        self._load_or_train()

        # Subscribers
        self.create_subscription(
            Float32, '/battery_level',
            self._bat_cb, 10)
        self.create_subscription(
            String, '/digital_twin/kpi',
            self._kpi_cb, 10)

        # Publishers
        self.pred_pub = self.create_publisher(
            String, '/battery_prediction', 10)

        # Prédire toutes les 10s
        self.create_timer(10.0, self._predict)

        self.get_logger().info('Battery Predictor démarré ✅')

    def _load_or_train(self):
        """Charge le modèle existant ou entraîne."""
        try:
            import joblib
            if os.path.exists(MODEL_PATH):
                data = joblib.load(MODEL_PATH)
                self.model  = data['model']
                self.scaler = data['scaler']
                self.get_logger().info('Modèle batterie chargé ✅')
                return
        except Exception as e:
            self.get_logger().warn(f'Chargement modèle: {e}')

        self._train()

    def _train(self):
        """Entraîne sur CSV ou données synthétiques."""
        try:
            import pandas as pd
            import joblib
            from sklearn.linear_model import LinearRegression
            from sklearn.preprocessing import StandardScaler
            from sklearn.pipeline import Pipeline

            if os.path.exists(CSV):
                df = pd.read_csv(CSV)
                needed = ['distance', 'speed', 'battery']
                available = [c for c in needed if c in df.columns]
                if len(df) > 10 and len(available) >= 2:
                    feat_cols = [c for c in ['distance','speed']
                                 if c in df.columns]
                    X = df[feat_cols].fillna(0).values
                    y = df['battery'].fillna(100).values
                else:
                    X, y = self._synthetic_data()
            else:
                X, y = self._synthetic_data()

            self.scaler = StandardScaler()
            X_sc = self.scaler.fit_transform(X)

            self.model = LinearRegression()
            self.model.fit(X_sc, y)

            os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
            joblib.dump({'model': self.model,
                         'scaler': self.scaler}, MODEL_PATH)
            self.get_logger().info(
                f'Modèle batterie entraîné sur {len(X)} samples ✅')

        except Exception as e:
            self.get_logger().error(f'Entraînement erreur: {e}')

    def _synthetic_data(self):
        """Données synthétiques si CSV absent."""
        self.get_logger().warn(
            'CSV absent — données synthétiques utilisées')
        np.random.seed(42)
        n = 500
        dist  = np.random.uniform(0, 100, n)
        speed = np.random.uniform(0, 0.5, n)
        # Batterie diminue avec la distance
        bat   = np.clip(100 - dist * 0.5 + np.random.normal(0, 5, n),
                        5, 100)
        return np.column_stack([dist, speed]), bat

    def _bat_cb(self, msg):
        self.current_battery = msg.data

    def _kpi_cb(self, msg):
        try:
            data = json.loads(msg.data)
            self.current_distance = data.get('distance', 0)
        except Exception:
            pass

    def _predict(self):
        if self.model is None:
            return
        try:
            X = np.array([[self.current_distance,
                           self.current_speed]])
            X_sc = self.scaler.transform(X)
            predicted_bat = float(self.model.predict(X_sc)[0])
            predicted_bat = max(0, min(100, predicted_bat))

            # Temps restant estimé (linéaire)
            bat_now    = self.current_battery
            drain_rate = max(0.01, (100 - bat_now) /
                             max(1, self.current_distance))
            time_to_20 = (bat_now - 20) / (drain_rate * 60) \
                if drain_rate > 0 and bat_now > 20 else 0

            result = {
                'current_battery':    round(bat_now, 1),
                'predicted_battery':  round(predicted_bat, 1),
                'minutes_to_dock':    round(max(0, time_to_20), 1),
                'current_distance':   round(self.current_distance, 2),
                'needs_charge_soon':  bat_now < 25,
                'timestamp':          time.time()
            }

            msg = String(); msg.data = json.dumps(result)
            self.pred_pub.publish(msg)

            self.get_logger().info(
                f'BAT PRED: actuelle={bat_now:.0f}% '
                f'prédite={predicted_bat:.0f}% '
                f'temps_dock={time_to_20:.0f}min')

        except Exception as e:
            self.get_logger().warn(f'Prédiction erreur: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = BatteryPredictorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
