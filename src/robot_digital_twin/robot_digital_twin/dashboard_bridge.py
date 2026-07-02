#!/usr/bin/env python3
"""
dashboard_bridge.py — CRÉÉ (était vide)
Bridge entre ROS2 et le Dashboard Web.
Écoute tous les topics → envoie via SocketIO au browser.
"""
import json, threading, time
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32, Bool

try:
    from flask_socketio import SocketIO
    SOCKETIO_OK = True
except ImportError:
    SOCKETIO_OK = False


class DashboardBridgeNode(Node):
    """
    Ce node tourne dans le même process que dashboard_server.py.
    Il expose une référence socketio pour émettre les events.
    Usage:
        bridge = DashboardBridgeNode(socketio_instance)
    """

    def __init__(self, socketio=None):
        super().__init__('dashboard_bridge_node')

        self.socketio = socketio

        # Subscribers → émission SocketIO
        self.create_subscription(
            String, '/digital_twin/state',
            self._state_cb, 10)

        self.create_subscription(
            String, '/waste_alert',
            self._waste_alert_cb, 10)

        self.create_subscription(
            String, '/waste_detection',
            self._waste_detection_cb, 10)

        self.create_subscription(
            String, '/maintenance_alert',
            self._maintenance_cb, 10)

        self.create_subscription(
            Bool, '/human_detected',
            self._human_cb, 10)

        self.create_subscription(
            String, '/analytics/kpi',
            self._kpi_cb, 10)

        self.create_subscription(
            String, '/analytics/report',
            self._report_cb, 10)

        self.create_subscription(
            Float32, '/anomaly_score',
            self._anomaly_cb, 10)

        self.create_subscription(
            Float32, '/battery_level',
            self._battery_cb, 10)

        self.create_subscription(
            String, '/mission_state',
            self._mission_cb, 10)

        self.get_logger().info('Dashboard Bridge démarré ✅')

    def _emit(self, event, data):
        """Émet vers tous les clients SocketIO connectés."""
        if self.socketio:
            try:
                self.socketio.emit(event, data)
            except Exception as e:
                self.get_logger().warn(f'SocketIO erreur: {e}')

    def _state_cb(self, msg):
        try:
            data = json.loads(msg.data)
            self._emit('robot_state', data)
        except Exception:
            pass

    def _waste_alert_cb(self, msg):
        try:
            data = json.loads(msg.data)
            self._emit('waste_alert', data)
            self._emit('alert', {
                'type':    'WASTE_ALERT',
                'message': f'⚠️ {data.get("class","?")} détecté!',
                'severity':'warning',
                'ts':      time.time()
            })
        except Exception:
            pass

    def _waste_detection_cb(self, msg):
        try:
            data = json.loads(msg.data)
            self._emit('waste_detection', data)
        except Exception:
            pass

    def _maintenance_cb(self, msg):
        try:
            data = json.loads(msg.data)
            self._emit('maintenance_alert', data)
            sev = data.get('severity','WARNING')
            self._emit('alert', {
                'type':    'MAINTENANCE',
                'message': f'🔧 {data.get("recommendation","")}',
                'severity': sev.lower(),
                'ts':      time.time()
            })
        except Exception:
            pass

    def _human_cb(self, msg):
        if msg.data:
            self._emit('alert', {
                'type':    'HUMAN_DETECTED',
                'message': '👤 Humain détecté — robot arrêté!',
                'severity':'danger',
                'ts':      time.time()
            })

    def _kpi_cb(self, msg):
        try:
            data = json.loads(msg.data)
            self._emit('kpi_update', data)
        except Exception:
            pass

    def _report_cb(self, msg):
        try:
            data = json.loads(msg.data)
            self._emit('daily_report', data)
        except Exception:
            pass

    def _anomaly_cb(self, msg):
        self._emit('anomaly_score', {
            'score': round(msg.data, 3),
            'ts':    time.time()
        })

    def _battery_cb(self, msg):
        self._emit('battery_update', {
            'value': round(msg.data, 1),
            'ts':    time.time()
        })

    def _mission_cb(self, msg):
        self._emit('mission_state', {
            'state': msg.data,
            'ts':    time.time()
        })
