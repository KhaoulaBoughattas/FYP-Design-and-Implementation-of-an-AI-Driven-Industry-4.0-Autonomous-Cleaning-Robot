import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch.conditions import IfCondition
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    # Packages
    pkg_desc = get_package_share_directory('robot_description')
    pkg_nav  = get_package_share_directory('robot_navigation')

    # Launch arguments
    mode = LaunchConfiguration('mode')
    map_path = LaunchConfiguration('map')

    mode_arg = DeclareLaunchArgument(
        'mode',
        default_value='slam',
        description='slam = build map, nav = navigation'
    )

    map_arg = DeclareLaunchArgument(
        'map',
        default_value=os.path.expanduser('~/cleaning_robot_ws/maps/my_map.yaml'),
        description='Map file (used in nav mode)'
    )

    # Robot description
    urdf_file = os.path.join(pkg_desc, 'urdf', 'cleaning_robot.urdf')
    with open(urdf_file, 'r') as f:
        robot_description = f.read()

    # ✅ Use safe default world (FIXED)
    world_file = "/usr/share/gazebo-11/worlds/empty.world"

    nav2_params = os.path.join(pkg_nav, 'config', 'nav2_params.yaml')

    # Gazebo
    gazebo = ExecuteProcess(
        cmd=[
            'gazebo',
            '--verbose',
            '-s', 'libgazebo_ros_factory.so',
            '-s', 'libgazebo_ros_init.so',
            world_file
        ],
        output='screen'
    )

    # Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }],
        output='screen'
    )

    # Spawn robot
    spawn_robot = TimerAction(
        period=3.0,
        actions=[Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-entity', 'cleaning_robot',
                '-topic', 'robot_description',
                '-x', '0.0', '-y', '0.3', '-z', '0.05',
                '-Y', '1.5708'
            ],
            output='screen'
        )]
    )

    # =========================
    # ✅ SLAM (ONLY in slam mode)
    # =========================
    slam_node = TimerAction(
        period=5.0,
        actions=[Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[{
                'use_sim_time': True,
                'odom_frame': 'odom',
                'map_frame': 'map',
                'base_frame': 'base_footprint',
                'scan_topic': '/scan',
                'mode': 'mapping'
            }]
        )],
        condition=IfCondition(
            PythonExpression(["'", mode, "' == 'slam'"])
        )
    )

    # =========================
    # ✅ NAV2 (ONLY in nav mode)
    # =========================
    nav2_nodes = TimerAction(
        period=6.0,
        actions=[

            Node(
                package='nav2_map_server',
                executable='map_server',
                name='map_server',
                output='screen',
                parameters=[nav2_params, {'yaml_filename': map_path}, {'use_sim_time': True}]
            ),

            Node(
                package='nav2_amcl',
                executable='amcl',
                name='amcl',
                output='screen',
                parameters=[nav2_params, {'use_sim_time': True}]
            ),

            Node(
                package='nav2_controller',
                executable='controller_server',
                name='controller_server',
                output='screen',
                parameters=[nav2_params, {'use_sim_time': True}]
            ),

            Node(
                package='nav2_planner',
                executable='planner_server',
                name='planner_server',
                output='screen',
                parameters=[nav2_params, {'use_sim_time': True}]
            ),

            Node(
                package='nav2_bt_navigator',
                executable='bt_navigator',
                name='bt_navigator',
                output='screen',
                parameters=[nav2_params, {'use_sim_time': True}]
            ),

            Node(
                package='nav2_recoveries',
                executable='recoveries_server',
                name='recoveries_server',
                output='screen',
                parameters=[nav2_params, {'use_sim_time': True}]
            ),

            Node(
                package='nav2_lifecycle_manager',
                executable='lifecycle_manager',
                name='lifecycle_manager_navigation',
                output='screen',
                parameters=[{
                    'use_sim_time': True,
                    'autostart': True,
                    'node_names': [
                        'map_server',
                        'amcl',
                        'controller_server',
                        'planner_server',
                        'bt_navigator',
                        'recoveries_server'
                    ]
                }]
            ),
        ],
        condition=IfCondition(
            PythonExpression(["'", mode, "' == 'nav'"])
        )
    )

    # =========================
    # ✅ ROBOT LOGIC (NAV ONLY)
    # =========================
    functional_nodes = TimerAction(
        period=7.0,
        actions=[

            Node(package='robot_vision', executable='human_detection'),
            Node(package='robot_safety', executable='safety_node'),
            Node(package='robot_indicators', executable='indicator_node'),
            Node(package='robot_battery', executable='battery_node'),
            Node(package='robot_cleaning', executable='cleaning_node'),

            Node(
                package='robot_coverage',
                executable='coverage_node',
                parameters=[{
                    'map_width': 9.5,
                    'map_height': 7.5,
                    'row_spacing': 0.4,
                    'dock_x': 0.0,
                    'dock_y': 0.0
                }]
            ),

            Node(
                package='robot_mission',
                executable='mission_node',
                parameters=[{'dock_x': 0.0, 'dock_y': 0.0}]
            ),

            Node(package='robot_cmd_mux', executable='cmd_vel_mux'),
            Node(package='robot_navigation', executable='navigation_node'),
        ],
        condition=IfCondition(
            PythonExpression(["'", mode, "' == 'nav'"])
        )
    )

    # RViz (optional, here for SLAM)
    rviz = TimerAction(
        period=5.0,
        actions=[Node(
            package='rviz2',
            executable='rviz2',
            parameters=[{'use_sim_time': True}],
            output='screen'
        )],
        condition=IfCondition(
            PythonExpression(["'", mode, "' == 'slam'"])
        )
    )

    return LaunchDescription([
        mode_arg,
        map_arg,
        gazebo,
        robot_state_publisher,
        spawn_robot,
        slam_node,
        nav2_nodes,
        functional_nodes,
        rviz,
    ])
