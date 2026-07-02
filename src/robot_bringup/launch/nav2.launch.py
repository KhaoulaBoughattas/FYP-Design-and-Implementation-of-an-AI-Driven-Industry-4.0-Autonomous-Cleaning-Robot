"""
nav2.launch.py — FIXED: map_server lifecycle timeout
Fix: yaml_filename in nav2_params.yaml directly,
     bond_timeout increased, autostart with delay
"""
import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    pkg_nav    = get_package_share_directory('robot_navigation')
    nav2_params = os.path.join(pkg_nav, 'config', 'nav2_params.yaml')

    map_arg  = DeclareLaunchArgument(
        'map',
        default_value=os.path.expanduser(
            '~/cleaning_robot_ws/maps/my_map.yaml'),
        description='Map yaml')
    map_path = LaunchConfiguration('map')

    remappings = [('/cmd_vel', '/nav_cmd_vel')]

    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[nav2_params,
                    {'yaml_filename': map_path},
                    {'use_sim_time': True}])

    amcl = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        output='screen',
        parameters=[nav2_params, {'use_sim_time': True}])

    controller = Node(
        package='nav2_controller',
        executable='controller_server',
        name='controller_server',
        output='screen',
        remappings=remappings,
        parameters=[nav2_params, {'use_sim_time': True}])

    planner = Node(
        package='nav2_planner',
        executable='planner_server',
        name='planner_server',
        output='screen',
        parameters=[nav2_params, {'use_sim_time': True}])

    bt_navigator = Node(
        package='nav2_bt_navigator',
        executable='bt_navigator',
        name='bt_navigator',
        output='screen',
        remappings=remappings,
        parameters=[nav2_params, {'use_sim_time': True}])

    behaviors = Node(
        package='nav2_behaviors',
        executable='behavior_server',
        name='behavior_server',
        output='screen',
        parameters=[nav2_params, {'use_sim_time': True}])

    # FIXED: lifecycle manager starts with delay (3s)
    # so all nodes are fully ready before transitions
    lifecycle = TimerAction(period=3.0, actions=[
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_navigation',
            output='screen',
            parameters=[{
                'use_sim_time':   True,
                'autostart':      True,
                'bond_timeout':   4.0,   # FIXED: was 0.0 → timeout
                'node_names': [
                    'map_server', 'amcl',
                    'controller_server', 'planner_server',
                    'bt_navigator', 'behavior_server'
                ]
            }])
    ])

    return LaunchDescription([
        map_arg,
        map_server, amcl, controller,
        planner, bt_navigator, behaviors,
        lifecycle,  # starts 3s after others
    ])

