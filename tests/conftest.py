import pytest
import time
import subprocess

from robot_sim.fake_robot import FakeRobot


#Make a fixture called robot that returns FakeRobot(). Then each test takes robot as a parameter, and you delete that first line.
@pytest.fixture
def robot():
    return FakeRobot()

@pytest.fixture
def talker():
    proc = subprocess.Popen(["python3", "robot_sim/talker.py"])
    time.sleep(1)
    yield proc
    proc.terminate()

# Bag fixture that runs the bag file in a subprocess.
@pytest.fixture(scope="module")
def bag():
    proc = subprocess.Popen(["ros2", "bag", "play", "tests/data/turtle_run",
         '--start-offset', '60'])
    time.sleep(1)
    yield proc
    proc.terminate()