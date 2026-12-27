from launch import LaunchDescription
from launch_ros.actions import Node
import os
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    ld = LaunchDescription()


    config = os.path.join(
        get_package_share_directory('my_robot_bringup'),
        'config',
        'catch_them_all.yaml'
    )

    turtlesim = Node(
        package="turtlesim",
        executable="turtlesim_node"
        
    )

    spawner = Node(
        package="packet",
        executable="turtle_spawner",
        parameters=[config]
    )
    controller = Node(
        package="packet",
        executable="turtle_controller",
        parameters=[config]
    )

    ld.add_action(turtlesim)

    ld.add_action(spawner)
    ld.add_action(controller)




    return ld