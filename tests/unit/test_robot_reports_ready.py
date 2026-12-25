import subprocess
import sys

def test_robot_reports_ready():
    # Run the robot_status.py script and capture its output.
    result = subprocess.run([sys.executable, 'robot_sim/robot_status.py'], capture_output=True, text=True)

    # Check that the output contains "Status: Ready".
    assert "Status: Ready" in result.stdout, f"Expected 'Status: Ready' in output, but got: {result.stdout}"