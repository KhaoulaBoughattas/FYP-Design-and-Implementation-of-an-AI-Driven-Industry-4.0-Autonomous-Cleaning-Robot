#!/usr/bin/env python3
"""
test_autonomous.py — CORRIGÉ
Fix: subprocess.TimeoutExpired crash dans timer callback
→ nav2 check fait avec ros2 node list en thread séparé
"""
import sys, time, subprocess, threading, argparse
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32, Bool
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
import math


class AutonomousTest(Node):

    def __init__(self, duration=120):
        super().__init__('autonomous_test')
        self.duration      = duration
        self.start_time    = time.time()
        self.x = 0.0; self.y = 0.0
        self.start_x = None; self.start_y = None
        self.max_distance  = 0.0
        self.battery       = 100.0
        self.mission       = 'idle'
        self.coverage      = 0.0
        self.mission_started = False

        self.checks = {
            'gazebo_running':    False,
            'robot_spawned':     False,
            'nav2_ready':        False,
            'mission_started':   False,
            'robot_moved':       False,
            'coverage_increased':False,
            'battery_draining':  False,
            'cmd_vel_published': False,
            'no_crash':          True,
        }

        # CORRIGÉ: check nav2 en thread séparé (pas dans callback timer)
        self._nav2_checked = False
        self._nav2_thread  = None

        # Subscribers
        self.create_subscription(Odometry, '/odom',           self._odom_cb,    10)
        self.create_subscription(Float32,  '/battery_level',  self._bat_cb,     10)
        self.create_subscription(String,   '/mission_state',  self._mission_cb, 10)
        self.create_subscription(Float32,  '/coverage_percentage', self._cov_cb, 10)
        self.create_subscription(String,   '/digital_twin/state', self._twin_cb, 10)
        self.create_subscription(Twist,    '/cmd_vel',        self._vel_cb,     10)

        self.mission_pub = self.create_publisher(Bool, '/mission_start', 10)

        self.create_timer(5.0,        self._check)
        self.create_timer(duration,   self._finish)

        self._print_header()

    def _print_header(self):
        print("\n" + "═"*55)
        print("  TEST MOUVEMENT AUTONOME — LEONI ROBOT")
        print("═"*55)
        print(f"  Durée: {self.duration}s  |  Démarrage: {time.strftime('%H:%M:%S')}")
        print("═"*55 + "\n")

    def _odom_cb(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        if self.start_x is None:
            self.start_x = self.x; self.start_y = self.y
            self.checks['robot_spawned'] = True
        dx = self.x - self.start_x; dy = self.y - self.start_y
        d  = math.sqrt(dx*dx + dy*dy)
        if d > self.max_distance: self.max_distance = d
        if d > 0.2:
            self.checks['robot_moved'] = True

    def _bat_cb(self, msg):
        if msg.data < self.battery:
            self.checks['battery_draining'] = True
        self.battery = msg.data

    def _mission_cb(self, msg):
        self.mission = msg.data.lower()
        if self.mission == 'cleaning':
            self.checks['mission_started'] = True
            self.mission_started = True

    def _cov_cb(self, msg):
        if msg.data > 0:
            self.coverage = msg.data
            self.checks['coverage_increased'] = True

    def _twin_cb(self, msg):
        self.checks['gazebo_running'] = True

    def _vel_cb(self, msg):
        if abs(msg.linear.x) > 0.01 or abs(msg.angular.z) > 0.01:
            self.checks['cmd_vel_published'] = True

    def _check_nav2_thread(self):
        """CORRIGÉ: check nav2 dans thread séparé avec timeout long."""
        try:
            result = subprocess.run(
                ['ros2', 'node', 'list'],
                capture_output=True, text=True,
                timeout=10)  # timeout plus long
            if 'bt_navigator' in result.stdout:
                self.checks['nav2_ready'] = True
        except Exception:
            pass  # Ne crash pas si timeout
        self._nav2_thread = None

    def _check(self):
        elapsed = time.time() - self.start_time

        # Démarrer mission après 10s
        if elapsed > 10 and not self.mission_started:
            cmd = Bool(); cmd.data = True
            self.mission_pub.publish(cmd)
            self.get_logger().info('📤 Mission start envoyé')

        # CORRIGÉ: check nav2 en thread séparé (pas bloquant)
        if self._nav2_thread is None:
            self._nav2_thread = threading.Thread(
                target=self._check_nav2_thread, daemon=True)
            self._nav2_thread.start()

        ok    = sum(1 for v in self.checks.values() if v)
        total = len(self.checks)
        print(f"⏱  {elapsed:.0f}s | "
              f"✅ {ok}/{total} | "
              f"Pos:({self.x:.1f},{self.y:.1f}) | "
              f"Dist:{self.max_distance:.2f}m | "
              f"Cov:{self.coverage:.1f}% | "
              f"Bat:{self.battery:.1f}%")

    def _finish(self):
        print("\n" + "═"*55)
        print("  RÉSULTATS DU TEST")
        print("═"*55)

        critical = ['robot_spawned','nav2_ready',
                    'mission_started','robot_moved']
        all_pass = True

        for check, result in self.checks.items():
            icon = "✅" if result else "❌"
            crit = " ← CRITIQUE" if not result and check in critical else ""
            print(f"  {icon} {check.replace('_',' '):<30}{crit}")
            if check in critical and not result:
                all_pass = False

        print("═"*55)
        print(f"\n  Distance max: {self.max_distance:.2f}m")
        print(f"  Couverture:   {self.coverage:.1f}%")
        print(f"  Batterie fin: {self.battery:.1f}%")

        if all_pass:
            print("\n  ✅ ROBOT AUTONOME FONCTIONNE!")
        else:
            print("\n  ❌ PROBLÈMES — Diagnostic:")
            if not self.checks['nav2_ready']:
                print("  → Nav2 non prêt")
                print("    Fix: ros2 launch robot_bringup nav2.launch.py")
            if not self.checks['mission_started']:
                print("  → Mission non démarrée")
                print("    Fix: ros2 topic pub /mission_start "
                      "std_msgs/msg/Bool '{data: true}' --once")
            if not self.checks['robot_moved']:
                print("  → Robot n'a pas bougé")
                print("    Fix: Dans RViz → '2D Pose Estimate'")
                print("         → cliquer sur le dock vert")
                print("         → glisser flèche vers l'EST")
        print("═"*55 + "\n")
        rclpy.shutdown()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--quick', action='store_true', help='60s')
    parser.add_argument('--full',  action='store_true', help='600s')
    args, _ = parser.parse_known_args()

    duration = 60 if args.quick else 600 if args.full else 120

    rclpy.init()
    node = AutonomousTest(duration=duration)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node._finish()
    node.destroy_node()


if __name__ == '__main__':
    main()
