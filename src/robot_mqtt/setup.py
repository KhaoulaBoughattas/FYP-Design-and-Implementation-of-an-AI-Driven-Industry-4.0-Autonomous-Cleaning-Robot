from setuptools import setup

# ── robot_mqtt ───────────────────────────────────────────
package_name = 'robot_mqtt'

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
    description='MQTT Bridge ROS2',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            'mqtt_bridge_node = robot_mqtt.mqtt_bridge_node:main',
        ],
    },
)
