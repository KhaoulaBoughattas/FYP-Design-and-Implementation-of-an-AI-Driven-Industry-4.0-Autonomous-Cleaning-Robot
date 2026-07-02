#!/usr/bin/env python3
"""
vision_tracker.py — CORRIGÉ
Problèmes corrigés:
  1. cv2.imshow() bloque ROS2 → supprimé
  2. Subscribe /image_raw → /camera/image_raw
  3. Pas de subscription /odom pour position robot
  4. Tracé de trajectoire avec matplotlib bloquant → sauvegarde PNG
  5. Publie sur /vision/tracking_info
"""
import os, cv2, json, time, math
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from nav_msgs.msg import Odometry
from cv_bridge import CvBridge

IMG_DIR = os.path.expanduser('~/cleaning_robot_ws/ai_data/tracking/')


class VisionTracker(Node):

    def __init__(self):
        super().__init__('vision_tracker')

        os.makedirs(IMG_DIR, exist_ok=True)
        self.bridge    = CvBridge()
        self.robot_x   = 0.0
        self.robot_y   = 0.0
        self.trajectory = []
        self.frame_count = 0
        self.tracked_objects = {}

        # CORRIGÉ: /camera/image_raw
        self.create_subscription(
            Image, '/camera/image_raw',
            self._image_cb, 10)

        # Position robot
        self.create_subscription(
            Odometry, '/odom',
            self._odom_cb, 10)

        self.pub = self.create_publisher(
            String, '/vision/tracking_info', 10)

        # Sauvegarde frame annotée toutes les 30s
        self.create_timer(30.0, self._save_frame)

        self.get_logger().info('Vision Tracker démarré ✅')

    def _odom_cb(self, msg):
        self.robot_x = msg.pose.pose.position.x
        self.robot_y = msg.pose.pose.position.y
        self.trajectory.append((self.robot_x, self.robot_y))
        if len(self.trajectory) > 1000:
            self.trajectory.pop(0)

    def _image_cb(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        except Exception as e:
            self.get_logger().warn(f'Bridge erreur: {e}')
            return

        self.current_frame = frame.copy()
        self.frame_count  += 1

        info = {
            'frame_count': self.frame_count,
            'robot_x':     round(self.robot_x, 2),
            'robot_y':     round(self.robot_y, 2),
            'traj_points': len(self.trajectory),
            'timestamp':   time.time()
        }

        msg_out = String()
        msg_out.data = json.dumps(info)
        self.pub.publish(msg_out)

    def _save_frame(self):
        """Sauvegarde frame annotée (sans cv2.imshow)."""
        if not hasattr(self, 'current_frame'):
            return
        try:
            frame = self.current_frame.copy()
            h, w  = frame.shape[:2]

            # Dessiner trajectoire sur frame
            if len(self.trajectory) > 1:
                for i in range(1, len(self.trajectory)):
                    # Mapper coord monde → pixels (approximatif)
                    scale = 10
                    x1 = int(w/2 + self.trajectory[i-1][0]*scale)
                    y1 = int(h/2 - self.trajectory[i-1][1]*scale)
                    x2 = int(w/2 + self.trajectory[i][0]*scale)
                    y2 = int(h/2 - self.trajectory[i][1]*scale)
                    if (0 <= x1 < w and 0 <= y1 < h and
                            0 <= x2 < w and 0 <= y2 < h):
                        cv2.line(frame, (x1,y1), (x2,y2),
                                 (0,255,0), 1)

            # Position robot
            rx = int(w/2 + self.robot_x*10)
            ry = int(h/2 - self.robot_y*10)
            if 0 <= rx < w and 0 <= ry < h:
                cv2.circle(frame, (rx,ry), 8, (0,0,255), -1)

            # Infos overlay
            cv2.putText(
                frame,
                f'Robot: ({self.robot_x:.1f}, {self.robot_y:.1f})',
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,255), 2)
            cv2.putText(
                frame,
                f'Frames: {self.frame_count}',
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,255), 2)

            # CORRIGÉ: imwrite sans imshow
            fname = os.path.join(
                IMG_DIR, f'track_{int(time.time())}.jpg')
            cv2.imwrite(fname, frame)
            self.get_logger().info(f'Frame sauvegardée: {fname}')

        except Exception as e:
            self.get_logger().warn(f'Save frame erreur: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = VisionTracker()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
