#!/bin/bash
# =====================================================
# Record ALL robot data to a rosbag for full replay
# Run this in a separate terminal while robot is running
# =====================================================

BAGS_DIR="$HOME/cleaning_robot_ws/bags"
mkdir -p "$BAGS_DIR"

STAMP=$(date +%Y%m%d_%H%M%S)
BAG_NAME="$BAGS_DIR/robot_session_$STAMP"

echo "Recording rosbag to: $BAG_NAME"
echo "Press Ctrl+C to stop recording"
echo ""

ros2 bag record \
  /odom \
  /scan \
  /map \
  /tf \
  /tf_static \
  /cmd_vel \
  /battery_level \
  /human_detected \
  /mission_state \
  /safety_indicator \
  /indicator_state \
  /coverage_percentage \
  /spray_active \
  /liquid_level \
  /camera/image_raw \
  -o "$BAG_NAME"

echo ""
echo "Bag saved to: $BAG_NAME"
echo "To replay: ros2 bag play $BAG_NAME"
