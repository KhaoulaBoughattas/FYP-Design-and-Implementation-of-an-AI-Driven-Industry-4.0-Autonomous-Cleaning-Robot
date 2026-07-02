#!/usr/bin/env python3
"""
yolo_detector.py — CORRIGÉ
Problèmes corrigés:
  1. cv2.imshow() bloque ROS2 dans simulation headless → supprimé
  2. Subscribe /image_raw → bon topic Gazebo: /camera/image_raw
  3. save_detection() insère dans waste_detections SANS robot_x/y → ajouté
  4. heatmap_data créée ici → supprimée (utilise robot_metrics)
  5. YOLO chargé sans try/except → crash si modèle absent
  6. from ultralytics import YOLO sans try → crash si absent
"""
import os, cv2, json, time, sqlite3, math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from nav_msgs.msg import Odometry
from cv_bridge import CvBridge

try:
    from ultralytics import YOLO
    YOLO_OK = True
except ImportError:
    YOLO_OK = False

DB      = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')
IMG_DIR = os.path.expanduser('~/cleaning_robot_ws/ai_data/detections/')

ALERT_CLASSES = {'person', 'key', 'bag', 'backpack',
                 'cell phone', 'knife', 'scissors'}
MATERIAL_MAP  = {
    'bottle':'plastic','cup':'plastic','plastic':'plastic',
    'cable':'metal','metal':'metal','scissors':'metal','knife':'metal',
    'paper':'paper','cardboard':'paper','book':'paper',
    'wood':'wood','glass':'glass',
    'person':'person',
}


class YoloDetector(Node):

    def __init__(self):
        super().__init__('yolo_detector')

        os.makedirs(IMG_DIR, exist_ok=True)
        self.bridge   = CvBridge()
        self.robot_x  = 0.0
        self.robot_y  = 0.0

        # CORRIGÉ: try/except autour du chargement YOLO
        if YOLO_OK:
            try:
                self.model = YOLO('yolov8n.pt')
                self.mode  = 'yolo'
                self.get_logger().info('YOLOv8 chargé ✅')
            except Exception as e:
                self.get_logger().warn(f'YOLO erreur: {e} → mode OpenCV')
                self.model = None
                self.mode  = 'opencv'
        else:
            self.model = None
            self.mode  = 'opencv'
            self.get_logger().warn(
                'ultralytics absent → mode OpenCV\n'
                'pip3 install ultralytics --break-system-packages')

        # CORRIGÉ: /camera/image_raw (pas /image_raw)
        self.create_subscription(
            Image, '/camera/image_raw', self._image_cb, 10)

        # Position robot
        self.create_subscription(
            Odometry, '/odom', self._odom_cb, 10)

        self.det_pub   = self.create_publisher(
            String, '/vision/detections', 10)
        self.alert_pub = self.create_publisher(
            String, '/waste_alert', 10)

        self.get_logger().info('YoloDetector démarré ✅')

    def _odom_cb(self, msg):
        self.robot_x = msg.pose.pose.position.x
        self.robot_y = msg.pose.pose.position.y

    def _image_cb(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        except Exception as e:
            self.get_logger().warn(f'Bridge erreur: {e}')
            return

        detections = []

        if self.mode == 'yolo':
            detections = self._detect_yolo(frame)
        else:
            detections = self._detect_opencv(frame)

        if detections:
            out = String()
            out.data = json.dumps(detections)
            self.det_pub.publish(out)

    def _detect_yolo(self, frame):
        results = self.model(frame, conf=0.45, verbose=False)
        detections = []
        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label  = self.model.names[cls_id]
                conf   = float(box.conf[0])
                x1,y1,x2,y2 = map(int, box.xyxy[0])
                cx = int((x1+x2)/2)
                cy = int((y1+y2)/2)

                det = {'class': label, 'confidence': round(conf,2),
                       'cx': cx, 'cy': cy, 'timestamp': time.time()}
                detections.append(det)

                # CORRIGÉ: cv2.rectangle sans imshow
                cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)
                cv2.putText(frame,f'{label} {conf:.2f}',
                    (x1,y1-10),cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,(0,255,0),1)

                self._save(label, conf, cx, cy)

                if label in ALERT_CLASSES:
                    img_path = os.path.join(
                        IMG_DIR, f'alert_{label}_{int(time.time())}.jpg')
                    cv2.imwrite(img_path, frame)
                    self._send_alert(label, conf, img_path)

        return detections

    def _detect_opencv(self, frame):
        """Fallback: détection couleur si YOLO absent."""
        import numpy as np
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        detections = []
        checks = [
            (np.array([0,50,50]),   np.array([10,255,255]),  'cable',   0.60),
            (np.array([100,50,50]), np.array([130,255,255]), 'plastic', 0.55),
        ]
        for lo, hi, cls, base_conf in checks:
            mask  = cv2.inRange(hsv, lo, hi)
            ratio = cv2.countNonZero(mask) / (frame.shape[0]*frame.shape[1])
            if ratio > 0.03:
                conf = min(0.90, base_conf + ratio)
                h,w  = frame.shape[:2]
                detections.append({'class': cls,
                    'confidence': round(conf,2),
                    'cx': w//2, 'cy': h//2,
                    'timestamp': time.time()})
                self._save(cls, conf, w//2, h//2)
        return detections

    def _save(self, label, conf, cx, cy):
        is_alert = 1 if label in ALERT_CLASSES else 0
        material = MATERIAL_MAP.get(label, 'unknown')
        try:
            conn = sqlite3.connect(DB)
            conn.execute("""
                INSERT INTO waste_detections
                (timestamp,object_class,confidence,
                 robot_x,robot_y,is_alert,material)
                VALUES(?,?,?,?,?,?,?)""",
                (time.time(), label, round(conf,3),
                 round(self.robot_x,2), round(self.robot_y,2),
                 is_alert, material))
            conn.commit(); conn.close()
        except Exception as e:
            self.get_logger().warn(f'DB erreur: {e}')

    def _send_alert(self, label, conf, img_path):
        alert = {'type': 'WASTE_ALERT', 'class': label,
                 'confidence': round(conf,2), 'image': img_path,
                 'robot_x': round(self.robot_x,2),
                 'robot_y': round(self.robot_y,2),
                 'message': f'⚠️ {label} détecté!',
                 'timestamp': time.time()}
        msg = String(); msg.data = json.dumps(alert)
        self.alert_pub.publish(msg)
        self.get_logger().warn(f'🚨 ALERTE: {label} ({conf:.0%})')


def main(args=None):
    rclpy.init(args=args)
    node = YoloDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
