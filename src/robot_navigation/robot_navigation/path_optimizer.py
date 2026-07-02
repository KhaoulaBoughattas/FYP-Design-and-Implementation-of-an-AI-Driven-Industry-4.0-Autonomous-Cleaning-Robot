#!/usr/bin/env python3

"""
path_optimizer.py

AI Path Optimization
"""

import json

import rclpy
from rclpy.node import Node

from std_msgs.msg import String


class PathOptimizer(Node):

    def __init__(self):

        super().__init__('path_optimizer')

        self.subscription = self.create_subscription(
            String,
            '/ai/predicted_zones',
            self.zone_callback,
            10
        )

        self.publisher_ = self.create_publisher(
            String,
            '/robot/optimized_path',
            10
        )

        self.get_logger().info(
            "AI Path Optimizer Started"
        )

    # =========================================

    def zone_callback(self, msg):

        try:

            zones = eval(msg.data)

            optimized_path = []

            for zone in zones:

                optimized_path.append({

                    "target_x": zone["x"],

                    "target_y": zone["y"],

                    "speed": 0.5
                })

            path_msg = String()

            path_msg.data = json.dumps(
                optimized_path
            )

            self.publisher_.publish(
                path_msg
            )

            self.get_logger().info(
                f"Optimized Path: {optimized_path}"
            )

        except Exception as e:

            self.get_logger().error(
                str(e)
            )


# =============================================

def main(args=None):

    rclpy.init(args=args)

    node = PathOptimizer()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()
