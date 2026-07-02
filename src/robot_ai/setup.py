from setuptools import setup

package_name = 'robot_ai'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='khawla',
    maintainer_email='khawla@todo.todo',
    description='Robot AI Package',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [

            'anomaly_detector      = robot_ai.anomaly_detector:main',
            'waste_detection_node  = robot_ai.waste_detection_node:main',
            'battery_predictor     = robot_ai.battery_predictor:main',
            'kpi_analyzer          = robot_ai.kpi_analyzer:main',
            'kpi_engine            = robot_ai.kpi_engine:main',
            'ai_controller         = robot_ai.ai_controller:main',
            'mission_optimizer     = robot_ai.mission_optimizer:main',
            'predictive_cleaning   = robot_ai.predictive_cleaning:main',
            'data_logger           = robot_ai.data_logger:main',
        ],
    },
)
