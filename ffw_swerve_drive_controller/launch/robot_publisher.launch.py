from launch import LaunchDescription
from launch.actions import ExecuteProcess
import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_share = get_package_share_directory('ffw_swerve_drive_controller')
    script_path = os.path.join(pkg_share, 'robot_publisher.py')
    return LaunchDescription([
        ExecuteProcess(
            cmd=['python3', script_path],
            output='screen'
        )
    ])
