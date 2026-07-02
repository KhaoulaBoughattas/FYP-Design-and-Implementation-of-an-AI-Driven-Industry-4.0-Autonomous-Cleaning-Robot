# TERMINAL 1 — Simulation
killall -9 gzserver gzclient gazebo 2>/dev/null; sleep 2
ros2 launch robot_bringup gazebo.launch.py mode:=nav

# TERMINAL 2 — Nav2
ros2 launch robot_bringup nav2.launch.py

# TERMINAL 3 — Mission
ros2 topic pub /mission_start std_msgs/msg/Bool '{data: true}' --once

# TERMINAL 4 — Digital Twin
ros2 run robot_digital_twin digital_twin_node

# TERMINAL 5 — BI
ros2 run robot_bi data_logger
ros2 run robot_bi kpi_aggregator

# TERMINAL 6 — AI
ros2 run robot_ai anomaly_detector
ros2 run robot_ai battery_predictor
ros2 run robot_ai mission_optimizer

# TERMINAL 7 — Vision
ros2 run robot_vision yolo_detector
ros2 run robot_vision safety_ai
ros2 run robot_vision heatmap_generator

# TERMINAL 8 — MQTT
ros2 run robot_mqtt mqtt_bridge_node
python3 ~/cleaning_robot_ws/phases/node_red/mqtt_automation.py

# TERMINAL 9 — Dashboard → http://localhost:5000
ros2 run robot_dashboard dashboard_server

# TERMINAL 10 — Grafana
bash ~/cleaning_robot_ws/phases/grafana/grafana_setup.sh
# → http://localhost:3000

# TERMINAL 11 — Digital Twin Cloud (Eclipse Ditto local)
bash ~/cleaning_robot_ws/phases/digital_twin/install_ditto.sh
ros2 run robot_digital_twin cloud_digital_twin --mode ditto
