# 🧹 Cleaning Robot – ROS2 Project

This project contains a Cleaning Robot developed using ROS2.

The robot is described using URDF/XACRO and visualized using RViz2.

---

## 📁 Project Structure

cleaning_robot_ws/
├── src/
│   ├── my_robot_pkg/
│   └── robot_description/
├── build/
├── install/
└── log/

---

## ⚙️ Requirements

- Ubuntu 22.04
- ROS2 Humble
- RViz2
- colcon build tool

Install colcon if needed:

sudo apt install python3-colcon-common-extensions

---

## 🚀 Build Instructions

1. Go to workspace:

cd ~/cleaning_robot_ws

2. Source ROS2:

source /opt/ros/humble/setup.bash

3. Build workspace:

colcon build --symlink-install

4. Source workspace:

source install/setup.bash

---

## ▶️ Run the Robot

Launch visualization:

ros2 launch robot_description display.launch.py

RViz2 will open and display the cleaning robot.

---

## 🔄 Reopen the Project Later

Every time you open a new terminal:

cd ~/cleaning_robot_ws
source /opt/ros/humble/setup.bash
source install/setup.bash

---

## 🛠 Clean and Rebuild

Clean workspace:

rm -rf build install log

Rebuild:

colcon build --symlink-install

---

## 👩‍💻 Author

Khawla Boughattas

---

## 📌 Future Improvements

- Add Gazebo simulation
- Add SLAM
- Add Navigation2
- Implement obstacle avoidance
