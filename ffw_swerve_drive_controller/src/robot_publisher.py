#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from rclpy.qos import QoSProfile, HistoryPolicy, ReliabilityPolicy, DurabilityPolicy
import subprocess

class RobotPublisher(Node):
    def __init__(self):
        super().__init__('robot_publisher')

        # QoS: must have history and depth for transient_local
        qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL
        )

        self.pub = self.create_publisher(String, 'robot_description', qos)

        # Load URDF from xacro
        self.urdf = self.load_urdf_from_xacro()

        # Timer to publish periodically
        self.timer = self.create_timer(1.0, self.publish_robot_description)

    def load_urdf_from_xacro(self):
        xacro_file = '/home/prajwal-mangaluru/git/ros2_ws/src/ffw_swerve_drive_controller/config/robot.urdf.xacro'
        # Run xacro to convert to URDF
        urdf_string = subprocess.check_output(['xacro', xacro_file]).decode('utf-8')
        return urdf_string

    def publish_robot_description(self):
        msg = String()
        msg.data = self.urdf
        self.pub.publish(msg)
        #self.get_logger().info("Published robot_description")

def main(args=None):
    rclpy.init(args=args)
    node = RobotPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
