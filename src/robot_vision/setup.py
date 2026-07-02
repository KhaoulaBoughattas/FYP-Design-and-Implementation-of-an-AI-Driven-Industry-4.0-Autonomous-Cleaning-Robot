from setuptools import setup

package_name = 'robot_vision'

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
    description='Industrial Vision AI',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            'yolo_detector      = robot_vision.yolo_detector:main',
            'human_detection    = robot_vision.human_detection:main',
            'vision_tracker     = robot_vision.vision_tracker:main',
            'safety_ai          = robot_vision.safety_ai:main',
            'heatmap_generator  = robot_vision.heatmap_generator:main',
        ],
    },
)
