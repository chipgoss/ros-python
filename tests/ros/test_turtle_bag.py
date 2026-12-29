import pytest

@pytest.mark.ros
def test_turtle_reaches_right_side(bag):
    assert max(bag.xs) > 9           # did he reach the right side?

@pytest.mark.ros
def test_turtle_goes_down(bag):
    assert min(bag.ys) < 3           # did he reach down?
