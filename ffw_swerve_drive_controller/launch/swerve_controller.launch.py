import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import TimerAction, DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import xacro
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution

def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    
    pkg_dir = get_package_share_directory('ffw_swerve_drive_controller')
    
    xacro_file = os.path.join(pkg_dir, 'config', 'herkules.urdf.xacro')
    controller_config = os.path.join(pkg_dir, 'config', 'herkules_controller.yaml')
    rviz_config_file = os.path.join(pkg_dir, 'config', 'rviz_config_saved.rviz') 
    
    if not os.path.exists(xacro_file):
        raise FileNotFoundError(f"XACRO file not found at: {xacro_file}")
    try:
        doc = xacro.process_file(xacro_file)
        robot_urdf = doc.toxml()
    except Exception as e:
        print(f"Error processing XACRO file: {e}")
        return LaunchDescription([])
    
    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{
            'robot_description': robot_urdf,
            'use_sim_time': use_sim_time,
            'publish_frequency': 100.0 ,
            'transform_tolerance': 5.0,
        }],
        output='screen'
    ) 

    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                get_package_share_directory('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            ])
        ),
        launch_arguments={'gz_args': '-r empty.sdf'}.items() 
    )

    robot_spawner = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'swerve_robot',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.5'
        ],
        output='screen',
    )
    
    clock_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='clock_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock'
        ],
        output='screen'
    )
    controller_spawners = TimerAction(
        period=5.0,
        actions=[
            Node(
                package='tf2_ros',
                executable='static_transform_publisher',
                name='static_odom_tf',
                arguments=['0', '0', '0', '0', '0', '0', 'odom', 'base_link'],
                output='screen',
            ),
            Node(
             package='controller_manager',
              executable='spawner',
               arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
                output='screen'
            ), 
            Node(
                package='controller_manager',
                executable='spawner',
                arguments=['ffw_swerve_drive_controller', '--controller-manager', '/controller_manager', '-p', controller_config],
                output='screen'
            ),
        ]
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_file],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation (Gazebo Sim) clock if true'
        ),
        
        gazebo_launch,
        clock_bridge,
        
        TimerAction(
            period=2.0,
            actions=[
                rsp_node,
                robot_spawner,
                rviz_node,
            ]
        ),
        
        controller_spawners,
    ])