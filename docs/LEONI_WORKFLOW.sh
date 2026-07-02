#!/bin/bash
# ============================================================
# LEONI FACTORY — COMPLETE ROBOT WORKFLOW
# ============================================================

echo "
╔══════════════════════════════════════════════════════╗
║   LEONI CABLE FACTORY — CLEANING ROBOT WORKFLOW     ║
╚══════════════════════════════════════════════════════╝

BEFORE EVERY LAUNCH — Kill leftover Gazebo:
  killall -9 gzserver gzclient gazebo 2>/dev/null; sleep 2

SOURCE — Always in every terminal:
  source ~/cleaning_robot_ws/install/setup.bash

══════════════════════════════════════════════════════
PHASE 1 — BUILD THE FACTORY MAP (do once)
══════════════════════════════════════════════════════

[T1] Launch Gazebo + SLAM + all nodes:
  ros2 launch robot_bringup gazebo.launch.py mode:=slam

[T2] Teleop — drive through ALL corridors:
  ros2 run teleop_twist_keyboard teleop_twist_keyboard

  Keys:  i=forward  ,=back  j=left  l=right  k=stop
  Speed: u=faster   o=slower

  Drive this exact route (cover EVERY corridor):
  ┌─ South outer corridor (bottom, x: 0→20)
  ├─ East outer corridor  (right, y: 0→24)
  ├─ North outer corridor (top, x: 20→0)
  ├─ West outer corridor  (left, y: 24→0)
  ├─ Vertical spine       (x=9.75, y: 0→24)
  ├─ Left upper corridor  (y=12.25, x: 0→8.5)
  ├─ Left lower corridor  (y=5.5, x: 0→8.5)
  ├─ Right horizontal     (y=16.25, x: 11→20)
  └─ Large open zone      (enter and drive around)

[T3] Save the complete map:
  bash ~/cleaning_robot_ws/save_map.sh

  Verify files exist:
  ls ~/cleaning_robot_ws/maps/
  # my_map.pgm  my_map.yaml  my_map.data  my_map.posegraph

══════════════════════════════════════════════════════
PHASE 2 — AUTONOMOUS CLEANING MISSION
══════════════════════════════════════════════════════

[T1] Launch Gazebo + robot + all nodes:
  killall -9 gzserver gzclient gazebo 2>/dev/null; sleep 2
  ros2 launch robot_bringup gazebo.launch.py mode:=nav

[T2] Launch Nav2 stack:
  ros2 launch robot_bringup nav2.launch.py

  In RViz:
  → Click '2D Pose Estimate'
  → Click on the GREEN DOCK PAD (bottom-left corner)
  → Drag arrow to point RIGHT (east direction)
  Wait for particle cloud to appear around robot.

[T3] Start the cleaning mission:
  ros2 topic pub /mission_start std_msgs/msg/Bool '{data: true}' --once

  Robot will:
  1. Start at dock (0.75, 0.75)
  2. Clean all corridors in boustrophedon pattern
  3. Spray liquid while moving, stop when paused
  4. Stop immediately if human detected (<200ms)
  5. Return to dock when battery <20% or mission complete
  6. Log every position to ~/cleaning_robot_ws/logs/

══════════════════════════════════════════════════════
MONITORING
══════════════════════════════════════════════════════

  ros2 topic echo /mission_state          # IDLE/CLEANING/RETURN_TO_DOCK
  ros2 topic echo /battery_level          # 0-100%
  ros2 topic echo /coverage_percentage    # 0-100%
  ros2 topic echo /human_detected         # true/false
  ros2 topic echo /indicator_state        # LEFT_BLINK/RIGHT_BLINK/DANGER
  ros2 topic echo /spray_active           # true/false
  ros2 topic echo /liquid_level           # 0-100%

  # Live position log
  tail -f ~/cleaning_robot_ws/logs/positions_*.csv

  # Event log
  tail -f ~/cleaning_robot_ws/logs/events_*.csv

  # Full rosbag recording
  bash ~/cleaning_robot_ws/record_bag.sh

══════════════════════════════════════════════════════
AFTER THIS → DIGITAL TWIN + AI STEP
══════════════════════════════════════════════════════
  1. Use rosbag + position CSV for Digital Twin
  2. Replace human_detection.cpp with YOLOv8
  3. Add adaptive coverage (skip clean zones)
  4. Add ROS2 web dashboard (rosbridge + React)
"
