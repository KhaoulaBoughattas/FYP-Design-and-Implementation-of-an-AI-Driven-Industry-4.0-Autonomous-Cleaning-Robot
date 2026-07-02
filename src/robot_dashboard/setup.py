from setuptools import setup
from glob import glob
import os

package_name = 'robot_dashboard'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],

    data_files=[

        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),

        ('share/' + package_name,
         ['package.xml']),

        (
            os.path.join('share', package_name, 'templates'),
            glob('robot_dashboard/templates/*.html')
        ),
    ],

    install_requires=['setuptools'],
    zip_safe=True,

    maintainer='khawla',
    maintainer_email='khawla@todo.todo',

    description='Digital Twin Dashboard',

    license='Apache License 2.0',

    entry_points={
        'console_scripts': [
            'dashboard_server = robot_dashboard.dashboard_server:main',
        ],
    },
)
