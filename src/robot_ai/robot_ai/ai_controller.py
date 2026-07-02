#!/usr/bin/env python3
"""
ai_controller.py — CORRIGÉ
Problèmes corrigés:
  1. min(msg.ranges) crash si ranges contient inf/nan
  2. Publie sur /cmd_vel directement (conflit avec Nav2 et mux)
     → publie sur /nav_cmd_vel (entrée du cmd_vel_mux)
  3. Pas de zones avant/droite/gauche → segmenté correctement
  4. Pas de log de la distance minimale réelle
  5. Pas de gestion des ranges vides
"""
import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist


class AIControllerNode(Node):

    def __init__(self):
        super().__init__('ai_controller_node')

        # Paramètres
        self.STOP_DIST   = 0.5   # m — arrêt si obstacle < 0.5m
        self.SLOW_DIST   = 1.0   # m — ralentir si obstacle < 1.0m
        self.FWD_SPEED   = 0.20  # m/s vitesse normale
        self.SLOW_SPEED  = 0.10  # m/s vitesse réduite
        self.TURN_SPEED  = 0.4   # rad/s vitesse rotation

        self.create_subscription(
            LaserScan, '/scan', self._scan_cb, 10)

        # CORRIGÉ: publie sur /nav_cmd_vel (pas /cmd_vel)
        # pour passer par le cmd_vel_mux correctement
        self.cmd_pub = self.create_publisher(
            Twist, '/nav_cmd_vel', 10)

        self.get_logger().info('AI Controller démarré ✅')
        self.get_logger().info(
            'Publie sur /nav_cmd_vel → cmd_vel_mux')

    def _scan_cb(self, msg):
        ranges = msg.ranges
        if not ranges:
            return

        n = len(ranges)
        if n == 0:
            return

        # CORRIGÉ: remplacer inf/nan par range_max
        rmax = msg.range_max if msg.range_max > 0 else 10.0
        clean = [r if math.isfinite(r) and
                      msg.range_min <= r <= rmax
                 else rmax
                 for r in ranges]

        # Segmenter le scan en 3 zones
        # Avant: indices centraux (±30°)
        front_deg = 30
        front_idx = int(front_deg * n / 360)
        front_l = clean[:front_idx]
        front_r = clean[n-front_idx:]
        front   = front_l + front_r

        # Gauche: 60°..120°
        left_start = int(60  * n / 360)
        left_end   = int(120 * n / 360)
        left  = clean[left_start:left_end]

        # Droite: 240°..300°
        right_start = int(240 * n / 360)
        right_end   = int(300 * n / 360)
        right = clean[right_start:right_end]

        # CORRIGÉ: min() sur listes non vides uniquement
        min_front = min(front) if front else rmax
        min_left  = min(left)  if left  else rmax
        min_right = min(right) if right else rmax

        cmd = Twist()

        if min_front < self.STOP_DIST:
            # Obstacle devant → tourner vers le côté libre
            cmd.linear.x  = 0.0
            if min_left > min_right:
                cmd.angular.z =  self.TURN_SPEED   # gauche
            else:
                cmd.angular.z = -self.TURN_SPEED   # droite
            self.get_logger().warn(
                f'⛔ Obstacle avant {min_front:.2f}m → rotation')

        elif min_front < self.SLOW_DIST:
            # Obstacle proche → ralentir
            cmd.linear.x  = self.SLOW_SPEED
            cmd.angular.z = 0.0
            self.get_logger().info(
                f'⚠️  Obstacle proche {min_front:.2f}m → ralenti')

        else:
            # Voie libre → avancer
            cmd.linear.x  = self.FWD_SPEED
            cmd.angular.z = 0.0
            self.get_logger().debug(
                f'✅ Libre {min_front:.2f}m → avance')

        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = AIControllerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
