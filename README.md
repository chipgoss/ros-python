# ROS 2 + Python Testing Practice

![Unit tests](https://github.com/chipgoss/ros-python/actions/workflows/tests.yaml/badge.svg)

A practice framework for testing robot software with **Python**, **pytest**, and **ROS 2**.

The idea is simple: give the robot an input (a command, a recording, a fake sensor), watch what it does, and assert on what it did. Tests that need no ROS run everywhere, including GitHub Actions. Tests that need a live ROS 2 system run on the Ubuntu VM.

---

## Contents

- [Project layout](#project-layout)
- [Two kinds of tests](#two-kinds-of-tests)
- [Setup: Windows (unit tests)](#setup-windows-unit-tests)
- [Setup: Ubuntu VM (ROS tests)](#setup-ubuntu-vm-ros-tests)
- [Running the tests](#running-the-tests)
- [What each test proves](#what-each-test-proves)
- [Continuous integration](#continuous-integration)
- [How work gets done here](#how-work-gets-done-here)
- [ROS 2 quick reference](#ros-2-quick-reference)
- [Lessons learned](#lessons-learned)
- [Roadmap](#roadmap)

---

## Project layout

```text
ros-python/
├── README.md
├── requirements.txt            # pytest (rclpy comes from the ROS install, not pip)
├── .gitignore                  # keeps .venv, caches, bags, and .idea out of git
├── .github/
│   └── workflows/
│       └── tests.yaml          # runs the unit tests on push, PR, and a weekday schedule
├── robot_sim/                  # the "product" side: code under test
│   ├── __init__.py
│   ├── fake_robot.py           # FakeRobot: battery, drive, charge, is_ready
│   └── robot_status.py         # tiny program that prints "Status: Ready"
└── tests/                      # the testing side
    ├── __init__.py
    ├── conftest.py             # shared fixtures (the robot fixture)
    ├── unit/                   # no ROS needed; runs anywhere
    │   ├── __init__.py
    │   ├── test_fake_robot.py
    │   ├── test_robot_reports_ready.py
    │   └── test_log_has_no_errors.py
    ├── ros/                    # needs a running ROS 2 system (VM only)
    │   └── __init__.py
    └── data/
        └── robot.log           # sample log the log check reads
```

**Why the split?** `robot_sim` is the thing being tested. `tests` is the thing doing the testing. Keeping them apart is how real projects are laid out, and it means a test can never quietly depend on something it shouldn't.

**Why `robot_sim` and not `robot`?** The fixture is already named `robot`. Two things with the same name is asking for confusion.

---

## Two kinds of tests

| Folder | Needs ROS? | Runs where | Example |
| --- | --- | --- | --- |
| `tests/unit` | No | Windows, VM, GitHub Actions | Battery never drops below 0 |
| `tests/ros` | Yes | Ubuntu VM only | Talker publishes "hello robot" on `chatter` |

A **unit test** checks one small piece on its own, like the `FakeRobot` class. It is fast and needs nothing installed but pytest.

A **ROS test** starts or listens to real ROS 2 nodes and topics. It needs `rclpy` and a sourced ROS environment, so it can't run on GitHub's machines.

---

## Setup: Windows (unit tests)

Tested with Python 3.14 and PyCharm.

1. Clone the repo in PyCharm (**Git → Clone**).
2. Create a virtual environment: **Settings → Python Interpreter → Add Interpreter → Virtualenv**, location `ros-python\.venv`, base Python 3.14.
3. Open the **Terminal** tab. Make sure you are in the `ros-python` folder and the prompt starts with `(.venv)`.
4. Install the requirements:

```bash
pip install -r requirements.txt
```

---

## Setup: Ubuntu VM (ROS tests)

Environment: Ubuntu 26.04, ROS 2 Lyrical, Python 3.14.4, pytest 9.0.2.

1. Source ROS in every new terminal (or add it to `~/.bashrc`):

```bash
source /opt/ros/lyrical/setup.bash
```

2. Clone the repo and create the venv. **Check "Inherit packages from base interpreter"** when creating it in PyCharm, or use the flag below. Without it, the venv can't see `rclpy`, which comes from the ROS install, not from pip.

```bash
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Quick check that ROS is visible:

```bash
python3 -c "import rclpy; print('rclpy OK')"
```

---

## Running the tests

Always run from the `ros-python` root folder. Two tests find their files by a path that starts there (`robot_sim/robot_status.py` and `tests/data/robot.log`).

| Command | What it runs |
| --- | --- |
| `pytest tests/unit -v` | All unit tests, each listed by name |
| `pytest tests/ros -v` | All ROS tests (VM, ROS sourced) |
| `pytest -v` | Everything |
| `pytest tests/unit/test_fake_robot.py::test_polling -v` | One single test |
| `pytest -k battery -v` | Every test with "battery" in its name |
| `pytest -s` | Show `print()` output instead of hiding it |

**Reading the result:**

- **passed**: the check held.
- **failed**: the test ran and caught a wrong answer. Usually points at the product.
- **error**: setup or teardown (a fixture) broke, so the test never really ran. Usually points at the test setup.

---

## What each test proves

### `tests/unit/test_fake_robot.py`

All six use the `robot` fixture from `conftest.py`, so every test gets a **fresh** robot. A battery drained in one test can't leak into the next (test isolation).

| Test | What it checks |
| --- | --- |
| `test_battery_starts_full` | A new robot starts at 100 |
| `test_battery_drains_when_driving` | One drive costs exactly 10 |
| `test_battery_never_goes_below_zero` | 11 drives stop at exactly 0, not -10 (boundary test) |
| `test_charge_fills_battery` | Charging after driving brings it back to 100 |
| `test_robot_becomes_ready` | The robot reports ready within 10 tries (flag loop) |
| `test_polling` | The robot reports ready within a 5-second deadline, checking every 0.5 s |

**Polling notes:** a polling test has four parts: a deadline, a check, a sleep, and one assert at the end. Edge mapping showed 10 checks pass at about 4.5 s and 11 fail at about 5.0 s, so the deadline needs headroom or the test turns flaky.

### `tests/unit/test_robot_reports_ready.py`

Runs `robot_sim/robot_status.py` as a separate program with `subprocess.run`, captures what it prints, and checks for `Status: Ready`. It uses `sys.executable` so the same Python that runs pytest runs the script, on Windows or Linux.

### `tests/unit/test_log_has_no_errors.py`

Reads `tests/data/robot.log` and fails if any line contains "error" (any capitalization). On failure it reports the line number and the line, for example:

```text
[(4, 'ERROR: obstacle detected in aisle 3')]
```

Note: a `WARN:` line passes. A test only catches what you tell it to look for.

### `tests/ros/` (moving in from the VM)

| Test | What it checks |
| --- | --- |
| `test_talker.py` | A fixture starts `rclpy`, subscribes to `chatter`, waits up to 5 s, and asserts it heard `hello robot` |
| `test_turtle_bag.py` | Replays the `turtle_run` bag and checks the turtle moved right (`max(x) > 9`) and down (`min(y) < 3`) |

**Reading a ROS failure by its timing:** a failure in under a second means the wait loop never ran (a test bug). A failure after the full 5 s means it waited and heard nothing (the publisher is probably down).

---

## Continuous integration

`.github/workflows/tests.yaml` runs `pytest tests/unit -v` on Python 3.14:

- on every push to `main`
- on every pull request into `main`
- on a schedule: weekdays at 3:30 PM Eastern (`30 20 * * 1-5`, in UTC)

Scheduled runs can start late. GitHub queues them, so a delay is normal.

**Cron time math:** UTC is Eastern + 5 in winter and Eastern + 4 in summer. The cron line stays fixed, so the run shifts an hour when the clocks change.

ROS tests are left out of CI on purpose: GitHub's runners have no ROS installed.

---

## How work gets done here

Default branch is **`main`** (not `master`).

1. Switch to `main` and **Update Project**.
2. Make a branch for one piece of work (`add-ci`, `move-fake-robot`).
3. Write the test first. Watch it fail (red), then make it pass (green).
4. Break it on purpose to prove the test can actually fail, then put it back.
5. Run `pytest tests/unit -v`.
6. Commit with a short message that says what changed. Check every file box.
7. Push, open a PR, and read **Files changed** before merging.
8. Wait for the green check, then merge.
9. Back to `main`, Update Project, delete the branch locally and on the remote.

When moving code between repos: **copy first, get it green in the new home, then remove it from the old one in a separate PR.** Nothing is ever broken in between.

---

## ROS 2 quick reference

### Concepts

| Concept | What it is |
| --- | --- |
| **Node** | A program with one job, like publishing sensor data or driving a motor |
| **Topic** | A named channel; publishers send, subscribers listen |
| **Service** | One request, one response (spawn a turtle) |
| **Action** | A longer goal that reports progress before it finishes (rotate to an angle) |
| **Parameter** | A node setting you can read or change while it runs |
| **Bag** | A timestamped recording of topic messages you can replay |

`cmd_vel` is in the **robot's** frame: positive `x` means forward from the robot's point of view. A turtlesim `Pose` `x`/`y` is position on the **map**. Which way the robot moves on the map depends on its heading.

### Commands

| Command | Use |
| --- | --- |
| `source /opt/ros/lyrical/setup.bash` | Load ROS into this terminal |
| `ros2 run turtlesim turtlesim_node` | Start turtlesim |
| `ros2 run turtlesim turtle_teleop_key` | Drive with the keyboard (click that terminal first) |
| `ros2 node list` | List running nodes |
| `ros2 node info /talker` | A node's publishers and subscribers |
| `ros2 topic list` | List active topics |
| `ros2 topic echo /turtle1/pose` | Watch messages on a topic |
| `ros2 service call /spawn turtlesim_msgs/srv/Spawn "{x: 2.0, y: 2.0, theta: 0.0, name: 'turtle2'}"` | Spawn a second turtle |
| `ros2 param set /turtlesim background_r 255` | Change a parameter |
| `ros2 action send_goal /turtle1/rotate_absolute turtlesim_msgs/action/RotateAbsolute "{theta: 3.14}" --feedback` | Send an action goal with feedback |
| `ros2 run rqt_graph rqt_graph` | Draw the node/topic map |

### Record and replay a bag

```bash
# record (Ctrl+C to stop and finish writing)
ros2 bag record --topics /turtle1/cmd_vel /turtle1/pose -o turtle_run

# see topics, message counts, duration
ros2 bag info turtle_run

# replay, skipping the quiet first minute
ros2 bag play turtle_run --start-offset 60
```

During playback, Space pauses and the right arrow steps one message. Bags live in `bags/`, which is git-ignored because recordings are too big for git.

A bag replays the same thing every time, which makes it great for repeatable input checks. It does **not** react to the robot, so behavior that depends on a changing world needs a simulator such as Gazebo.

---

## Lessons learned

- **Message count isn't movement.** The pose topic publishes about 62 messages a second even while the turtle sits still.
- **Queue depth isn't a timeout.** The `10` in `create_subscription` is how many messages can wait in the mailbox, not tries or seconds.
- **Pick `max` or `min` for the direction that changed.** `max(y)` would only see the start position and pass even if the turtle never went down.
- **A check with a side effect can lie.** Calling `is_ready()` inside the assert counted as an extra try. Use a flag instead.
- **A delete isn't real until it's committed.**
- **Verify what Copilot writes.** It suggested `--maxfail` and `-q`, which would stop at the first failure and hide test names. `-v` was the right call.
- **Read the whole error name.** `AttributeError` is not `AssertionError`.

---

## Roadmap

- [x] Project structure, venv, requirements, `.gitignore`
- [x] Move FakeRobot, status, and log tests in from `selenium-py`
- [x] GitHub Actions for unit tests
- [ ] Move `talker.py`, `test_talker.py`, and `test_turtle_bag.py` in from the VM
- [ ] Add a `ros` pytest marker in `pytest.ini`
- [ ] Share bag playback through a fixture so both turtle checks use one replay (about 2 min down to 1)
- [ ] Write a listener test
- [ ] Remove the moved files from `selenium-py` in a separate PR
- [ ] Archive the empty `ros2-practice` repo
