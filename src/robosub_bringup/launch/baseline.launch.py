"""Start the hardware-free RoboSub workspace baseline."""

from pathlib import Path

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def _check_exit(event, context):
    if not context.is_shutdown:
        raise RuntimeError(f'Baseline heartbeat exited unexpectedly (status {event.returncode})')


def _start_heartbeat(context):
    params_file = LaunchConfiguration('params_file').perform(context)
    if not Path(params_file).is_file():
        raise RuntimeError(f'Baseline parameter file does not exist or is not a file: {params_file}')
    return [Node(
        package='robosub_bringup',
        executable='heartbeat',
        namespace='robosub/baseline',
        name='baseline_heartbeat',
        parameters=[params_file],
        output='screen',
        on_exit=_check_exit,
    )]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'params_file',
            default_value=PathJoinSubstitution([
                FindPackageShare('robosub_bringup'), 'config', 'baseline.yaml',
            ]),
            description='Path to the ROS parameter YAML for /robosub/baseline/baseline_heartbeat',
        ),
        OpaqueFunction(function=_start_heartbeat),
    ])
