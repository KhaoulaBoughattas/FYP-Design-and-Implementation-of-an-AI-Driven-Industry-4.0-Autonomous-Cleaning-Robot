FROM osrf/ros:humble-desktop

SHELL ["/bin/bash", "-c"]

# ==========================================
# System dependencies
# ==========================================

RUN apt update && apt install -y \
    python3-pip \
    python3-colcon-common-extensions \
    build-essential \
    git \
    curl \
    wget \
    nano \
    ros-humble-navigation2 \
    ros-humble-nav2-bringup \
    ros-humble-slam-toolbox \
    ros-humble-tf2-tools \
    ros-humble-rviz2 \
    ros-humble-xacro \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-gazebo-plugins \
    && rm -rf /var/lib/apt/lists/*

# ==========================================
# Python dependencies
# ==========================================

RUN pip3 install --no-cache-dir \
    ultralytics \
    opencv-python \
    paho-mqtt \
    fastapi \
    uvicorn \
    pandas \
    numpy \
    matplotlib \
    scikit-learn \
    sqlalchemy

# ==========================================
# Workspace
# ==========================================

WORKDIR /ws

COPY ./src /ws/src

# ==========================================
# Build ROS2 workspace
# ==========================================

RUN source /opt/ros/humble/setup.bash && \
    colcon build

# ==========================================
# Auto source ROS
# ==========================================

RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc && \
    echo "source /ws/install/setup.bash" >> ~/.bashrc

CMD ["bash"]
