import pytest

from robot_sim.fake_robot import FakeRobot

@pytest.fixture
def robot():
    return FakeRobot()
