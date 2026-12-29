import time
import pytest
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

@pytest.fixture
def listener():
    rclpy.init()
    node = Node('test_listener')
    yield node
    node.destroy_node()
    rclpy.shutdown()

@pytest.mark.ros
def test_talker_says_hello(listener, talker):
    heard = []

    def on_message(msg):
        heard.append(msg.data)

    listener.create_subscription(String, 'chatter', on_message, 10)

    deadline = time.time() + 5
    while not heard and time.time() < deadline:
        rclpy.spin_once(listener, timeout_sec=0.1)

    assert heard, "Heard nothing on chatter within 5 seconds"
    assert heard[0] == "hello robot"
