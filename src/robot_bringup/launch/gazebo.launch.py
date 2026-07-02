"""
gazebo.launch.py — Leoni Factory Full Autonomous Simulation
============================================================
Starts everything automatically. Robot navigates alone.

PHASE 1 — Build map (FIRST TIME ONLY):
  Terminal 1: ros2 launch robot_bringup gazebo.launch.py mode:=slam
  Terminal 2: ros2 run teleop_twist_keyboard teleop_twist_keyboard
              (drive all corridors once)
  Terminal 3: bash ~/cleaning_robot_ws/save_map.sh
              (then Ctrl+C Terminal 1)

PHASE 2 — Autonomous mission:
  Terminal 1: ros2 launch robot_bringup gazebo.launch.py mode:=nav
  Terminal 2: ros2 topic pub /mission_start std_msgs/msg/Bool '{data: true}' --once
              (after RViz opens and map appears — set 2D Pose at dock 0.75,0.75)
"""

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    pkg_desc = get_package_share_directory('robot_description')
    pkg_slam = get_package_share_directory('robot_slam')
    pkg_nav  = get_package_share_directory('robot_navigation')

    mode_arg = DeclareLaunchArgument(
        'mode', default_value='slam',
        description='slam = build map,  nav = autonomous mission')

    map_arg = DeclareLaunchArgument(
        'map',
        default_value=os.path.expanduser(
            '~/cleaning_robot_ws/maps/my_map.yaml'),
        description='Map yaml file for nav mode')

    mode     = LaunchConfiguration('mode')
    map_path = LaunchConfiguration('map')
    slam_params = os.path.join(pkg_slam, 'config', 'slam_toolbox_params.yaml')
    nav2_params = os.path.join(pkg_nav,  'config', 'nav2_params.yaml')

    urdf_file = os.path.join(pkg_desc, 'urdf', 'cleaning_robot.urdf')
    with open(urdf_file, 'r') as f:
        robot_description = f.read()

    world_file = os.path.join(pkg_desc, 'worlds', 'leoni_factory.world')

    # ── Gazebo ───────────────────────────────────────────────────
    gazebo = ExecuteProcess(
        cmd=['gazebo', '--verbose',
             '-s', 'libgazebo_ros_factory.so',
             '-s', 'libgazebo_ros_init.so',
             world_file],
        output='screen'
    )

    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description,
                     'use_sim_time': True}],
        output='screen'
    )

    # Spawn at dock bottom-left, facing east
    spawn = TimerAction(period=4.0, actions=[
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=['-entity', 'cleaning_robot',
                       '-topic',  'robot_description',
                       '-x', '1.5', '-y', '1.5',
                       '-z', '0.05', '-Y', '0.0'],
            output='screen'
        )
    ])

    # ── SLAM mode ───────────────────────────────────────────────
    slam = TimerAction(period=6.0, actions=[
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox', output='screen',
            parameters=[slam_params, {'use_sim_time': True}]
        )
    ])

    # ── Nav2 full stack (nav mode) ───────────────────────────────
    # Nav2 cmd_vel remapped to /nav_cmd_vel so our mux handles priority
    nav2_stack = TimerAction(period=6.0, actions=[
        Node(package='nav2_map_server', executable='map_server',
             name='map_server', output='screen',
             parameters=[nav2_params,
                         {'yaml_filename': map_path},
                         {'use_sim_time': True}]),
        Node(package='nav2_amcl', executable='amcl',
             name='amcl', output='screen',
             parameters=[nav2_params, {'use_sim_time': True}]),
        Node(package='nav2_controller', executable='controller_server',
             name='controller_server', output='screen',
             parameters=[nav2_params, {'use_sim_time': True}],
             # Remap Nav2 output → our mux input
             remappings=[('/cmd_vel', '/nav_cmd_vel')]),
        Node(package='nav2_planner', executable='planner_server',
             name='planner_server', output='screen',
             parameters=[nav2_params, {'use_sim_time': True}]),
        Node(package='nav2_bt_navigator', executable='bt_navigator',
             name='bt_navigator', output='screen',
             parameters=[nav2_params, {'use_sim_time': True}]),
        Node(package='nav2_behaviors', executable='behavior_server',
             name='behavior_server', output='screen',
             parameters=[nav2_params, {'use_sim_time': True}]),
        Node(package='nav2_lifecycle_manager',
             executable='lifecycle_manager',
             name='lifecycle_manager_nav', output='screen',
             parameters=[{
                 'use_sim_time': True,
                 'autostart': True,
                 'node_names': ['map_server', 'amcl',
                                'controller_server', 'planner_server',
                                'bt_navigator', 'behavior_server']
             }]),
    ])

    # ── All robot functional nodes ───────────────────────────────
    robot_nodes = TimerAction(period=7.0, actions=[
        Node(package='robot_safety',     executable='safety_node',
             name='safety_node',          output='screen'),
        Node(package='robot_indicators', executable='indicator_node',
             name='indicator_node',       output='screen'),
        Node(package='robot_battery',    executable='battery_node',
             name='battery_node',         output='screen'),
        Node(package='robot_cleaning',   executable='cleaning_node',
             name='cleaning_node',        output='screen'),
        Node(package='robot_coverage',   executable='coverage_node',
             name='coverage_node',        output='screen',
             parameters=[{
                 'map_width':   19.5,
                 'map_height':  23.5,
                 'row_spacing': 0.4,
                 'dock_x':      0.75,
                 'dock_y':      0.75,
             }]),
        Node(package='robot_mission',    executable='mission_node',
             name='mission_node',         output='screen',
             parameters=[{'dock_x': 1.5, 'dock_y': 1.5}]),
        Node(package='robot_cmd_mux',    executable='cmd_vel_mux',
             name='cmd_vel_mux',          output='screen'),
	Node(package='robot_vision', executable='yolo_detector',
	     name='yolo_detector', output='screen'),
        Node(package='robot_logger',     executable='logger_node',
             name='logger_node',          output='screen'),
    ])

    # ── RViz ─────────────────────────────────────────────────────
    rviz_config = os.path.join(pkg_desc, 'rviz', 'robot.rviz')
    rviz = TimerAction(period=6.0, actions=[
        Node(package='rviz2', executable='rviz2', name='rviz2',
             arguments=['-d', rviz_config],
             parameters=[{'use_sim_time': True}], output='screen')
    ])

    return LaunchDescription([
        mode_arg, map_arg,
        gazebo, rsp, spawn,
        slam,        # used in slam mode
        nav2_stack,  # used in nav mode (lifecycle manager handles startup)
        robot_nodes,
        rviz,
    ])
