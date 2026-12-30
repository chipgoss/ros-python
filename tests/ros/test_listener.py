import pytest
import time
import rclpy
from std_msgs.msg import String

@pytest.mark.ros
def test_talker_keeps_talking(listener, talker):
    heard = []

    def on_message(msg):
        heard.append(msg.data)

    listener.create_subscription(String, 'chatter', on_message, 10)

    deadline = time.time() + 8
    while time.time() < deadline:
        rclpy.spin_once(listener, timeout_sec=0.1)

    assert len(heard) >= 3, "Expected at least 3 messages, but heard only {}".format(len(heard))
    assert heard[0] == "hello robot"