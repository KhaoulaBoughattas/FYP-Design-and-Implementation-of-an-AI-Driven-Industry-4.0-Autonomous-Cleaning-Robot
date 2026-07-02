#!/usr/bin/env python3

import os
import cv2
import sqlite3
import numpy as np
import matplotlib.pyplot as plt

import rclpy
from rclpy.node import Node

from std_msgs.msg import String


class HeatmapGenerator(Node):

    def __init__(self):

        super().__init__('heatmap_generator')

        self.db_path = os.path.expanduser(
            "~/cleaning_robot_ws/ai_data/robot.db"
        )

        self.subscription = self.create_subscription(
            String,
            '/vision/detections',
            self.detection_callback,
            10
        )

        self.get_logger().info(
            "AI Heatmap Generator Started"
        )

    # =====================================

    def detection_callback(self, msg):

        try:

            self.generate_heatmap()

        except Exception as e:

            self.get_logger().error(str(e))

    # =====================================

    def generate_heatmap(self):

        conn = sqlite3.connect(self.db_path)

        cursor = conn.cursor()

        cursor.execute("""
        SELECT x, y
        FROM heatmap_data
        """)

        rows = cursor.fetchall()

        conn.close()

        if len(rows) == 0:
            return

        x = [row[0] for row in rows]
        y = [row[1] for row in rows]

        heatmap, xedges, yedges = np.histogram2d(
            x,
            y,
            bins=(50, 50)
        )

        plt.clf()

        plt.imshow(
            heatmap.T,
            origin='lower',
            cmap='hot'
        )

        plt.colorbar()

        plt.title(
            "Industrial Waste Heatmap"
        )

        plt.xlabel("X Position")

        plt.ylabel("Y Position")

        plt.pause(0.01)


def main(args=None):

    rclpy.init(args=args)

    node = HeatmapGenerator()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()
