#!/usr/bin/env python3

"""
digital_twin_node.py

Industrial Digital Twin System
- Real-time robot state
- KPI computation
- Session tracking
- Safety monitoring
- MQTT/Cloud ready
"""

import json
import math
import time
import sqlite3
import os
import datetime

import rclpy
from rclpy.node import Node

from nav_msgs.msg import Odometry
from std_msgs.msg import String, Float32, Bool
from geometry_msgs.msg import Twist

DB = os.path.expanduser(
    '~/cleaning_robot_ws/ai_data/robot.db'
)


class DigitalTwinNode(Node):

    def __init__(self):

        super().__init__('digital_twin_node')

        # ==================================================
        # ROBOT STATE
        # ==================================================

        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0

        self.speed = 0.0
        self.angular_vel = 0.0

        self.battery = 100.0

        self.mission = 'idle'

        self.spray = False

        self.liquid = 100.0

        self.coverage = 0.0

        self.human = False

        self.distance = 0.0

        self.path = []

        self.last_x = 0.0
        self.last_y = 0.0

        self.session_id = None
        self.session_battery = 100.0

        self.start_time = time.time()

        # ==================================================
        # SUBSCRIBERS
        # ==================================================

        self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        self.create_subscription(
            Twist,
            '/cmd_vel',
            self.velocity_callback,
            10
        )

        self.create_subscription(
            Float32,
            '/battery_level',
            self.battery_callback,
            10
        )

        self.create_subscription(
            String,
            '/mission_state',
            self.mission_callback,
            10
        )

        self.create_subscription(
            Bool,
            '/spray_active',
            self.spray_callback,
            10
        )

        self.create_subscription(
            Float32,
            '/liquid_level',
            self.liquid_callback,
            10
        )

        self.create_subscription(
            Float32,
            '/coverage_percentage',
            self.coverage_callback,
            10
        )

        self.create_subscription(
            Bool,
            '/human_detected',
            self.human_callback,
            10
        )

        # ==================================================
        # PUBLISHERS
        # ==================================================

        self.state_pub = self.create_publisher(
            String,
            '/digital_twin/state',
            10
        )

        self.kpi_pub = self.create_publisher(
            String,
            '/digital_twin/kpi',
            10
        )

        # ==================================================
        # TIMERS
        # ==================================================

        self.create_timer(
            1.0,
            self.publish_state
        )

        self.create_timer(
            2.0,
            self.save_to_database
        )

        self.create_timer(
            60.0,
            self.update_daily_kpi
        )

        self.get_logger().info(
            'Industrial Digital Twin Started'
        )

    # ======================================================
    # CALLBACKS
    # ======================================================

    def odom_callback(self, msg):

        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y

        q = msg.pose.pose.orientation

        self.theta = math.atan2(
            2 * (q.w * q.z + q.x * q.y),
            1 - 2 * (q.y ** 2 + q.z ** 2)
        )

        dx = self.x - self.last_x
        dy = self.y - self.last_y

        distance_increment = math.sqrt(
            dx * dx + dy * dy
        )

        if distance_increment > 0.01:

            self.distance += distance_increment

            self.last_x = self.x
            self.last_y = self.y

            self.path.append({
                "x": round(self.x, 2),
                "y": round(self.y, 2)
            })

            if len(self.path) > 1000:
                self.path.pop(0)

    def velocity_callback(self, msg):

        self.speed = abs(msg.linear.x)

        self.angular_vel = abs(msg.angular.z)

    def battery_callback(self, msg):

        self.battery = msg.data

    def mission_callback(self, msg):

        previous = self.mission

        self.mission = msg.data.lower()

        if self.mission == 'cleaning' and previous != 'cleaning':

            self.start_session()

        elif self.mission in ['idle', 'charging'] \
                and previous == 'cleaning':

            self.end_session()

    def spray_callback(self, msg):

        self.spray = msg.data

    def liquid_callback(self, msg):

        self.liquid = msg.data

    def coverage_callback(self, msg):

        self.coverage = msg.data

    def human_callback(self, msg):

        self.human = msg.data

        if msg.data:

            self.save_safety_event(
                "HUMAN_DETECTED"
            )

    # ======================================================
    # PUBLISH DIGITAL TWIN
    # ======================================================

    def publish_state(self):

        state = {

            "timestamp": time.time(),

            "robot": {

                "x": round(self.x, 3),
                "y": round(self.y, 3),
                "theta": round(self.theta, 3),

                "speed": round(self.speed, 2),

                "angular_velocity":
                    round(self.angular_vel, 2),

                "battery":
                    round(self.battery, 1),

                "mission":
                    self.mission,

                "spray_active":
                    self.spray,

                "liquid_level":
                    round(self.liquid, 1),

                "coverage":
                    round(self.coverage, 1),

                "human_detected":
                    self.human,

                "distance":
                    round(self.distance, 2),

                "cleaned_area":
                    round(self.distance * 0.4, 2)
            },

            "path": self.path[-100:]
        }

        msg = String()

        msg.data = json.dumps(state)

        self.state_pub.publish(msg)

        # ==========================================
        # KPI MESSAGE
        # ==========================================

        kpi = {

            "battery": round(self.battery, 1),

            "coverage": round(self.coverage, 1),

            "distance": round(self.distance, 2),

            "mission": self.mission,

            "timestamp": time.time()
        }

        kpi_msg = String()

        kpi_msg.data = json.dumps(kpi)

        self.kpi_pub.publish(kpi_msg)

        self.get_logger().info(
            f'BAT={self.battery:.0f}% '
            f'COV={self.coverage:.0f}% '
            f'DIST={self.distance:.1f}m'
        )

    # ======================================================
    # DATABASE
    # ======================================================

    def save_to_database(self):

        try:

            conn = sqlite3.connect(DB)

            conn.execute("""
            INSERT INTO robot_metrics
            (
                timestamp,
                x,
                y,
                theta,
                battery,
                mission,
                speed,
                angular_vel,
                spray_active,
                liquid_level,
                coverage_pct,
                distance,
                human_nearby
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (

                time.time(),

                self.x,
                self.y,
                self.theta,

                self.battery,

                self.mission,

                self.speed,

                self.angular_vel,

                1 if self.spray else 0,

                self.liquid,

                self.coverage,

                self.distance,

                1 if self.human else 0
            ))

            conn.commit()

            conn.close()

        except Exception as e:

            self.get_logger().error(
                f'Database Error: {e}'
            )

    # ======================================================
    # SAFETY EVENTS
    # ======================================================

    def save_safety_event(self, event_type):

        try:

            conn = sqlite3.connect(DB)

            conn.execute("""
            INSERT INTO safety_events
            (
                timestamp,
                event_type,
                robot_x,
                robot_y
            )
            VALUES (?, ?, ?, ?)
            """, (

                time.time(),
                event_type,
                self.x,
                self.y
            ))

            conn.commit()

            conn.close()

        except Exception as e:

            self.get_logger().error(
                f'Safety Event Error: {e}'
            )

    # ======================================================
    # MISSION SESSION
    # ======================================================

    def start_session(self):

        try:

            conn = sqlite3.connect(DB)

            cursor = conn.cursor()

            cursor.execute("""
            INSERT INTO mission_sessions
            (
                start_time,
                status
            )
            VALUES (?, ?)
            """, (

                time.time(),
                'running'
            ))

            self.session_id = cursor.lastrowid

            self.session_battery = self.battery

            conn.commit()

            conn.close()

            self.get_logger().info(
                f'Session #{self.session_id} started'
            )

        except Exception as e:

            self.get_logger().error(
                f'Session Start Error: {e}'
            )

    def end_session(self):

        if self.session_id is None:
            return

        try:

            conn = sqlite3.connect(DB)

            conn.execute("""
            UPDATE mission_sessions
            SET
                end_time=?,
                total_distance=?,
                coverage_pct=?,
                battery_used=?,
                status='completed'
            WHERE id=?
            """, (

                time.time(),

                self.distance,

                self.coverage,

                self.session_battery - self.battery,

                self.session_id
            ))

            conn.commit()

            conn.close()

            self.get_logger().info(
                f'Session #{self.session_id} completed'
            )

            self.session_id = None

        except Exception as e:

            self.get_logger().error(
                f'Session End Error: {e}'
            )

    # ======================================================
    # KPI AGGREGATION
    # ======================================================

    def update_daily_kpi(self):

        today = datetime.date.today().isoformat()

        try:

            conn = sqlite3.connect(DB)

            row = conn.execute("""
            SELECT
                AVG(coverage_pct),
                MAX(distance),
                SUM(human_nearby),
                COUNT(*) / 3600.0
            FROM robot_metrics
            WHERE date(timestamp,'unixepoch')=?
            """, (

                today,
            )).fetchone()

            if row:

                conn.execute("""
                INSERT OR REPLACE INTO kpi_daily
                (
                    date,
                    avg_coverage,
                    total_distance,
                    alerts_total,
                    uptime_hours
                )
                VALUES (?, ?, ?, ?, ?)
                """, (

                    today,

                    round(row[0] or 0, 1),

                    round(row[1] or 0, 2),

                    row[2] or 0,

                    round(row[3] or 0, 2)
                ))

                conn.commit()

            conn.close()

        except Exception as e:

            self.get_logger().error(
                f'KPI Error: {e}'
            )


# ==========================================================
# MAIN
# ==========================================================

def main(args=None):

    rclpy.init(args=args)

    node = DigitalTwinNode()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':

    main()
