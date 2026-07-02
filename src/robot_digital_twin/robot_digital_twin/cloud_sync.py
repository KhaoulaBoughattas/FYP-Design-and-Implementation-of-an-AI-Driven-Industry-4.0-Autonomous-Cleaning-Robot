#!/usr/bin/env python3

"""
cloud_sync.py

Cloud + MQTT bridge
Publishes Digital Twin to:
- MQTT broker
- Cloud dashboard
- Industry 4.0 systems
"""

import json
import time

import rclpy
from rclpy.node import Node

from std_msgs.msg import String

import paho.mqtt.client as mqtt

BROKER = "localhost"
PORT = 1883


class CloudSyncNode(Node):

    def __init__(self):

        super().__init__('cloud_sync')

        # ============================================
        # MQTT CLIENT
        # ============================================

        self.client = mqtt.Client()

        self.client.connect(
            BROKER,
            PORT,
            60
        )

        self.client.loop_start()

        # ============================================
        # ROS2 SUBSCRIPTIONS
        # ============================================

        self.create_subscription(
            String,
            '/digital_twin/state',
            self.state_callback,
            10
        )

        self.create_subscription(
            String,
            '/digital_twin/kpi',
            self.kpi_callback,
            10
        )

        self.create_subscription(
            String,
            '/vision/detections',
            self.vision_callback,
            10
        )

        self.get_logger().info(
            'Cloud Sync Started'
        )

    # ==================================================
    # DIGITAL TWIN STATE
    # ==================================================

    def state_callback(self, msg):

        try:

            data = json.loads(msg.data)

            payload = json.dumps({

                "type": "digital_twin",

                "timestamp": time.time(),

                "data": data
            })

            self.client.publish(
                'robot/digital_twin/state',
                payload,
                qos=1
            )

            self.get_logger().info(
                'Twin synced to MQTT'
            )

        except Exception as e:

            self.get_logger().error(
                f'State Sync Error: {e}'
            )

    # ==================================================
    # KPI
    # ==================================================

    def kpi_callback(self, msg):

        try:

            self.client.publish(
                'robot/kpi',
                msg.data,
                qos=1
            )

        except Exception as e:

            self.get_logger().error(
                f'KPI Sync Error: {e}'
            )

    # ==================================================
    # AI VISION
    # ==================================================

    def vision_callback(self, msg):

        try:

            self.client.publish(
                'robot/vision/detections',
                msg.data,
                qos=1
            )

        except Exception as e:

            self.get_logger().error(
                f'Vision Sync Error: {e}'
            )


# ==========================================================
# MAIN
# ==========================================================

def main(args=None):

    rclpy.init(args=args)

    node = CloudSyncNode()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':

    main()
