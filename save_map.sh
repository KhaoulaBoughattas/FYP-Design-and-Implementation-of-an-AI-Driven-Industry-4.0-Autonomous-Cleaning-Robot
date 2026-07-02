#!/bin/bash
# =============================================================
# SAVE COMPLETE MAP — Run this WHILE slam is still running
# Usage: bash ~/cleaning_robot_ws/save_map.sh
# =============================================================

MAPS_DIR="$HOME/cleaning_robot_ws/maps"
mkdir -p "$MAPS_DIR"

echo "=== Saving complete map data ==="
echo ""

# Method 1: Save .pgm + .yaml via slam_toolbox service (most reliable)
echo "Step 1/3: Saving map image (pgm + yaml)..."
ros2 service call /slam_toolbox/save_map slam_toolbox/srv/SaveMap \
  "{name: {data: '$MAPS_DIR/my_map'}}"
sleep 2

# Method 2: Serialize the full pose graph (saves ALL exploration data)
echo ""
echo "Step 2/3: Saving full pose graph (all positions + loop closures)..."
ros2 service call /slam_toolbox/serialize_map slam_toolbox/srv/SerializePoseGraph \
  "{filename: '$MAPS_DIR/my_map'}"
sleep 2

# Method 3: Force map save via map_saver with transient_local QoS
echo ""
echo "Step 3/3: Saving with nav2 map_saver (extended timeout)..."
ros2 run nav2_map_server map_saver_cli \
  -f "$MAPS_DIR/my_map" \
  --ros-args \
  -p save_map_timeout:=10.0 \
  -p free_thresh_default:=0.25 \
  -p occupied_thresh_default:=0.65

echo ""
echo "=== Files saved ==="
ls -lah "$MAPS_DIR/"
echo ""
echo "You should see:"
echo "  my_map.pgm   — the map image"
echo "  my_map.yaml  — map metadata"
echo "  my_map.data  — pose graph (all positions)"
echo "  my_map.posegraph — full SLAM graph"
