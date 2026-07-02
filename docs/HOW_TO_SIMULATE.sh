#!/bin/bash
# =============================================================
# CLEANING ROBOT — SIMULATION WORKFLOW
# Run this file to understand the exact steps.
# Each step runs in a SEPARATE terminal.
# =============================================================

echo "
╔══════════════════════════════════════════════════════════════╗
║       CLEANING ROBOT — SIMULATION GUIDE                     ║
╚══════════════════════════════════════════════════════════════╝

STEP 0 — Build the workspace (run ONCE after any code change)
──────────────────────────────────────────────────────────────
  cd ~/cleaning_robot_ws
  colcon build --symlinks-install
  source install/setup.bash

══════════════════════════════════════════════════════════════
PHASE 1 — SLAM: Build the map
(Do this ONCE to generate my_map.yaml + my_map.pgm)
══════════════════════════════════════════════════════════════

TERMINAL 1 — Launch Gazebo + SLAM:
  source ~/cleaning_robot_ws/install/setup.bash
  ros2 launch robot_bringup gazebo.launch.py mode:=slam

TERMINAL 2 — Drive the robot to map the room:
  source ~/cleaning_robot_ws/install/setup.bash
  ros2 run teleop_twist_keyboard teleop_twist_keyboard
  (Use arrow keys / WASD to drive around the entire room)

TERMINAL 3 — When the room is fully mapped, save the map:
  mkdir -p ~/cleaning_robot_ws/maps
  ros2 service call /slam_toolbox/save_map slam_toolbox/srv/SaveMap \
    '{name: {data: \"/home/$USER/cleaning_robot_ws/maps/my_map\"}}'

  Verify files exist:
  ls ~/cleaning_robot_ws/maps/
  # Should show: my_map.pgm  my_map.yaml

  Then CLOSE all terminals from Phase 1.

══════════════════════════════════════════════════════════════
PHASE 2 — NAVIGATION: Run the full robot
══════════════════════════════════════════════════════════════

TERMINAL 1 — Launch everything (Gazebo + Nav2 + all nodes):
  source ~/cleaning_robot_ws/install/setup.bash
  ros2 launch robot_bringup gazebo.launch.py mode:=nav

  Wait ~15 seconds for everything to start.

TERMINAL 2 — Set initial pose estimate in RViz:
  In RViz, click '2D Pose Estimate' and click on the map
  where the robot is (near the green dock pad at 0,0).
  Point the arrow in the direction the robot faces (north).

TERMINAL 3 — Start the cleaning mission:
  source ~/cleaning_robot_ws/install/setup.bash
  ros2 topic pub /mission_start std_msgs/msg/Bool '{data: true}' --once

══════════════════════════════════════════════════════════════
MONITORING — Useful commands while robot is running
══════════════════════════════════════════════════════════════

  # Watch mission state:
  ros2 topic echo /mission_state

  # Watch battery level:
  ros2 topic echo /battery_level

  # Watch coverage percentage:
  ros2 topic echo /coverage_percentage

  # Watch human detection:
  ros2 topic echo /human_detected

  # Watch indicator state (blinkers):
  ros2 topic echo /indicator_state

  # See all active topics:
  ros2 topic list

  # Check all nodes are running:
  ros2 node list

  # View event logs:
  cat /tmp/safety_events.log
  cat /tmp/mission_events.log
  cat /tmp/battery_events.log
  cat /tmp/cleaning_events.log
  cat /tmp/coverage_events.log

══════════════════════════════════════════════════════════════
TESTING FR5 — Human detection
══════════════════════════════════════════════════════════════
  The human actor in the world walks back and forth at (3, 0).
  Drive or navigate the robot toward x=3 and watch:
    ros2 topic echo /human_detected
    ros2 topic echo /safety_indicator

  Expected behaviour:
  - /human_detected → true
  - Robot stops immediately (<200ms)
  - After 10s: /indicator_state → DANGER_RED_ON_BUZZER_ON
  - /tmp/safety_events.log records the event

══════════════════════════════════════════════════════════════
TOPIC MAP — What publishes to what
══════════════════════════════════════════════════════════════

  /camera/image_raw  → human_detection_node → /human_detected
  /human_detected    → safety_node          → /safety_cmd_vel
                                            → /safety_active
                                            → /safety_indicator
  /safety_indicator  → indicator_node       → /indicator_state
  /cmd_vel           → indicator_node       (blinker direction)
  /safety_active     → mission_node         (pause/resume)
  /battery_level     → mission_node         (return to dock)
  /mission_state     → coverage_node        (start/stop path)
                     → cleaning_node        (spray on/off)
                     → battery_node         (charging detection)
  /goal_pose         → Nav2 bt_navigator    (navigation goals)
  /safety_cmd_vel  ┐
  /nav_cmd_vel     ├→ cmd_vel_mux → /cmd_vel → robot
  /teleop_cmd_vel  ┘

"