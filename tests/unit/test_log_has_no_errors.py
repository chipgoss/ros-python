def test_log_has_no_errors():
    with open('tests/data/robot.log', 'r') as log_file:
        lines = log_file.readlines()
    # Check for lines that contain "error" (case insensitive) and assert that there are none.
    error_lines = [(number, line) for number, line in enumerate(lines, start=1) if "error" in line.lower()]
    assert not error_lines, f"Expected no error lines, but found: {error_lines}"

def test_log_has_no_warn():
    expected = ["Obstacle detected"]
    with open('tests/data/robot.log', 'r') as log_file:
        lines = log_file.readlines()
    # Drop expected warnings before checking whether any unexpected warn lines remain.
    warn_lines = [
        (number, line)
        for number, line in enumerate(lines, start=1)
        if "warn" in line.lower()
        and not any(message.lower() in line.lower() for message in expected)
    ]
    assert warn_lines == []