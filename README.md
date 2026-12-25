# ROS 2 + Python Testing Practice

A hands-on learning log for ROS 2, Python, and automated testing. The focus is on small, observable checks: publish or replay input, listen to what a node produces, and assert that the result matches expectations.

> **Repository status:** The practice described here was done in an Ubuntu VM (`~/ros_practice`) and, for Python harness exercises, a separate `selenium-py` project. Those scripts, tests, and bag recordings are not checked into this repository yet; at present, it contains this README only.

## Environment

- **ROS environment used:** Ubuntu 26.04 with ROS 2 Lyrical.
- **Python version:** The exact version was not recorded.
- `pytest`, `rclpy`, `turtlesim`, and the `launch_testing_ros` pytest plugin were available in the practice environment.
- ROS 1 has not been tested as part of this work.

For a typical Ubuntu installation, source ROS before running ROS commands:

```bash
source /opt/ros/lyrical/setup.bash
```

## ROS concepts in practice

| Concept | What it does |
| --- | --- |
| **Node** | A program with a focused job, such as publishing sensor data or controlling a robot. |
| **Topic** | A named channel for ongoing publish/subscribe messages. |
| **Service** | A request followed by a response, such as spawning a turtle. |
| **Action** | A longer-running goal that can report feedback before it finishes. |
| **Parameter** | A node setting that can be inspected or changed at runtime. |
| **Bag** | A timestamped recording of ROS topic messages that can be inspected and replayed. |

The robot's `cmd_vel` is in the robot's frame: positive linear `x` means forward relative to the robot. A turtlesim `Pose` message's `x` and `y` describe position in the map view. Which direction the robot moves on the map depends on its heading.

## What I've practiced

- Ran the ROS talker/listener example and verified published messages with `ros2 topic echo`.
- Used turtlesim and keyboard teleop to publish `Twist` messages, inspected node/topic connections with `rqt_graph`, and sent an action goal.
- Spawned a second turtle with a service call and changed the simulator background with a parameter.
- Recorded a turtle drive, inspected the bag metadata, replayed from an offset, and viewed the recording in Foxglove.
- Wrote two pytest checks that replay the turtle bag and assert that the turtle reached expected map coordinates. Both passed, and each was deliberately made to fail by changing its threshold to an impossible value.
- In the separate `selenium-py` practice project, exercised Python test fixtures, boundary checks, deadline-based polling, subprocess output, and log scanning with a `FakeRobot`.

## Record and replay a turtle bag

In the sourced ROS environment, record velocity commands and poses. Stop with `Ctrl+C` to finish writing the bag:

```bash
ros2 bag record --topics /turtle1/cmd_vel /turtle1/pose -o turtle_run
```

Inspect the topics, message counts, and duration, then replay. The start offset skips the quiet beginning of this particular recording:

```bash
ros2 bag info turtle_run
ros2 bag play turtle_run --start-offset 60
```

During playback, Space pauses and the right arrow steps one message. Bag replay is useful for repeatable perception/input checks; because the recording does not react to the robot, use a simulator such as Gazebo when testing behavior that depends on a changing world.

## Pytest workflow

The bag-replay tests subscribe to `/turtle1/pose`, collect `x` and `y` values in a callback, start bag playback from Python, and spin the listener while messages arrive. They then check movement in the intended direction:

- `max(x) > 9` verifies the turtle moved to the right from its starting position near `x = 5.5`.
- `min(y) < 3` verifies it moved down from near `y = 5.5`.

Use `max` or `min` to check the direction that changed. For example, `max(y)` would only see the starting position and could pass even if the turtle never went down. The two checks took about two minutes together because each replayed the bag; sharing playback in a `conftest.py` fixture is a planned improvement.

In the VM workspace containing the tests and `turtle_run` bag, run:

```bash
cd ~/ros_practice
python3 -m pytest test_turtle_bag.py
python3 -m pytest test_turtle_bag.py -k test_turtle_goes_down
```

The same workspace also has a talker/listener test: a fixture initializes `rclpy`, subscribes to `chatter`, waits up to five seconds for a message, and checks that it heard `hello robot`. A quick failure can indicate a broken wait condition; a failure after the full timeout can indicate that no publisher was running.

## Useful ROS 2 commands

| Command | Use |
| --- | --- |
| `ros2 run turtlesim turtlesim_node` | Start turtlesim. |
| `ros2 run turtlesim turtle_teleop_key` | Drive it with the keyboard. Focus the teleop terminal before pressing keys. |
| `ros2 node list` | List running nodes. |
| `ros2 node info /talker` | Inspect a node's publishers and subscribers. |
| `ros2 topic list` | List active topics. |
| `ros2 topic echo /turtle1/pose` | Watch pose messages. |
| `ros2 service call /spawn turtlesim_msgs/srv/Spawn "{x: 2.0, y: 2.0, theta: 0.0, name: 'turtle2'}"` | Spawn a turtle. |
| `ros2 param set /turtlesim background_r 255` | Change a simulator parameter. |
| `ros2 action send_goal /turtle1/rotate_absolute turtlesim_msgs/action/RotateAbsolute "{theta: 3.14}" --feedback` | Send an action goal and show feedback. |
| `ros2 run rqt_graph rqt_graph` | Draw the node/topic connections. |

## Lessons and next steps

- A pose stream can produce about 62 messages per second while the turtle is parked; `cmd_vel` may only publish when a key is pressed. Message count alone does not prove movement.
- The subscription queue depth (`10` in `create_subscription`) is how many messages can wait to be handled, not a message limit or timeout.
- Check copied test lines carefully: stale comments, the wrong comparison operator, or an old `min`/`max` can invalidate an otherwise plausible assertion. Use spaces consistently to avoid Python indentation errors.
- Foxglove connects sparse samples with lines; the recorded sample points are the measurements.

Planned practice:

- Share bag playback through a fixture so both pose assertions use one replay.
- Keep drilling the difference between robot-relative velocity and map coordinates.
- Revisit the bag in Foxglove and compare plotted samples with the recorded messages.
- Add the reproducible scripts, tests, setup notes, and appropriately small fixtures to this repository.

## Repository contents

```text
.
└── README.md
```

Contributions that add examples should identify the ROS distribution and test prerequisites, provide commands that can be repeated from a clean environment, and avoid checking in large generated bag files.
