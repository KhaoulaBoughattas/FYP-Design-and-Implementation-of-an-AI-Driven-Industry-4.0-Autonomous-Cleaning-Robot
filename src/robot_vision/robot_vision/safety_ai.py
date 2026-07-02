#!/usr/bin/env python3
"""
safety_ai.py — CORRIGÉ
Problèmes corrigés:
  1. Crée sa propre table safety_alerts → utilise safety_events du schema
  2. Publie seulement sur /robot/safety_alert → ajoute /safety_cmd_vel stop
  3. Pas de subscription /human_detected → ajouté
  4. Pas de timer pour prolonged danger (10s) → ajouté
  5. Cooldown 3s trop long pour NFR2 (<200ms) → réduit à 0.2s
"""
import json, time, sqlite3, os
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
from geometry_msgs.msg import Twist

DB = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')


class SafetyAI(Node):

    def __init__(self):
        super().__init__('safety_ai')

        self.human_detected   = False
        self.human_start_time = None
        self.danger_active    = False
        self.last_alert_time  = 0.0

        # Subscribers
        self.create_subscription(
            String, '/vision/detections',
            self._detection_cb, 10)

        # CORRIGÉ: aussi /human_detected (safety_node principal)
        self.create_subscription(
            Bool, '/human_detected',
            self._human_cb, 10)

        # Publishers
        self.alert_pub = self.create_publisher(
            String, '/robot/safety_alert', 10)

        # CORRIGÉ: arrêt robot en cas de danger
        self.stop_pub = self.create_publisher(
            Twist, '/safety_cmd_vel', 10)

        # Check prolonged danger toutes les 0.5s
        self.create_timer(0.5, self._check_prolonged)

        self.get_logger().info('Safety AI démarré ✅')

    def _detection_cb(self, msg):
        try:
            detections = json.loads(msg.data)
            human_found = any(
                d.get('class') == 'person' and
                d.get('confidence', 0) > 0.5
                for d in detections)

            if human_found and not self.human_detected:
                self.human_detected   = True
                self.human_start_time = time.time()
                self._trigger_stop()
                self._save_event('HUMAN_DETECTED_VISION')
                self.get_logger().warn('⚠️ HUMAIN détecté (YOLO)')

            elif not human_found and self.human_detected:
                self.human_detected   = False
                self.danger_active    = False
                self.human_start_time = None
                self._save_event('HUMAN_CLEARED_VISION')
                self.get_logger().info('✅ Zone dégagée')

        except Exception as e:
            self.get_logger().warn(f'Detection erreur: {e}')

    def _human_cb(self, msg):
        """Aussi déclenché par safety_node principal."""
        if msg.data and not self.human_detected:
            self.human_detected   = True
            self.human_start_time = time.time()
            self._trigger_stop()
        elif not msg.data:
            self.human_detected   = False
            self.danger_active    = False
            self.human_start_time = None

    def _check_prolonged(self):
        """FR6: après 10s → danger prolongé."""
        if not self.human_detected or not self.human_start_time:
            return

        duration = time.time() - self.human_start_time

        # Continuer à stopper le robot
        self._trigger_stop()

        if duration >= 10.0 and not self.danger_active:
            self.danger_active = True
            alert = {
                'alert':      'PROLONGED_DANGER',
                'duration':   round(duration, 1),
                'action':     'RED_BLINK_BUZZER_ON',
                'timestamp':  time.time()
            }
            msg = String(); msg.data = json.dumps(alert)
            self.alert_pub.publish(msg)
            self._save_event('PROLONGED_DANGER',
                             duration=duration)
            self.get_logger().error(
                f'🚨 DANGER PROLONGÉ: {duration:.0f}s')

    def _trigger_stop(self):
        """Arrêt immédiat robot (<200ms — NFR2)."""
        now = time.time()
        # CORRIGÉ: cooldown réduit à 0.2s pour NFR2
        if now - self.last_alert_time < 0.2:
            return
        self.last_alert_time = now

        # Arrêt robot
        stop = Twist()
        self.stop_pub.publish(stop)

        # Alerte
        alert = {
            'alert':      'HUMAN_DETECTED',
            'action':     'STOP_ROBOT',
            'timestamp':  now
        }
        msg = String(); msg.data = json.dumps(alert)
        self.alert_pub.publish(msg)

    def _save_event(self, event_type, duration=0.0):
        try:
            conn = sqlite3.connect(DB)
            # CORRIGÉ: utilise safety_events (pas safety_alerts)
            conn.execute("""
                INSERT INTO safety_events
                (timestamp, event_type, duration_sec)
                VALUES(?,?,?)""",
                (time.time(), event_type, duration))
            conn.commit(); conn.close()
        except Exception as e:
            self.get_logger().warn(f'DB erreur: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = SafetyAI()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
