import pytest
import subprocess
import rclpy
import time

from rclpy.node import Node        # the base for our listener
from turtlesim_msgs.msg import Pose  # the pose message type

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

# Bag fixture that runs the bag file in a subprocess.
@pytest.fixture(scope="module")
def bag():
    rclpy.init()                          # start ROS
    listener = PoseListener()             # make our listener
    proc = subprocess.Popen(["ros2", "bag", "play", "tests/data/turtle_run",
         '--start-offset', '60'])
    while proc.poll() is None:             # while the bag is still playing
        rclpy.spin_once(listener, timeout_sec=0.1)  # let ROS hand us messages
    listener.destroy_node()               # clean up the listener
    rclpy.shutdown()                      # stop ROS
    yield listener

# Publisher node: talks on the chatter topic
@pytest.fixture
def talker():
    proc = subprocess.Popen(["python3", "robot_sim/talker.py"])
    time.sleep(1)
    yield proc
    proc.terminate()

# Listener node: listens on the chatter topic
@pytest.fixture
def listener():
    rclpy.init()
    node = Node('test_listener')
    yield node
    node.destroy_node()
    rclpy.shutdown()