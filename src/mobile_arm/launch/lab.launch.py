from pathlib import Path

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    root = Path(get_package_share_directory('mobile_arm'))
    robot = xacro.process_file(str(root / 'urdf/robot.urdf.xacro')).toxml()
    world = str(root / 'worlds/lab.sdf')
    gui = LaunchConfiguration('gui')
    rviz = LaunchConfiguration('rviz')
    topics = [
        '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
        '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
        '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
        '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
    ] + [f'/arm/j{i}@std_msgs/msg/Float64]gz.msgs.Double' for i in range(1, 7)]

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        ExecuteProcess(cmd=['gz', 'sim', '-r', world], condition=IfCondition(gui)),
        ExecuteProcess(cmd=['gz', 'sim', '-s', '-r', world], condition=UnlessCondition(gui)),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'use_sim_time': True, 'robot_description': robot}]),
        Node(package='ros_gz_bridge', executable='parameter_bridge', arguments=topics,
             parameters=[{'use_sim_time': True}]),
        Node(package='ros_gz_sim', executable='create', output='screen',
             arguments=['-world', 'lab', '-name', 'mobile_arm',
                        '-topic', 'robot_description', '-z', '0.112']),
        Node(package='rviz2', executable='rviz2', condition=IfCondition(rviz),
             arguments=['-d', str(root / 'rviz/lab.rviz')],
             parameters=[{'use_sim_time': True}]),
    ])
