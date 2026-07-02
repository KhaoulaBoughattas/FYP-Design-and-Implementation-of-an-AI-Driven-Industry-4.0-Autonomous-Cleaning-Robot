#!/usr/bin/env python3
"""
mqtt_bridge_node.py — CORRIGÉ
Problèmes corrigés:
  1. Publiait seulement robot/twin → tous les topics ajoutés
  2. Pas de réception commandes MQTT → robot/commands/* ajouté
  3. Pas de reconnexion automatique
  4. Pas de log des topics publiés
"""
import json, time
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32, Bool
from geometry_msgs.msg import Twist

try:
    import paho.mqtt.client as mqtt
    MQTT_OK = True
except ImportError:
    MQTT_OK = False

BROKER = 'localhost'
PORT   = 1883


class MQTTBridgeNode(Node):

    def __init__(self):
        super().__init__('mqtt_bridge_node')

        if not MQTT_OK:
            self.get_logger().error(
                'paho-mqtt manquant!\n'
                'pip3 install paho-mqtt --break-system-packages')
            return

        self.client = mqtt.Client(client_id='leoni_robot')
        self.client.on_connect    = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message    = self._on_message

        try:
            self.client.connect(BROKER, PORT, keepalive=60)
            self.client.loop_start()
        except Exception as e:
            self.get_logger().error(
                f'MQTT connexion échouée: {e}\n'
                'sudo systemctl start mosquitto')

        # ── ROS2 → MQTT (CORRIGÉ: tous les topics) ───────
        self.create_subscription(
            String, '/digital_twin/state',
            lambda m: self._pub('robot/twin', m.data), 10)

        self.create_subscription(          # CORRIGÉ: ajouté
            Float32, '/battery_level',
            lambda m: self._pub('robot/battery',
                json.dumps({'v': round(m.data,1),
                            'ts': time.time()})), 10)

        self.create_subscription(          # CORRIGÉ: ajouté
            Float32, '/coverage_percentage',
            lambda m: self._pub('robot/coverage',
                json.dumps({'v': round(m.data,1),
                            'ts': time.time()})), 10)

        self.create_subscription(          # CORRIGÉ: ajouté
            String, '/mission_state',
            lambda m: self._pub('robot/mission',
                json.dumps({'state': m.data,
                            'ts': time.time()})), 10)

        self.create_subscription(          # CORRIGÉ: ajouté
            Bool, '/human_detected',
            lambda m: self._pub('robot/alerts/human',
                json.dumps({'detected': m.data,
                            'ts': time.time()})), 10)

        self.create_subscription(          # CORRIGÉ: ajouté
            String, '/waste_alert',
            lambda m: self._pub('robot/alerts/waste',
                m.data), 10)

        self.create_subscription(          # CORRIGÉ: ajouté
            String, '/maintenance_alert',
            lambda m: self._pub('robot/alerts/maintenance',
                m.data), 10)

        self.create_subscription(          # CORRIGÉ: ajouté
            Float32, '/anomaly_score',
            lambda m: self._pub('robot/anomaly',
                json.dumps({'score': round(m.data,3),
                            'ts': time.time()})), 10)

        self.create_subscription(          # CORRIGÉ: ajouté
            String, '/digital_twin/kpi',
            lambda m: self._pub('robot/kpi', m.data), 10)

        # ── MQTT → ROS2 (commandes) ───────────────────────
        self.mission_pub = self.create_publisher(
            Bool, '/mission_start', 10)
        self.stop_pub = self.create_publisher(
            Twist, '/safety_cmd_vel', 10)

        self.get_logger().info(
            f'MQTT Bridge démarré → {BROKER}:{PORT} ✅\n'
            'Topics MQTT publiés:\n'
            '  robot/twin       ← /digital_twin/state\n'
            '  robot/battery    ← /battery_level\n'
            '  robot/coverage   ← /coverage_percentage\n'
            '  robot/mission    ← /mission_state\n'
            '  robot/alerts/human ← /human_detected\n'
            '  robot/alerts/waste ← /waste_alert\n'
            '  robot/alerts/maintenance ← /maintenance_alert\n'
            '  robot/anomaly    ← /anomaly_score\n'
            '  robot/kpi        ← /digital_twin/kpi\n'
            'Commandes reçues:\n'
            '  robot/commands/mission → /mission_start\n'
            '  robot/commands/stop   → /safety_cmd_vel')

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.get_logger().info('MQTT connecté ✅')
            client.subscribe('robot/commands/#', qos=1)
        else:
            self.get_logger().error(f'MQTT erreur rc={rc}')

    def _on_disconnect(self, client, userdata, rc):
        self.get_logger().warn('MQTT déconnecté')

    def _on_message(self, client, userdata, msg):
        topic   = msg.topic
        payload = msg.payload.decode('utf-8', errors='ignore')

        if topic == 'robot/commands/mission':
            try:
                data = json.loads(payload)
                cmd = Bool()
                cmd.data = bool(data.get('start', True))
                self.mission_pub.publish(cmd)
                self.get_logger().info(
                    f'Commande mission reçue: {cmd.data}')
            except Exception as e:
                self.get_logger().warn(f'Parse erreur: {e}')

        elif topic == 'robot/commands/stop':
            stop = Twist()
            self.stop_pub.publish(stop)
            self.get_logger().warn('⛔ ARRÊT URGENCE via MQTT')

    def _pub(self, topic, payload, qos=0):
        try:
            self.client.publish(topic, payload, qos=qos)
        except Exception:
            pass


def main(args=None):
    rclpy.init(args=args)
    node = MQTTBridgeNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
