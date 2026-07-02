#!/usr/bin/env python3
"""
cloud_digital_twin.py — Phase: Cloud Digital Twin
Option A (local/free): Eclipse Ditto
Option B (cloud): AWS IoT TwinMaker

Synchronise l'état du robot vers le cloud en temps réel.
Run: python3 cloud_digital_twin.py --mode ditto
     python3 cloud_digital_twin.py --mode aws
"""
import json, time, os, sys, argparse, threading
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32, Bool

DB = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')

# ── Config Eclipse Ditto (local) ─────────────────────────────
DITTO_URL      = 'http://localhost:8080'
DITTO_USER     = 'ditto'
DITTO_PASSWORD = 'ditto'
THING_ID       = 'leoni:robot-01'

# ── Config AWS IoT ───────────────────────────────────────────
AWS_ENDPOINT   = 'YOUR_AWS_ENDPOINT.iot.eu-west-1.amazonaws.com'
AWS_CERT       = os.path.expanduser('~/certs/robot.cert.pem')
AWS_KEY        = os.path.expanduser('~/certs/robot.private.key')
AWS_CA         = os.path.expanduser('~/certs/AmazonRootCA1.pem')
AWS_THING_NAME = 'leoni_robot_01'


class CloudDigitalTwin(Node):

    def __init__(self, mode='ditto'):
        super().__init__('cloud_digital_twin')
        self.mode = mode

        # État robot
        self.state = {
            'x': 0.0, 'y': 0.0, 'theta': 0.0,
            'battery': 100.0, 'mission': 'idle',
            'speed': 0.0, 'coverage_pct': 0.0,
            'human_nearby': False, 'spray_active': False,
            'distance_traveled': 0.0, 'cleaned_area': 0.0,
            'anomaly_score': 0.0, 'timestamp': time.time()
        }

        # Initialiser connexion cloud
        self.cloud_ok = False
        if mode == 'ditto':
            self._init_ditto()
        elif mode == 'aws':
            self._init_aws()
        else:
            self.get_logger().error(f'Mode inconnu: {mode}')
            return

        # Subscribers ROS2
        self.create_subscription(
            String, '/digital_twin/state',
            self._state_cb, 10)
        self.create_subscription(
            Float32, '/anomaly_score',
            self._anomaly_cb, 10)
        self.create_subscription(
            String, '/waste_alert',
            self._waste_cb, 10)
        self.create_subscription(
            String, '/maintenance_alert',
            self._maint_cb, 10)

        # Sync vers cloud toutes les 5s
        self.create_timer(5.0, self._sync_to_cloud)
        # Sync KPI toutes les 60s
        self.create_timer(60.0, self._sync_kpi)

        self.get_logger().info(
            f'Cloud Digital Twin démarré — mode: {mode} ✅')

    # ── Eclipse Ditto ─────────────────────────────────────────
    def _init_ditto(self):
        """Initialise la connexion Eclipse Ditto."""
        try:
            import requests
            from requests.auth import HTTPBasicAuth
            self.requests = requests
            self.ditto_auth = HTTPBasicAuth(
                DITTO_USER, DITTO_PASSWORD)

            # Créer le Thing dans Ditto
            thing_def = {
                'thingId': THING_ID,
                'attributes': {
                    'manufacturer': 'Leoni',
                    'model':        'CleaningRobot-v1',
                    'location':     'Factory-Hall-1'
                },
                'features': {
                    'position': {
                        'properties': {
                            'x': 0.0, 'y': 0.0, 'theta': 0.0
                        }
                    },
                    'battery': {
                        'properties': {'level': 100.0}
                    },
                    'mission': {
                        'properties': {'state': 'idle'}
                    },
                    'cleaning': {
                        'properties': {
                            'coverage_pct': 0.0,
                            'distance': 0.0,
                            'area': 0.0
                        }
                    },
                    'ai': {
                        'properties': {
                            'anomaly_score': 0.0,
                            'health': 100.0
                        }
                    }
                }
            }

            r = requests.put(
                f'{DITTO_URL}/api/2/things/{THING_ID}',
                json=thing_def,
                auth=self.ditto_auth,
                headers={'Content-Type': 'application/json'},
                timeout=5)

            if r.status_code in (200, 201, 204):
                self.cloud_ok = True
                self.get_logger().info(
                    f'✅ Ditto Thing créé: {THING_ID}')
            else:
                self.get_logger().warn(
                    f'Ditto HTTP {r.status_code}: {r.text[:100]}')

        except Exception as e:
            self.get_logger().warn(
                f'Ditto non disponible: {e}\n'
                'Installer: bash install_ditto.sh')

    def _update_ditto_feature(self, feature, props):
        """Met à jour une feature Eclipse Ditto."""
        if not self.cloud_ok:
            return
        try:
            url = (f'{DITTO_URL}/api/2/things/{THING_ID}'
                   f'/features/{feature}/properties')
            self.requests.put(
                url, json=props,
                auth=self.ditto_auth,
                headers={'Content-Type': 'application/json'},
                timeout=3)
        except Exception as e:
            self.get_logger().warn(f'Ditto update erreur: {e}')

    # ── AWS IoT ───────────────────────────────────────────────
    def _init_aws(self):
        """Initialise la connexion AWS IoT."""
        try:
            import boto3
            self.boto3 = boto3

            # Vérifier que les certificats existent
            if not all(os.path.exists(f) for f in
                       [AWS_CERT, AWS_KEY, AWS_CA]):
                self.get_logger().warn(
                    'Certificats AWS manquants!\n'
                    f'Créer: ~/certs/ avec:\n'
                    f'  {AWS_CERT}\n'
                    f'  {AWS_KEY}\n'
                    f'  {AWS_CA}')
                return

            # Client IoT Data
            self.iot_client = boto3.client(
                'iot-data',
                region_name='eu-west-1',
                aws_access_key_id=os.environ.get(
                    'AWS_ACCESS_KEY_ID'),
                aws_secret_access_key=os.environ.get(
                    'AWS_SECRET_ACCESS_KEY'))
            self.cloud_ok = True
            self.get_logger().info(
                f'✅ AWS IoT connecté: {AWS_THING_NAME}')

        except Exception as e:
            self.get_logger().warn(
                f'AWS IoT non disponible: {e}\n'
                'pip3 install boto3 --break-system-packages\n'
                'Configurer: AWS_ACCESS_KEY_ID et '
                'AWS_SECRET_ACCESS_KEY')

    def _update_aws_shadow(self, state_dict):
        """Met à jour le Device Shadow AWS IoT."""
        if not self.cloud_ok or self.mode != 'aws':
            return
        try:
            shadow = {
                'state': {
                    'reported': state_dict
                }
            }
            self.iot_client.update_thing_shadow(
                thingName=AWS_THING_NAME,
                payload=json.dumps(shadow))
        except Exception as e:
            self.get_logger().warn(
                f'AWS Shadow update erreur: {e}')

    # ── Callbacks ROS2 ────────────────────────────────────────
    def _state_cb(self, msg):
        try:
            d = json.loads(msg.data)
            self.state.update(d)
        except Exception:
            pass

    def _anomaly_cb(self, msg):
        self.state['anomaly_score'] = round(msg.data, 3)

    def _waste_cb(self, msg):
        """Envoie alerte déchet vers le cloud immédiatement."""
        try:
            data = json.loads(msg.data)
            if self.mode == 'ditto':
                self._update_ditto_feature('waste_alert', {
                    'class':      data.get('class', '?'),
                    'confidence': data.get('confidence', 0),
                    'robot_x':    data.get('robot_x', 0),
                    'robot_y':    data.get('robot_y', 0),
                    'timestamp':  time.time()
                })
            elif self.mode == 'aws':
                self._update_aws_shadow({
                    'last_waste_detection': data})
        except Exception:
            pass

    def _maint_cb(self, msg):
        """Envoie alerte maintenance vers le cloud."""
        try:
            data = json.loads(msg.data)
            if self.mode == 'ditto':
                self._update_ditto_feature('maintenance', {
                    'score':     data.get('score', 0),
                    'severity':  data.get('severity', 'NORMAL'),
                    'component': data.get('component', 'system'),
                    'timestamp': time.time()
                })
            elif self.mode == 'aws':
                self._update_aws_shadow({
                    'maintenance_alert': data})
        except Exception:
            pass

    # ── Sync cloud ────────────────────────────────────────────
    def _sync_to_cloud(self):
        """Synchronise l'état complet vers le cloud."""
        if not self.cloud_ok:
            return

        s = self.state
        ts = time.time()

        if self.mode == 'ditto':
            # Sync toutes les features Ditto
            self._update_ditto_feature('position', {
                'x':     round(s['x'], 3),
                'y':     round(s['y'], 3),
                'theta': round(s.get('theta', 0), 3)
            })
            self._update_ditto_feature('battery', {
                'level': round(s['battery'], 1)
            })
            self._update_ditto_feature('mission', {
                'state':       s['mission'],
                'human_nearby':s.get('human_nearby', False),
                'spray_active':s.get('spray_active', False)
            })
            self._update_ditto_feature('cleaning', {
                'coverage_pct': round(s.get('coverage_pct', 0), 1),
                'distance':     round(s.get('distance_traveled', 0), 2),
                'area':         round(s.get('cleaned_area', 0), 2)
            })
            self._update_ditto_feature('ai', {
                'anomaly_score': round(s.get('anomaly_score', 0), 3),
                'health':        round(
                    max(0, (1 - s.get('anomaly_score', 0)) * 100), 1)
            })

        elif self.mode == 'aws':
            # Sync Device Shadow AWS
            self._update_aws_shadow({
                'position': {
                    'x': round(s['x'], 3),
                    'y': round(s['y'], 3)
                },
                'battery':      round(s['battery'], 1),
                'mission':      s['mission'],
                'coverage_pct': round(s.get('coverage_pct', 0), 1),
                'distance':     round(
                    s.get('distance_traveled', 0), 2),
                'anomaly_score':round(
                    s.get('anomaly_score', 0), 3),
                'timestamp':    ts
            })

        self.get_logger().info(
            f'☁️  Cloud sync: bat={s["battery"]:.0f}% '
            f'cov={s.get("coverage_pct",0):.0f}% '
            f'mission={s["mission"]}')

    def _sync_kpi(self):
        """Sync KPIs journaliers vers le cloud."""
        if not self.cloud_ok:
            return
        try:
            import sqlite3, datetime
            conn  = sqlite3.connect(DB)
            today = datetime.date.today().isoformat()
            r = conn.execute("""
                SELECT * FROM kpi_daily WHERE date=?
            """, (today,)).fetchone()
            conn.close()

            if not r:
                return

            kpi = {
                'date':            r[0],
                'missions_count':  r[1],
                'total_distance':  r[2],
                'avg_coverage':    r[3],
                'waste_total':     r[4],
                'alerts_total':    r[5],
                'uptime_hours':    r[6]
            }

            if self.mode == 'ditto':
                self._update_ditto_feature('kpi_daily', kpi)
            elif self.mode == 'aws':
                self._update_aws_shadow({'kpi_today': kpi})

            self.get_logger().info(
                f'☁️  KPI sync: {today}')

        except Exception as e:
            self.get_logger().warn(f'KPI sync erreur: {e}')


def main(args=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', default='ditto',
                        choices=['ditto', 'aws'],
                        help='ditto=local, aws=cloud')
    parsed, _ = parser.parse_known_args()

    print(f'╔══════════════════════════════════════╗')
    print(f'║  Cloud Digital Twin — mode: {parsed.mode:<8}║')
    print(f'╚══════════════════════════════════════╝')

    rclpy.init(args=args)
    node = CloudDigitalTwin(mode=parsed.mode)
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
