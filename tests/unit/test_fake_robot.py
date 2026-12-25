import time

def test_battery_starts_full(robot):
    assert robot.get_battery_level() == 100, "Battery level should start at 100%"

def test_battery_drains_when_driving(robot):
    robot.drive()  # driving costs 10 battery
    assert robot.get_battery_level() == 90, "Battery level should decrease after driving"

def test_battery_never_goes_below_zero(robot):
    for _ in range(11):  # drive 11 times, which would drain 110 battery
        robot.drive()
    assert robot.get_battery_level() == 0, "Battery level should never go below 0%"

#Make a robot, drive it twice, then charge it, and check the battery is back to exactly 100.
def test_charge_fills_battery(robot):
    for _ in range(2):  # drive twice
        robot.drive()  # drain some battery
    robot.charge()  # simulate charging
    assert robot.get_battery_level() == 100, "Battery level should be full after charging"

#The test goes like this. Make a robot. Keep asking is_ready, up to ten tries. Stop as soon as it says yes. Then check it actually became ready.
def test_robot_becomes_ready(robot):
    ready = False
    for _ in range(10):  # try up to 10 times
        if robot.is_ready():
            ready = True
            break
    assert ready, "Robot should become ready within 10 tries"

def test_polling(robot):
    deadline = time.time() + 5
    ready = False
    while time.time() < deadline:
        if robot.is_ready():
            ready = True
            break
        time.sleep(0.5)
    assert ready, "Robot did not become ready within the deadline"