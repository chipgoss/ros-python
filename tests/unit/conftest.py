import pytest

@pytest.fixture
def log_lines():
    with open('tests/data/robot.log', 'r') as log_file:
        lines = log_file.readlines()
    return lines