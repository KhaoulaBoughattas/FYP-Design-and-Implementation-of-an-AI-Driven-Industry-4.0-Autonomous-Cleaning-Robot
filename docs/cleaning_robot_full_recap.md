
# Industrial Cleaning Robot – Full Software Recap

## 1. Development Environment
- OS: Ubuntu (VirtualBox)
- ROS2 Workspace: ~/cleaning_robot_ws
- Language: C++
- Build system: colcon
- ROS2 middleware: rclcpp

Install essential tools:

sudo apt update
sudo apt install build-essential cmake git
sudo apt install ros-humble-desktop
sudo apt install python3-colcon-common-extensions

Source ROS2:

source /opt/ros/humble/setup.bash

Add to bash:

echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc


## 2. Workspace Creation

mkdir -p ~/cleaning_robot_ws/src
cd ~/cleaning_robot_ws
colcon build

Source workspace:

source install/setup.bash


## 3. Robot Simulation

### RViz (Visualization)

Used to visualize:
- Robot model
- Laser scans
- Navigation
- TF frames

Run:

rviz2


### Gazebo (Simulation)

Used to simulate:
- Physics
- Sensors
- Motors

Run:

gazebo


## 4. ROS2 Packages Structure

cleaning_robot_ws/src

robot_bringup
robot_navigation
robot_cleaning
robot_battery
robot_safety
robot_mission
robot_indicators
robot_description


## 5. Robot Description (URDF)

Contains robot model used in RViz and Gazebo.

robot_description/
  urdf/
  launch/

Launch:

ros2 launch robot_description display.launch.py


## 6. Navigation System

Topics:

/cmd_vel
/odom
/scan
/map


## 7. Battery Monitoring Node

Topic:

/battery_level

Message:

std_msgs/Float32


## 8. Cleaning Motor Controller

Topic:

/cleaning_motor_cmd

Message:

std_msgs/Bool

True → ON
False → OFF


## 9. Safety System

Topic:

/safety_indicator

Values:

GREEN_SAFE
RED_STOP
RED_BLINK_BUZZER_ON

When safety active:
- robot stops
- cleaning motor stops


## 10. Mission State Machine

States:

IDLE
CLEANING
RETURN_TO_DOCK
CHARGING
SAFE_STOP

Transitions:

Start mission → CLEANING
Low battery → RETURN_TO_DOCK
Battery full → IDLE
Safety triggered → SAFE_STOP


## 11. Mission Node

Package:

robot_mission

Run:

ros2 run robot_mission mission_node


## 12. Indicators Node

Controls LEDs and buzzer.

Topic:

/robot_indicator


## 13. Build System

cd ~/cleaning_robot_ws
colcon build

source install/setup.bash


## 14. Running Full Robot Software

Terminal 1
ros2 run robot_battery battery_node

Terminal 2
ros2 run robot_safety safety_node

Terminal 3
ros2 run robot_cleaning cleaning_node

Terminal 4
ros2 run robot_mission mission_node

Terminal 5
ros2 run robot_indicators indicators_node


## 15. Testing Topics

ros2 topic list

ros2 topic echo /battery_level

Start mission:

ros2 topic pub /mission_start std_msgs/msg/Bool "data: true"


## 16. Final Architecture

User Command
      ↓
Mission State Machine
      ↓
Navigation
      ↓
Motor Controller
      ↓
Robot Hardware

Parallel systems:

Battery Monitor
Safety Monitor
Indicators
Cleaning Motor


## 17. Industrial Prototype Status

Completed:
- Simulation (RViz + Gazebo)
- Safety system
- Mission state machine
- Battery monitoring
- Cleaning motor control
- Indicator system

Next improvements:
- SLAM navigation
- Docking system
- Real hardware drivers
- Autonomous cleaning planning
