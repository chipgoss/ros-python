def test_log_has_no_errors(log_lines):
    # Check for lines that contain "error" (case insensitive) and assert that there are none.
    error_lines = [(number, line) for number, line in enumerate(log_lines, start=1) if "error" in line.lower()]
    assert not error_lines, f"Expected no error lines, but found: {error_lines}"

def test_log_has_no_warn(log_lines):
    expected = ["Obstacle detected"]
    # Drop expected warnings before checking whether any unexpected warn lines remain.
    warn_lines = [
        (number, line)
        for number, line in enumerate(log_lines, start=1)
        if "warn" in line.lower() 
        and not any(message.lower() in line.lower() for message in expected)
    ]
    assert warn_lines == []