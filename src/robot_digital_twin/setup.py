from setuptools import setup

# ── robot_digital_twin ───────────────────────────────────
package_name = 'robot_digital_twin'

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
    description='Digital Twin Node',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            'digital_twin_node = robot_digital_twin.digital_twin_node:main',
            'analytics_node    = robot_digital_twin.analytics_node:main',
            'dashboard_bridge  = robot_digital_twin.dashboard_bridge:main',
            'logger_node       = robot_digital_twin.logger_node:main',
        ],
    },
)
