import pytest
import rclpy                       # ROS for Python
from rclpy.node import Node        # the base for our listener
from turtlesim_msgs.msg import Pose  # the pose message type
import subprocess                  # lets Python run terminal commands


@pytest.mark.ros
def test_turtle_reaches_right_side(bag):
    assert max(bag.xs) > 9           # did he reach the right side?

@pytest.mark.ros
def test_turtle_goes_down(bag):
    assert min(bag.ys) < 3           # did he reach down?
