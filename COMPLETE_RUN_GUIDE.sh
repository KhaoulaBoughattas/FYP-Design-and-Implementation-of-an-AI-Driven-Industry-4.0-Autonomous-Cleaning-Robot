#!/bin/bash
# ============================================================
# LEONI ROBOT — GUIDE COMPLET DE LANCEMENT
# Toutes les commandes pour lancer le projet complet
# ============================================================

echo "
╔══════════════════════════════════════════════════════════╗
║   LEONI ROBOT — INDUSTRY 4.0 — GUIDE COMPLET           ║
╚══════════════════════════════════════════════════════════╝
"

# ============================================================
# ÉTAPE 0 — UNE SEULE FOIS: Installation
# ============================================================
echo "
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ÉTAPE 0: INSTALLATION (une seule fois)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Python packages
pip3 install paho-mqtt flask flask-socketio scikit-learn joblib \\
    pandas numpy matplotlib opencv-python-headless requests \\
    influxdb-client --break-system-packages

# Mosquitto MQTT
sudo apt install mosquitto mosquitto-clients -y
sudo bash -c 'cat > /etc/mosquitto/conf.d/local.conf << EOF
listener 1883
allow_anonymous true
EOF'
sudo systemctl restart mosquitto

# Grafana + InfluxDB (optionnel)
bash ~/cleaning_robot_ws/phases/grafana/grafana_setup.sh

# Base de données
mkdir -p ~/cleaning_robot_ws/ai_data/detections
mkdir -p ~/cleaning_robot_ws/ai_data/heatmaps
sqlite3 ~/cleaning_robot_ws/ai_data/robot.db < ~/cleaning_robot_ws/ai_data/schema_v2.sql

# Fix AMCL
sed -i 's/robot_model_type: \"differential\"/robot_model_type: \"nav2_amcl::DifferentialMotionModel\"/' \\
  ~/cleaning_robot_ws/src/robot_navigation/config/nav2_params.yaml

# Fix CSV
python3 -c \"
import pandas as pd, os
csv = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot_dataset.csv')
if os.path.exists(csv):
    df = pd.read_csv(csv, on_bad_lines='skip')
    df.to_csv(csv, index=False)
    print('CSV OK:', len(df), 'rows')
\"

# Fix colonne material si absente
sqlite3 ~/cleaning_robot_ws/ai_data/robot.db \\
  \"ALTER TABLE waste_detections ADD COLUMN material TEXT DEFAULT 'unknown';\" 2>/dev/null || true

# Build
cd ~/cleaning_robot_ws
colcon build
source install/setup.bash
"

# ============================================================
# PHASE 1 — SLAM: Construire la carte
# ============================================================
echo "
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 1: SLAM (construire la carte une fois)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Terminal 1
killall -9 gzserver gzclient gazebo 2>/dev/null; sleep 2
source ~/cleaning_robot_ws/install/setup.bash
ros2 launch robot_bringup gazebo.launch.py mode:=slam

# Terminal 2 — téléop pour cartographier
source ~/cleaning_robot_ws/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard \\
  --ros-args -r /cmd_vel:=/teleop_cmd_vel

# Terminal 3 — sauvegarder la carte quand terminé
bash ~/cleaning_robot_ws/save_map.sh
"

# ============================================================
# PHASE 2 — NAVIGATION AUTONOME
# ============================================================
echo "
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 2: NAVIGATION AUTONOME
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Terminal 1 — Gazebo
killall -9 gzserver gzclient gazebo 2>/dev/null; sleep 2
source ~/cleaning_robot_ws/install/setup.bash
ros2 launch robot_bringup gazebo.launch.py mode:=nav

# Terminal 2 — Nav2
source ~/cleaning_robot_ws/install/setup.bash
ros2 launch robot_bringup nav2.launch.py
# → Dans RViz: '2D Pose Estimate' sur le dock vert (coin bas-gauche)

# Terminal 3 — Démarrer la mission
source ~/cleaning_robot_ws/install/setup.bash
ros2 topic pub /mission_start std_msgs/msg/Bool '{data: true}' --once
"

# ============================================================
# PHASE 3 — DIGITAL TWIN + AI + BI
# (Lancer après PHASE 2)
# ============================================================
echo "
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 3: DIGITAL TWIN + AI + BI
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Terminal 4 — Digital Twin
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_digital_twin digital_twin_node

# Terminal 5 — Data Logger
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_bi data_logger

# Terminal 6 — KPI Aggregator
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_bi kpi_aggregator

# Terminal 7 — AI: Anomaly Detector
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_ai anomaly_detector

# Terminal 8 — AI: Battery Predictor
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_ai battery_predictor

# Terminal 9 — AI: Mission Optimizer
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_ai mission_optimizer

# Terminal 10 — AI: Predictive Cleaning
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_ai predictive_cleaning
"

# ============================================================
# PHASE 4 — VISION AI
# ============================================================
echo "
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 4: VISION AI
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Terminal 11 — YOLO Waste Detector
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_vision yolo_detector

# Terminal 12 — Safety AI
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_vision safety_ai

# Terminal 13 — Heatmap Generator
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_vision heatmap_generator
"

# ============================================================
# PHASE 5 — MQTT + DASHBOARD + GRAFANA
# ============================================================
echo "
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 5: MQTT + DASHBOARD + GRAFANA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Terminal 14 — MQTT Bridge
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_mqtt mqtt_bridge_node

# Terminal 15 — MQTT Automation (Telegram + Email + DB)
python3 ~/cleaning_robot_ws/phases/node_red/mqtt_automation.py

# Terminal 16 — Web Dashboard → http://localhost:5000
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_dashboard dashboard_server

# Terminal 17 — Grafana InfluxDB Writer
source ~/cleaning_robot_ws/install/setup.bash
ros2 run robot_grafana_influxdb grafana_influxdb_setup

# Grafana → http://localhost:3000 (admin/admin)
# Importer dashboard: Grafana → + → Import → coller dashboard.json
"

# ============================================================
# PHASE 6 — CLOUD DIGITAL TWIN
# ============================================================
echo "
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 6: CLOUD DIGITAL TWIN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Option A: Eclipse Ditto (local, gratuit)
bash ~/cleaning_robot_ws/phases/digital_twin/install_ditto.sh
source ~/cleaning_robot_ws/install/setup.bash
python3 ~/cleaning_robot_ws/phases/digital_twin/cloud_digital_twin.py --mode ditto
# → Ditto API: http://localhost:8080/api/2/things/leoni:robot-01

# Option B: AWS IoT (cloud)
# Configurer certificats dans ~/certs/
python3 ~/cleaning_robot_ws/phases/digital_twin/cloud_digital_twin.py --mode aws
"

# ============================================================
# DOCKER (alternative à ROS2 natif)
# ============================================================
echo "
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DOCKER (lancer tout en containers)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

cd ~/cleaning_robot_ws
docker-compose up --build -d
docker-compose logs -f ros2_core

# Services Docker:
# Dashboard  → http://localhost:5173
# API        → http://localhost:8000
# Grafana    → http://localhost:3000
# MQTT       → localhost:1883
# InfluxDB   → http://localhost:8086
"

# ============================================================
# MONITORING
# ============================================================
echo "
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MONITORING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Tous les nodes actifs
ros2 node list

# Tous les topics
ros2 topic list

# État mission
ros2 topic echo /mission_state

# Batterie
ros2 topic echo /battery_level

# Score anomalie
ros2 topic echo /anomaly_score

# Détections déchets
ros2 topic echo /waste_detection

# MQTT (écouter tous les topics)
mosquitto_sub -h localhost -t 'robot/#' -v

# DB en temps réel
watch -n 2 'sqlite3 ~/cleaning_robot_ws/ai_data/robot.db
  \"SELECT COUNT(*) rows, ROUND(MAX(battery),1) bat,
   ROUND(MAX(coverage_pct),1) cov
   FROM robot_metrics\"'

# Logs CSV
tail -f ~/cleaning_robot_ws/ai_data/robot_dataset.csv

# Heatmaps générées
ls ~/cleaning_robot_ws/ai_data/heatmaps/

# Images détections
ls ~/cleaning_robot_ws/ai_data/detections/
"
