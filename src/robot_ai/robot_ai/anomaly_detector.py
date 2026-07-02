#!/usr/bin/env python3
"""
anomaly_detector.py — CORRIGÉ
Problèmes corrigés:
  1. joblib.load() au niveau module → crash si pkl absent → déplacé dans __init__
  2. Pas de génération automatique de données d'entraînement
  3. Pas de sauvegarde dans maintenance_predictions
  4. Pas de publication /anomaly_score
"""
import os, time, json, sqlite3
import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32

DB         = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')
MODEL_PATH = os.path.expanduser('~/cleaning_robot_ws/ai_data/anomaly_model.pkl')


class AnomalyDetectorNode(Node):

    def __init__(self):
        super().__init__('anomaly_detector_node')

        # CORRIGÉ: import et chargement dans __init__ (pas au niveau module)
        try:
            import joblib
            from sklearn.ensemble import IsolationForest
            from sklearn.preprocessing import StandardScaler
            self.joblib = joblib
            self.IsolationForest = IsolationForest
            self.StandardScaler = StandardScaler
        except ImportError as e:
            self.get_logger().error(
                f'Dépendance manquante: {e}\n'
                'pip3 install scikit-learn joblib --break-system-packages')
            return

        # CORRIGÉ: charge ou entraîne le modèle ici
        self.model  = None
        self.scaler = None
        self._load_or_train()

        # Publishers
        self.alert_pub = self.create_publisher(
            String, '/maintenance_alert', 10)
        self.score_pub = self.create_publisher(
            Float32, '/anomaly_score', 10)

        # Check toutes les 30s
        self.create_timer(30.0, self._check)

        self.get_logger().info('Anomaly Detector démarré ✅')

    def _load_or_train(self):
        """Charge le modèle existant ou entraîne sur les données."""
        if os.path.exists(MODEL_PATH):
            try:
                data = self.joblib.load(MODEL_PATH)
                self.model  = data['model']
                self.scaler = data['scaler']
                self.get_logger().info('Modèle anomalie chargé ✅')
                return
            except Exception as e:
                self.get_logger().warn(f'Erreur chargement modèle: {e}')

        self._train()

    def _train(self):
        """Entraîne sur les données CSV ou génère des données synthétiques."""
        import pandas as pd
        csv_path = os.path.expanduser(
            '~/cleaning_robot_ws/ai_data/robot_dataset.csv')

        if os.path.exists(csv_path):
            try:
                df = pd.read_csv(csv_path)
                cols = [c for c in
                    ['battery','speed','coverage_pct','distance']
                    if c in df.columns]
                if len(df) > 10 and cols:
                    X = df[cols].dropna().values
                    self.get_logger().info(
                        f'Entraînement sur {len(X)} lignes CSV...')
                else:
                    X = self._synthetic_data()
            except Exception:
                X = self._synthetic_data()
        else:
            X = self._synthetic_data()

        self.scaler = self.StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        self.model = self.IsolationForest(
            contamination=0.05, n_estimators=100, random_state=42)
        self.model.fit(X_scaled)

        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        self.joblib.dump(
            {'model': self.model, 'scaler': self.scaler}, MODEL_PATH)
        self.get_logger().info('Modèle entraîné et sauvegardé ✅')

    def _synthetic_data(self):
        """Données synthétiques si CSV vide."""
        self.get_logger().warn(
            'CSV vide — génération données synthétiques')
        np.random.seed(42)
        n = 500
        return np.column_stack([
            np.clip(np.random.normal(70, 20, n), 5, 100),  # battery
            np.clip(np.random.normal(0.2, 0.1, n), 0, 0.5),  # speed
            np.clip(np.random.normal(40, 20, n), 0, 100),  # coverage
            np.abs(np.random.normal(30, 20, n)),  # distance
        ])

    def _check(self):
        """Lit les dernières métriques DB et calcule le score d'anomalie."""
        if self.model is None:
            return
        try:
            conn = sqlite3.connect(DB)
            import pandas as pd
            df = pd.read_sql("""
                SELECT battery, speed, coverage_pct, distance
                FROM robot_metrics
                ORDER BY timestamp DESC LIMIT 50
            """, conn)
            conn.close()
        except Exception as e:
            self.get_logger().warn(f'DB erreur: {e}')
            return

        if df.empty:
            return

        try:
            X = df.fillna(0).values
            X_scaled = self.scaler.transform(X)
            # scores négatifs = anomalies
            raw = self.model.decision_function(X_scaled)
            # converti en 0..1 (1 = très anormal)
            score = float(np.clip(-raw.mean() * 2, 0, 1))
        except Exception as e:
            self.get_logger().warn(f'Scoring erreur: {e}')
            return

        # Publie le score
        s_msg = Float32(); s_msg.data = score
        self.score_pub.publish(s_msg)

        self.get_logger().info(f'Anomaly score: {score:.3f}')

        # Alerte si score élevé
        if score > 0.5:
            sev = 'CRITICAL' if score > 0.75 else 'WARNING'
            comp = self._identify_component(df)
            rec  = self._recommendation(score)

            alert = {
                'type': 'MAINTENANCE_ALERT',
                'severity': sev,
                'score': round(score, 3),
                'component': comp,
                'recommendation': rec,
                'timestamp': time.time()
            }
            msg = String(); msg.data = json.dumps(alert)
            self.alert_pub.publish(msg)

            self._save_prediction(score, comp, rec, sev)
            self.get_logger().warn(
                f'🔧 {sev}: {comp} — {rec}')

    def _identify_component(self, df):
        if 'battery' in df.columns and df['battery'].mean() < 20:
            return 'battery'
        if 'speed' in df.columns and df['speed'].std() > 0.3:
            return 'motor'
        return 'system'

    def _recommendation(self, score):
        if score > 0.75:
            return 'Inspection immédiate requise'
        if score > 0.5:
            return 'Vérifier moteurs et batterie'
        return 'Surveiller le système'

    def _save_prediction(self, score, comp, rec, status):
        try:
            health = round(max(0, (1 - score) * 100), 1)
            conn = sqlite3.connect(DB)
            conn.execute("""
                INSERT INTO maintenance_predictions
                (timestamp,component,anomaly_score,
                 health_score,recommendation,status)
                VALUES(?,?,?,?,?,?)""",
                (time.time(), comp, round(score,3),
                 health, rec, status))
            conn.commit(); conn.close()
        except Exception as e:
            self.get_logger().warn(f'Save prediction erreur: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = AnomalyDetectorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
