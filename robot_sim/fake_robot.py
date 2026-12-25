
class FakeRobot:
    def __init__(self):
        self.name = "Fake Robot"
        self.version = "1.0"
        self.battery_level = 100
        self.ready_checks = 0

    def greet(self):
        return f"Hello, I am {self.name} version {self.version}."

    def get_battery_level(self):
        return self.battery_level

    def drive(self):
        self.battery_level -= 10
        self.battery_level = max(self.battery_level, 0)  # Ensure battery doesn't go below 0

    def charge(self):
        self.battery_level = 100  # Simulate charging to full battery

    def is_ready(self):
        self.ready_checks += 1
        return self.ready_checks >= 3  # Simulate that the robot becomes ready after 3 checks