#!/bin/bash
# ============================================================
# RUN_ALL.sh — Commandes complètes pour lancer le projet
# Robot Autonome Leoni — Industry 4.0
# ============================================================
# Usage: bash RUN_ALL.sh

echo "
╔══════════════════════════════════════════════════════════╗
║   LEONI ROBOT — INDUSTRY 4.0 — GUIDE DE LANCEMENT      ║
╚══════════════════════════════════════════════════════════╝
"

# ============================================================
# ÉTAPE 0 — INSTALLATION (UNE SEULE FOIS)
# ============================================================
install_dependencies() {
echo "=== ÉTAPE 0: Installation des dépendances ==="

pip3 install \
    paho-mqtt \
    flask \
    flask-socketio \
    scikit-learn \
    joblib \
    pandas \
    numpy \
    matplotlib \
    opencv-python-headless \
    requests \
    --break-system-packages

# Mosquitto MQTT
sudo systemctl start mosquitto
sudo systemctl enable mosquitto

# Configuration Mosquitto (autoriser connexions locales)
sudo bash -c 'cat > /etc/mosquitto/conf.d/local.conf << EOF
listener 1883
allow_anonymous true
EOF'
sudo systemctl restart mosquitto

echo "✅ Dépendances installées"
}

# ============================================================
# ÉTAPE 1 — BASE DE DONNÉES
# ============================================================
setup_database() {
echo "=== ÉTAPE 1: Initialisation base de données ==="

mkdir -p ~/cleaning_robot_ws/ai_data/detections
mkdir -p ~/cleaning_robot_ws/ai_data/heatmaps
mkdir -p ~/cleaning_robot_ws/ai_data/tracking
mkdir -p ~/cleaning_robot_ws/models

# Appliquer le schéma
sqlite3 ~/cleaning_robot_ws/ai_data/robot.db < \
    ~/cleaning_robot_ws/ai_data/schema_v2.sql

echo "✅ Base de données prête"
sqlite3 ~/cleaning_robot_ws/ai_data/robot.db ".tables"
}

# ============================================================
# ÉTAPE 2 — BUILD ROS2
# ============================================================
build_ros2() {
echo "=== ÉTAPE 2: Build ROS2 ==="
cd ~/cleaning_robot_ws
colcon build
source install/setup.bash
echo "✅ Build terminé"
}

# ============================================================
# ÉTAPE 3 — PHASE SLAM (construire la carte)
# Ouvrir TERMINAL 1
# ============================================================
launch_slam() {
echo "
=== TERMINAL 1: SLAM + Gazebo ==="
echo "Commande:"
echo "  killall -9 gzserver gzclient gazebo 2>/dev/null; sleep 2"
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 launch robot_bringup gazebo.launch.py mode:=slam"
echo ""
echo "=== TERMINAL 2: Téléop pour cartographier ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run teleop_twist_keyboard teleop_twist_keyboard \\"
echo "    --ros-args -r /cmd_vel:=/teleop_cmd_vel"
echo ""
echo "=== TERMINAL 3: Sauvegarder la carte ==="
echo "  bash ~/cleaning_robot_ws/save_map.sh"
}

# ============================================================
# ÉTAPE 4 — PHASE NAVIGATION AUTONOME
# ============================================================
launch_navigation() {
echo "
=== TERMINAL 1: Gazebo + Navigation ==="
echo "  killall -9 gzserver gzclient gazebo 2>/dev/null; sleep 2"
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 launch robot_bringup gazebo.launch.py mode:=nav"
echo ""
echo "=== TERMINAL 2: Nav2 Stack ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 launch robot_bringup nav2.launch.py"
echo ""
echo "  → Dans RViz: '2D Pose Estimate' sur le dock vert"
echo ""
echo "=== TERMINAL 3: Démarrer la mission ==="
echo "  ros2 topic pub /mission_start std_msgs/msg/Bool '{data: true}' --once"
}

# ============================================================
# ÉTAPE 5 — DIGITAL TWIN + AI + BI (NOUVEAUX PACKAGES)
# ============================================================
launch_dt_ai_bi() {
echo "
=== TERMINAL 4: Digital Twin ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_digital_twin digital_twin_node"
echo ""
echo "=== TERMINAL 5: Data Logger (BI) ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_bi data_logger"
echo ""
echo "=== TERMINAL 6: KPI Aggregator ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_bi kpi_aggregator"
echo ""
echo "=== TERMINAL 7: AI - Anomaly Detector ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_ai anomaly_detector"
echo ""
echo "=== TERMINAL 8: AI - Battery Predictor ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_ai battery_predictor"
echo ""
echo "=== TERMINAL 9: AI - Mission Optimizer ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_ai mission_optimizer"
echo ""
echo "=== TERMINAL 10: AI - Predictive Cleaning ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_ai predictive_cleaning"
echo ""
echo "=== TERMINAL 11: Vision - YOLO Detector ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_vision yolo_detector"
echo ""
echo "=== TERMINAL 12: Vision - Safety AI ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_vision safety_ai"
echo ""
echo "=== TERMINAL 13: Vision - Heatmap ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_vision heatmap_generator"
echo ""
echo "=== TERMINAL 14: MQTT Bridge ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_mqtt mqtt_bridge_node"
echo ""
echo "=== TERMINAL 15: Dashboard Web ==="
echo "  source ~/cleaning_robot_ws/install/setup.bash"
echo "  ros2 run robot_dashboard dashboard_server"
echo "  → Ouvrir: http://localhost:5000"
}

# ============================================================
# ÉTAPE 6 — MONITORING
# ============================================================
monitoring() {
echo "
=== MONITORING - Commandes utiles ==="
echo ""
echo "# État de la mission:"
echo "  ros2 topic echo /mission_state"
echo ""
echo "# Batterie:"
echo "  ros2 topic echo /battery_level"
echo ""
echo "# Couverture:"
echo "  ros2 topic echo /coverage_percentage"
echo ""
echo "# Digital Twin (état complet):"
echo "  ros2 topic echo /digital_twin/state"
echo ""
echo "# Score anomalie:"
echo "  ros2 topic echo /anomaly_score"
echo ""
echo "# Détections déchets:"
echo "  ros2 topic echo /waste_detection"
echo ""
echo "# Alertes MQTT (dans un autre terminal):"
echo "  mosquitto_sub -h localhost -t 'robot/#' -v"
echo ""
echo "# Vérifier tous les nodes actifs:"
echo "  ros2 node list"
echo ""
echo "# Vérifier tous les topics:"
echo "  ros2 topic list"
echo ""
echo "# Logs DB en temps réel:"
echo "  watch -n 2 'sqlite3 ~/cleaning_robot_ws/ai_data/robot.db"
echo "    \"SELECT COUNT(*) as rows, MAX(battery) as bat,"
echo "     MAX(coverage_pct) as cov FROM robot_metrics\"'"
echo ""
echo "# Logs fichiers:"
echo "  tail -f /tmp/safety_events.log"
echo "  tail -f ~/cleaning_robot_ws/ai_data/robot_dataset.csv"
}

# ============================================================
# MENU PRINCIPAL
# ============================================================
echo "Que veux-tu faire?"
echo "  1) Tout installer (première fois)"
echo "  2) Initialiser la base de données"
echo "  3) Build ROS2"
echo "  4) Voir commandes SLAM"
echo "  5) Voir commandes Navigation autonome"
echo "  6) Voir commandes Digital Twin + AI + BI"
echo "  7) Voir commandes Monitoring"
echo "  8) Tout afficher"
echo ""
read -p "Choix (1-8): " choice

case $choice in
    1) install_dependencies ;;
    2) setup_database ;;
    3) build_ros2 ;;
    4) launch_slam ;;
    5) launch_navigation ;;
    6) launch_dt_ai_bi ;;
    7) monitoring ;;
    8)
        install_dependencies
        setup_database
        build_ros2
        launch_slam
        launch_navigation
        launch_dt_ai_bi
        monitoring
        ;;
    *) echo "Choix invalide" ;;
esac
