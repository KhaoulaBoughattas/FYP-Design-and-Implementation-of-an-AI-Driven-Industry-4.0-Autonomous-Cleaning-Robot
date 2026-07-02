from setuptools import setup

package_name = 'robot_bi'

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
    description='Industrial BI Platform',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            'data_logger      = robot_bi.data_logger:main',
            'kpi_aggregator   = robot_bi.kpi_aggregator:main',
        ],
    },
)
