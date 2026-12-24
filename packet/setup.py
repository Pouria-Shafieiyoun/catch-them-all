from setuptools import find_packages, setup

package_name = 'packet'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='pouria_78',
    maintainer_email='pshafiei@students.uni-mainz.de',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [ 'turtle_controller = packet.turtle_controller:main',
                            'turtle_spawner = packet.turtle_spawner:main'
                            
        ],
    },
)
