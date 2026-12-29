import pytest
import rclpy                       # ROS for Python
from rclpy.node import Node        # the base for our listener
from turtlesim_msgs.msg import Pose  # the pose message type
import subprocess                  # lets Python run terminal commands

class PoseListener(Node):          # our little ROS listener
    def __init__(self):
        super().__init__('pose_listener')   # give it a name
        self.xs = []                         # empty list to save x values
        self.ys = []
        self.create_subscription(
            Pose, '/turtle1/pose', self.on_pose, 10)  # listen on pose

    def on_pose(self, msg):
        self.xs.append(msg.x)      # every message, save its x
        self.ys.append(msg.y)

@pytest.mark.ros
def test_turtle_reaches_right_side():
    rclpy.init()                          # start ROS
    listener = PoseListener()             # make our listener
    bag = subprocess.Popen(
        ['ros2', 'bag', 'play', 'tests/data/turtle_run',
         '--start-offset', '60'])         # play the bag, skip the dead air

    while bag.poll() is None:             # while the bag is still playing
        rclpy.spin_once(listener, timeout_sec=0.1)  # let ROS hand us messages
    listener.destroy_node()               # clean up the listener
    rclpy.shutdown()                      # stop ROS
    assert max(listener.xs) > 9           # did he reach the right side?

@pytest.mark.ros
def test_turtle_goes_down():
    rclpy.init()                          # start ROS
    listener = PoseListener()             # make our listener
    bag = subprocess.Popen(
        ['ros2', 'bag', 'play', 'tests/data/turtle_run',
         '--start-offset', '60'])         # play the bag, skip the dead air

    while bag.poll() is None:             # while the bag is still playing
        rclpy.spin_once(listener, timeout_sec=0.1)  # let ROS hand us messages
    listener.destroy_node()               # clean up the listener
    rclpy.shutdown()                      # stop ROS
    assert min(listener.ys) < 3           # did he reach down?
