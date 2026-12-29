# ros-python

![Tests](https://github.com/chipgoss/ros-python/actions/workflows/tests.yaml/badge.svg)

A practice framework for testing robot software with **Python**, **pytest**, and **ROS 2**.

The idea is simple: give the robot an input (a command, a recording, a fake sensor), watch what it does, and assert on what it did. Unit tests need no ROS and run anywhere. ROS tests need ROS 2, so they run on the Ubuntu VM and in GitHub Actions inside the official ROS Docker image.

---

## Contents

- [Project layout](#project-layout)
- [Two kinds of tests](#two-kinds-of-tests)
- [Setup: Windows (unit tests)](#setup-windows-unit-tests)
- [Setup: Ubuntu VM (ROS tests)](#setup-ubuntu-vm-ros-tests)
- [Running the tests](#running-the-tests)
- [What each test proves](#what-each-test-proves)
- [Continuous integration](#continuous-integration)
- [How CI runs the ROS tests](#how-ci-runs-the-ros-tests)
- [How work gets done here](#how-work-gets-done-here)
- [ROS 2 quick reference](#ros-2-quick-reference)
- [Lessons learned](#lessons-learned)
- [Hands-on log](#hands-on-log)
- [Roadmap](#roadmap)

---

## Project layout

```text
ros-python/
├── README.md
├── requirements.txt            # pytest (rclpy comes from the ROS install, not pip)
├── pytest.ini                  # registers the "ros" marker
├── .gitignore                  # keeps .venv, caches, bags, and .idea out of git
├── .github/
│   └── workflows/
│       └── tests.yaml          # two jobs: unit tests, and ROS tests in a ROS container
├── robot_sim/                  # the "product" side: code under test
│   ├── __init__.py
│   ├── fake_robot.py           # FakeRobot: battery, drive, charge, is_ready
│   ├── robot_status.py         # tiny program that prints "Status: Ready"
│   └── talker.py               # ROS node that publishes "hello robot" on chatter
└── tests/                      # the testing side
    ├── __init__.py
    ├── conftest.py             # shared fixtures: robot, talker
    ├── unit/                   # no ROS needed; runs anywhere
    │   ├── __init__.py
    │   ├── test_fake_robot.py
    │   ├── test_robot_reports_ready.py
    │   └── test_log_has_no_errors.py
    ├── ros/                    # needs ROS 2 (VM, or CI's ROS container)
    │   ├── __init__.py
    │   ├── conftest.py         # ROS-only fixtures: PoseListener + shared bag replay
    │   ├── test_talker.py
    │   └── test_turtle_bag.py
    └── data/                   # test inputs, committed to git
        ├── robot.log           # sample log the log check reads
        └── turtle_run/         # recorded turtle bag (536 KB, small enough to commit)
```

**Why the split?** `robot_sim` is the thing being tested. `tests` is the thing doing the testing. Keeping them apart is how real projects are laid out, and it means a test can never quietly depend on something it shouldn't.

**Why `robot_sim` and not `robot`?** The fixture is already named `robot`. Two things with the same name is asking for confusion.

**Why the bag lives in `tests/data`:** it's test input, so it lives with the tests, and CI needs it in git. The top-level `bags/` folder stays git-ignored for scratch recordings. Rule of thumb: commit a bag only if it's small (a few MB). Big ones go in Git LFS or get recorded fresh.

---

## Two kinds of tests

| Folder | Needs ROS? | Runs where | Example |
| --- | --- | --- | --- |
| `tests/unit` | No | Windows, VM, GitHub Actions | Battery never drops below 0 |
| `tests/ros` | Yes | Ubuntu VM, GitHub Actions (ROS container) | Talker publishes "hello robot" on `chatter` |

A **unit test** checks one small piece on its own, like the `FakeRobot` class. It is fast and needs nothing installed but pytest.

A **ROS test** starts or listens to real ROS 2 nodes and topics. It needs `rclpy` and a sourced ROS environment. A plain GitHub runner has no ROS, so CI runs these inside the `ros:lyrical` Docker image.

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
| `pytest tests/ros -v` | All ROS tests (VM, ROS sourced). No need to start the talker yourself: the fixture does it |
| `pytest -v` | Everything |
| `pytest -m ros -v` | Only tests labeled `ros` (VM or CI) |
| `pytest -m "not ros" -v` | Everything except `ros` tests (works on the VM; on Windows use `pytest tests/unit`, because just opening the ROS files needs `rclpy`) |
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

### `tests/ros/`

| Test | What it checks |
| --- | --- |
| `test_talker.py` | Subscribes to `chatter`, waits up to 5 s, and asserts it heard `hello robot`. Uses two fixtures: `listener` and `talker` |
| `test_turtle_bag.py` | Uses the shared `bag` fixture and checks the turtle moved right (`max(bag.xs) > 9`) and down (`min(bag.ys) < 3`) |

**The `talker` fixture** (in `conftest.py`) is setup and teardown for the talker test. If the test needs it running, it's setup, so it goes in a fixture:

```python
@pytest.fixture
def talker():
    proc = subprocess.Popen(["python3", "robot_sim/talker.py"])  # start the talker in the background
    time.sleep(1)                                               # give it a second to come up
    yield proc                                                  # the test runs here
    proc.terminate()                                            # teardown: stop the talker
```

`Popen` starts a program and doesn't wait for it, so it runs in the background. A test asks for a fixture by putting its name in the parentheses: `def test_talker(listener, talker):`. No import needed; pytest finds it in `conftest.py`.

After the talker test passes you'll see a `ExternalShutdownException` traceback. That's the talker being cut off by `terminate()`, not a failure. It means the teardown worked.

**Proof it's real:** with the fixture removed and no talker running, the test fails after about 5.5 s.

### Two conftests, stacked

| File | Loaded for | Holds |
| --- | --- | --- |
| `tests/conftest.py` | every test | `robot`, `talker` (no ROS imports at the top) |
| `tests/ros/conftest.py` | only tests in `tests/ros` | `PoseListener`, `bag` (imports `rclpy`) |

Pytest stacks them: ROS tests get both, unit tests only see the top one. That keeps `import rclpy` away from the unit tests, so they still run on Windows.

### The shared `bag` fixture

Both turtle tests used to replay the bag themselves: two replays, about 2 minutes. Now the fixture replays it once and both tests read the same poses. CI's ros job dropped to about 1 minute.

```python
@pytest.fixture(scope="module")                 # runs once for the whole file
def bag():
    rclpy.init()                                # start ROS
    listener = PoseListener()                   # subscribes to /turtle1/pose
    proc = subprocess.Popen(["ros2", "bag", "play", "tests/data/turtle_run",
                             "--start-offset", "60"])   # skip the dead air
    while proc.poll() is None:                  # while the bag is still playing
        rclpy.spin_once(listener, timeout_sec=0.1)      # hand over waiting messages
    listener.destroy_node()                     # clean up
    rclpy.shutdown()
    yield listener                              # tests read listener.xs / listener.ys
```

Each test is now one line:

```python
@pytest.mark.ros
def test_turtle_reaches_right_side(bag):
    assert max(bag.xs) > 9      # drove right: x went from 5.5 to about 10.4
```

Notes:

- No teardown after `yield`: the loop already waited for the bag to finish.
- The `xs` / `ys` lists survive `destroy_node()`. They're plain Python lists on the object.
- Don't give a fixture a parameter with the same name as an import. `def bag(rclpy=None):` hid the real `rclpy` and caused `'NoneType' object has no attribute 'init'`. Copilot suggested it to silence a red squiggle. Ask: did the fix solve the cause, or just hide the error?
- Later, when there's a second bag: let each test pick its bag with indirect parametrize. Not built yet on purpose (backlog).

### The `ros` marker

`pytest.ini` registers the label so pytest knows it's on purpose:

```ini
[pytest]
markers =
    ros: tests that need ROS 2 running
```

Put `@pytest.mark.ros` above a test (needs `import pytest`). Markers can be anything: `smoke`, `slow`, `hardware`. One per line under `markers =`, no commas.

**Reading a ROS failure by its timing:** a failure in under a second means the wait loop never ran (a test bug). A failure after the full 5 s means it waited and heard nothing (the publisher is probably down).

---

## Continuous integration

`.github/workflows/tests.yaml` has two jobs that run side by side:

| Job | Runs on | Runs |
| --- | --- | --- |
| `unit` | Plain `ubuntu-latest`, Python 3.14 | `pytest tests/unit -v` (8 tests) |
| `ros` | `ubuntu-latest` inside the `ros:lyrical` container | `pytest tests/ros -v` (3 tests) |

Both run:

- on every push to `main`
- on every pull request into `main`
- on a schedule: weekdays at 3:30 PM Eastern (`30 20 * * 1-5`, in UTC)

Scheduled runs can start late. GitHub queues them, so a delay is normal.

**Cron time math:** UTC is Eastern + 5 in winter and Eastern + 4 in summer. The cron line stays fixed, so the run shifts an hour when the clocks change.

Every run starts on a brand-new, empty machine. Nothing carries over from the last run, so anything a test needs has to be in git or installed by the YAML.

---

## How CI runs the ROS tests

A plain GitHub runner is empty Ubuntu with no ROS. Two ways to fix that:

1. Add a step that installs ROS every run (slow, and ROS is picky about the Ubuntu version).
2. **Run the job inside a ROS Docker image** (what this repo does). ROS comes already installed.

The whole trick is one line under the job:

```yaml
  ros:
    runs-on: ubuntu-latest
    container: ros:lyrical     # GitHub pulls this image from Docker Hub and runs every step inside it
    defaults:
      run:
        shell: bash            # needed so 'source' works
    steps:
      - uses: actions/checkout@v5
      - name: Install turtlesim messages and pytest
        run: |
          apt-get update
          apt-get install -y ros-lyrical-turtlesim-msgs python3-pytest
      - name: Run ROS tests
        run: |
          source /opt/ros/lyrical/setup.bash
          pytest tests/ros -v
```

Notes:

- Order matters: checkout first (pulls the code down), then installs, then tests.
- `ros:lyrical` is public on Docker Hub, so no credentials. A private image (like on JFrog) would need a username and token stored in **GitHub Secrets**, never in the file.
- The image is "ros-base": it has `rclpy`, `std_msgs`, and `ros2 bag`, but not turtlesim, so the turtle message types get installed with `apt`.
- Each `run:` step is a fresh shell, so `source /opt/ros/lyrical/setup.bash` goes in the same step as `pytest`.
- The bag test needs its bag in git (`tests/data/turtle_run`), and the talker test needs the `talker` fixture. Without those two, the YAML alone isn't enough.
- Same idea as Maven dependencies or a Jenkins agent image: you declare what the build needs, and the runner pulls it in.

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

A robot is programs (nodes) talking over channels (topics). QA tests what goes in and what comes out.

| Concept | What it is | Think of it as |
| --- | --- | --- |
| **Node** | A program with one job (camera, teleop, turtlesim) | A microservice |
| **Topic** | A named channel nodes publish to and subscribe to | A subreddit |
| **Service** | One request, one reply (`/spawn`, `/reset`) | A REST call |
| **Action** | A long job that reports progress (`rotate_absolute`) | A walkie-talkie: "over", updates, "done" |
| **Parameter** | A node's setting (background color, a detection threshold) | A config file |
| **Bag** | A timestamped recording of topic messages | A pcap for Wireshark, or a DVR |

**Sense, decide, act:** sensing (perception) is seeing, deciding (planning) is choosing, acting (behavior) is moving. If it moves, it's acting.

**Which tool tests what:**

- **Bag replay** tests perception: did it see the spill? The recording can't react, so it can't test behavior.
- **Simulator (Gazebo)** tests behavior: did it stop in time? The world reacts when the robot moves.
- **Testing layers:** unit tests (one function), integration tests (a few nodes, fake input, check output), system tests (whole robot in sim or a test area).

**Two coordinate views:** `cmd_vel` `x` means forward from the **robot's** point of view. Turtlesim `Pose` `x`/`y` is the **map**: x left to right, y bottom to top, (0, 0) at the bottom left. Where "forward" lands on the map depends on which way the robot faces.

### Anatomy of the bag test

Play a recording, listen on a topic, check a value. Same shape as a Selenium test: set up, act, assert, clean up. (This is the original one-test version. The setup now lives in the shared `bag` fixture; see "The shared `bag` fixture" above.)

1. Start ROS and make a listener node that subscribes to `/turtle1/pose`.
2. On every pose message, ROS calls the callback, which saves `x` and `y` into lists (about 62 a second).
3. Play the bag from Python with `subprocess`, starting 60 seconds in to skip dead air.
4. While the bag plays, `spin_once` lets ROS hand messages to the listener.
5. Clean up (like `driver.quit()`), then assert on the lists.

```python
def test_turtle_reaches_right_side():
    rclpy.init()
    listener = PoseListener()                       # subscribes to /turtle1/pose
    bag = subprocess.Popen(
        ['ros2', 'bag', 'play', 'turtle_run', '--start-offset', '60'])
    while bag.poll() is None:                       # while the bag is still playing
        rclpy.spin_once(listener, timeout_sec=0.1)  # deliver waiting messages
    listener.destroy_node()
    rclpy.shutdown()
    assert max(listener.xs) > 9                     # drove right: x went from 5.5 to about 10.4
```

**Prove it can fail:** change the 9 to 11. It goes red, and pytest prints the real value, so you see why. A test that has never failed might not be testing anything.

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
| `ros2 param list` | See every node's settings |
| `ros2 param set /turtlesim background_r 255` | Change a parameter |
| `ros2 action send_goal /turtle1/rotate_absolute turtlesim_msgs/action/RotateAbsolute "{theta: 3.14}" --feedback` | Send an action goal with feedback |
| `ros2 run rqt_graph rqt_graph` | Draw the node/topic map (set the dropdown to Nodes/Topics (all)) |
| `ros2 bag play -h \| grep offset` | Search a command's help |

Every command follows the Git pattern: `ros2`, then a subcommand.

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
- **Commit before you switch branches or roll back.** Uncommitted work isn't on any branch; it sits in the one project folder. Rolling it back throws away the only copy.
- **Error vs failure tells you where to look.** Two *errors* meant the `bag` fixture broke in setup, not the asserts.
- **Gray import = unused. Red squiggle = can't be found** (e.g. `rclpy` on Windows, where ROS isn't installed).
- **Read the whole error name.** `AttributeError` is not `AssertionError`.
- **Copy-paste carry-over.** Copying a test kept the old `min`, `<`, and comment. Check every line you didn't mean to keep.
- **TabError.** A tab and spaces look identical. Retype the indent with the space bar.
- **Foxglove sloping lines.** With few messages, the graph joins the dots. Only the dots are real.
- **Teleop keys.** Arrows publish `cmd_vel`; letter keys use the `rotate_absolute` action. Click the teleop terminal, not the turtle window.
- **Newer ROS.** Turtlesim message types live in `turtlesim_msgs`, and `bag record` needs `--topics`.

---

## Hands-on log

| Date | What I did | Card |
| --- | --- | --- |
| Dec 29 | `ros` marker + `pytest.ini`; shared `bag` fixture in `tests/ros/conftest.py` (ros job ~1 min, down from a few); fixed a `rclpy=None` parameter Copilot slipped in; removed robot files from `selenium-py` | JT-57 |
| Dec 28 | Moved the bag into `tests/data`, wrote the `talker` fixture in nano, added a ROS job to CI (`ros:lyrical` container) | JT-57 |
| Dec 26 | Moved the ROS tests to the VM clone from the terminal: venv with `--system-site-packages`, GitHub token, all 11 tests green | JT-57 |
| Dec 25 | Built this repo: structure, venv, moved FakeRobot/status/log tests in, GitHub Actions | JT-57 |
| Dec 25 | Two pytest tests that replay the turtle bag and assert on pose x and y; broke each on purpose | JT-74 Done |
| Dec 24 | Recorded a turtle run as a bag, bag info, replay with offset and pause/step, read it in Foxglove | JT-44 Done |
| Dec 22–24 | FakeRobot harness in `selenium-py`: battery, ready flag, subprocess, log check, polling, fixture | JT-57 |
| Dec 22 | Spawned a second turtle with a service call; changed the background with a parameter | JT-56 Done |
| Dec 21 | Turtlesim + teleop, `cmd_vel` Twist messages, rqt_graph, sent an action goal, auto-source in `.bashrc`; talker test | JT-56 |
| Dec 18 | Installed ROS 2 Lyrical on Ubuntu 26.04; ran talker, topic echo, node info | JT-44 |

---

## Roadmap

- [x] Project structure, venv, requirements, `.gitignore`
- [x] Move FakeRobot, status, and log tests in from `selenium-py`
- [x] GitHub Actions for unit tests
- [x] Move `talker.py`, `test_talker.py`, and `test_turtle_bag.py` in from the VM
- [x] Move the turtle bag into `tests/data` so CI can use it
- [x] `talker` fixture: the test starts and stops its own talker
- [x] ROS tests in GitHub Actions via the `ros:lyrical` container
- [x] Add a `ros` pytest marker in `pytest.ini`
- [x] Share bag playback through a fixture so both turtle checks use one replay (about 2 min down to 1)
- [ ] Let each test pick its bag (indirect parametrize) once there's a second bag
- [ ] Write a listener test
- [ ] Add a `test_log_has_no_warnings` test (WARN slips past the error check)
- [ ] Make `talker.py` exit quietly when stopped (catch `ExternalShutdownException`)
- [x] Remove the moved files from `selenium-py` in a separate PR
- [ ] Archive the empty `ros2-practice` repo
