#!/usr/bin/env python3
"""
waste_detection_node.py — CORRIGÉ
Problèmes corrigés:
  1. Ne sauvegardait pas image_path, robot_x, robot_y, is_alert, material
  2. Pas de subscription /odom pour connaître la position du robot
  3. Pas d'alerte MQTT pour les objets importants (key, bag)
  4. YOLOv8 optionnel: fallback OpenCV si ultralytics absent
"""
import os, time, json, sqlite3
import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from nav_msgs.msg import Odometry

try:
    from cv_bridge import CvBridge
    BRIDGE_OK = True
except ImportError:
    BRIDGE_OK = False

try:
    from ultralytics import YOLO
    YOLO_OK = True
except ImportError:
    YOLO_OK = False

DB         = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')
IMG_DIR    = os.path.expanduser('~/cleaning_robot_ws/ai_data/detections/')

# Objets qui déclenchent une alerte immédiate
ALERT_CLASSES = {'key','bag','backpack','cell phone',
                 'wallet','knife','scissors'}

# Mapping classe → matériau
MATERIAL_MAP = {
    'bottle':    'plastic',
    'cup':       'plastic',
    'plastic':   'plastic',
    'cable':     'metal',
    'metal':     'metal',
    'scissors':  'metal',
    'knife':     'metal',
    'paper':     'paper',
    'cardboard': 'paper',
    'book':      'paper',
    'wood':      'wood',
    'glass':     'glass',
}


class WasteDetectionNode(Node):

    def __init__(self):
        super().__init__('waste_detection_node')

        os.makedirs(IMG_DIR, exist_ok=True)

        if not BRIDGE_OK:
            self.get_logger().error(
                'cv_bridge manquant: pip3 install cv_bridge')
            return

        self.bridge = CvBridge()

        # Position robot (mise à jour par /odom)
        self.robot_x = 0.0  # CORRIGÉ: ajouté
        self.robot_y = 0.0  # CORRIGÉ: ajouté

        # Charger modèle
        if YOLO_OK:
            model_path = os.path.expanduser(
                '~/cleaning_robot_ws/ai_data/yolov8n.pt')
            self.model = YOLO(model_path)
            self.mode = 'yolo'
            self.get_logger().info('YOLOv8 chargé ✅')
        else:
            self.model = None
            self.mode = 'opencv'
            self.get_logger().warn(
                'YOLOv8 absent — mode OpenCV couleur\n'
                'Pour installer: pip3 install ultralytics --break-system-packages')

        # Subscribers
        self.create_subscription(
            Image, '/camera/image_raw',
            self._image_cb, 10)
        self.create_subscription(            # CORRIGÉ: ajouté
            Odometry, '/odom',
            self._odom_cb, 10)

        # Publishers
        self.detection_pub = self.create_publisher(
            String, '/waste_detection', 10)
        self.alert_pub = self.create_publisher(
            String, '/waste_alert', 10)

        self.get_logger().info('Waste Detection Node démarré ✅')

    def _odom_cb(self, msg):               # CORRIGÉ: ajouté
        """Garde la position courante du robot."""
        self.robot_x = msg.pose.pose.position.x
        self.robot_y = msg.pose.pose.position.y

    def _image_cb(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        except Exception as e:
            self.get_logger().warn(f'Image erreur: {e}')
            return

        if self.mode == 'yolo':
            self._detect_yolo(frame)
        else:
            self._detect_opencv(frame)

    def _detect_yolo(self, frame):
        """Détection avec YOLOv8."""
        try:
            results = self.model(frame, conf=0.45, verbose=False)
            for r in results:
                for box in r.boxes:
                    cls_id   = int(box.cls)
                    cls_name = self.model.names[cls_id]
                    conf     = float(box.conf)
                    x, y, w, h = box.xywh[0].tolist()
                    self._process_detection(
                        frame, cls_name, conf, x, y, w, h)
        except Exception as e:
            self.get_logger().warn(f'YOLO erreur: {e}')

    def _detect_opencv(self, frame):
        """Détection fallback basée sur la couleur (simulation)."""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        detections = [
            # (lower_hsv, upper_hsv, class_name, conf)
            (np.array([0,50,50]),   np.array([10,255,255]),
             'cable',   0.65),
            (np.array([100,50,50]), np.array([130,255,255]),
             'plastic', 0.60),
            (np.array([35,50,50]),  np.array([85,255,255]),
             'metal',   0.55),
        ]

        for lower, upper, cls_name, base_conf in detections:
            mask   = cv2.inRange(hsv, lower, upper)
            pixels = cv2.countNonZero(mask)
            ratio  = pixels / (frame.shape[0] * frame.shape[1])

            if ratio > 0.03:
                conf = min(0.95, base_conf + ratio)
                h, w = frame.shape[:2]
                self._process_detection(
                    frame, cls_name, conf,
                    w/2, h/2, w*0.3, h*0.3)

    def _process_detection(self, frame, cls_name,
                            conf, bx, by, bw, bh):
        """Traite une détection: sauvegarde DB + publie + alerte."""
        is_alert = cls_name.lower() in ALERT_CLASSES
        material = MATERIAL_MAP.get(cls_name.lower(), 'unknown')

        # Sauvegarder image si alerte
        img_path = ''
        if is_alert:
            fname = f'alert_{cls_name}_{int(time.time())}.jpg'
            img_path = os.path.join(IMG_DIR, fname)  # CORRIGÉ: sauvegarde image
            try:
                cv2.imwrite(img_path, frame)
            except Exception:
                img_path = ''

        # Sauvegarder en DB                          # CORRIGÉ: robot_x,y,image_path,is_alert,material
        self._save_db(cls_name, conf, img_path,
                      is_alert, material)

        # Publier détection
        detection = {
            'class':     cls_name,
            'confidence': round(conf, 3),
            'material':  material,
            'robot_x':   round(self.robot_x, 2),
            'robot_y':   round(self.robot_y, 2),
            'is_alert':  is_alert,
            'timestamp': time.time()
        }
        msg = String(); msg.data = json.dumps(detection)
        self.detection_pub.publish(msg)

        # Alerte si objet important
        if is_alert:
            alert = {
                'type':       'WASTE_ALERT',
                'class':      cls_name,
                'confidence': round(conf, 3),
                'image':      img_path,
                'robot_x':    round(self.robot_x, 2),
                'robot_y':    round(self.robot_y, 2),
                'message':    f'Objet important détecté: {cls_name}!',
                'timestamp':  time.time()
            }
            am = String(); am.data = json.dumps(alert)
            self.alert_pub.publish(am)
            self.get_logger().warn(
                f'🚨 ALERTE: {cls_name} ({conf:.0%}) '
                f'à ({self.robot_x:.1f}, {self.robot_y:.1f})')
        else:
            self.get_logger().info(
                f'🗑️  Détecté: {cls_name} [{material}] '
                f'conf={conf:.0%}')

    def _save_db(self, cls_name, conf, img_path,
                  is_alert, material):
        """Sauvegarde dans waste_detections avec tous les champs."""
        try:
            conn = sqlite3.connect(DB)
            conn.execute("""
                INSERT INTO waste_detections
                (timestamp,object_class,confidence,
                 robot_x,robot_y,image_path,
                 is_alert,material)
                VALUES(?,?,?,?,?,?,?,?)""",    # CORRIGÉ: tous les champs
                (time.time(), cls_name, round(conf,3),
                 round(self.robot_x,2), round(self.robot_y,2),
                 img_path,
                 1 if is_alert else 0,
                 material))
            conn.commit(); conn.close()
        except Exception as e:
            self.get_logger().warn(f'DB waste erreur: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = WasteDetectionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
