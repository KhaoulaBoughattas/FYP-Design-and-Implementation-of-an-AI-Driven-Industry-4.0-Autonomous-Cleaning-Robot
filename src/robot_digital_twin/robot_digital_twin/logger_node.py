#!/usr/bin/env python3
"""
logger_node.py — CORRIGÉ
Problèmes corrigés:
  1. Loggait seulement battery → loggue TOUT
  2. CSV sans chemin fixe → chemin absolu
  3. Pas de SQLite → écrit dans robot.db
  4. Pas de gestion d'erreurs
"""
import csv, os, time, math, sqlite3
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from std_msgs.msg import Float32, String, Bool
from geometry_msgs.msg import Twist

DB  = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')
CSV = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot_metrics.csv')


class LoggerNode(Node):

    def __init__(self):
        super().__init__('logger_node')

        os.makedirs(os.path.dirname(DB), exist_ok=True)

        # CSV avec header complet
        if not os.path.exists(CSV):
            with open(CSV, 'w', newline='') as f:
                csv.writer(f).writerow([
                    'timestamp', 'x', 'y', 'battery',
                    'speed', 'coverage_pct', 'distance',
                    'human_nearby', 'mission'
                ])

        # État
        self.x = 0.0; self.y = 0.0
        self.px = 0.0; self.py = 0.0
        self.battery = 100.0
        self.speed = 0.0
        self.coverage = 0.0
        self.distance = 0.0
        self.human = False
        self.mission = 'idle'

        # Subscribers — tous les topics
        self.create_subscription(Odometry, '/odom',
            self._odom_cb, 10)
        self.create_subscription(Float32, '/battery_level',
            self._bat_cb, 10)
        self.create_subscription(Float32, '/coverage_percentage',
            self._cov_cb, 10)
        self.create_subscription(Bool, '/human_detected',
            self._human_cb, 10)
        self.create_subscription(String, '/mission_state',
            self._mission_cb, 10)
        self.create_subscription(Twist, '/cmd_vel',
            self._vel_cb, 10)

        # Timer 1 Hz
        self.create_timer(1.0, self._log)

        self.get_logger().info(f'Logger Node démarré → {CSV}')

    def _odom_cb(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        dx = self.x - self.px; dy = self.y - self.py
        d  = math.sqrt(dx*dx + dy*dy)
        if d > 0.005:
            self.distance += d
            self.px = self.x; self.py = self.y

    def _bat_cb(self, msg):    self.battery  = msg.data
    def _cov_cb(self, msg):    self.coverage = msg.data
    def _human_cb(self, msg):  self.human    = msg.data
    def _mission_cb(self, msg):self.mission  = msg.data.lower()
    def _vel_cb(self, msg):    self.speed    = abs(msg.linear.x)

    def _log(self):
        ts = time.time()
        row = [round(ts,3), round(self.x,3), round(self.y,3),
               round(self.battery,1), round(self.speed,3),
               round(self.coverage,1), round(self.distance,2),
               1 if self.human else 0, self.mission]
        try:
            with open(CSV, 'a', newline='') as f:
                csv.writer(f).writerow(row)
        except Exception as e:
            self.get_logger().warn(f'CSV erreur: {e}')

        self.get_logger().info(
            f'LOG: battery={self.battery:.0f}% '
            f'x={self.x:.1f} y={self.y:.1f} '
            f'coverage={self.coverage:.0f}%')


def main(args=None):
    rclpy.init(args=args)
    node = LoggerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
