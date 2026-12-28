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
