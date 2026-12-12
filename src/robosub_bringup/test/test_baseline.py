"""Exercise the installed launch, parameter file, and ROS message transport."""

import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_testing.actions
import rclpy
from std_msgs.msg import String


def generate_test_description():
    launch_file = get_package_share_path('robosub_bringup') / 'launch' / 'baseline.launch.py'
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(launch_file)),
            launch_arguments={'params_file': str(Path(__file__).with_name('override.yaml'))}.items(),
        ),
        launch_testing.actions.ReadyToTest(),
    ])


class TestBaseline(unittest.TestCase):
    def test_invalid_configuration_fails_launch(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / 'missing.yaml'
            invalid = Path(directory) / 'invalid.yaml'
            invalid.write_text(
                '/robosub/baseline/baseline_heartbeat:\n'
                '  ros__parameters:\n'
                '    message: 42\n',
                encoding='utf-8',
            )
            for config in (missing, invalid):
                with self.subTest(config=config.name):
                    result = subprocess.run(
                        ['ros2', 'launch', 'robosub_bringup', 'baseline.launch.py',
                         f'params_file:={config}'],
                        cwd=directory, capture_output=True, text=True, timeout=8,
                    )
                    self.assertGreater(result.returncode, 0, result.stdout + result.stderr)

    def test_heartbeat_uses_overridden_yaml(self):
        messages = []
        rclpy.init()
        try:
            node = rclpy.create_node('baseline_smoke_test')
            try:
                node.create_subscription(
                    String, '/robosub/baseline/heartbeat',
                    lambda message: messages.append(message.data), 10,
                )
                deadline = time.monotonic() + 15.0
                while not messages and time.monotonic() < deadline:
                    rclpy.spin_once(node, timeout_sec=0.25)
                self.assertTrue(messages, 'No heartbeat received within 15 seconds')
                self.assertEqual(messages[0], 'override from smoke test')
            finally:
                node.destroy_node()
        finally:
            rclpy.try_shutdown()
