# ROS Python Practice

A small, work-in-progress repository for learning ROS through Python automation, testing, and hands-on practice. It is intended as a place to add focused examples of ROS workflows, including working with recorded bags.

## Project status and ROS support

This repository currently contains no ROS packages, Python scripts, tests, automation configuration, or bag files. No ROS distribution, ROS 1/ROS 2 version, Python version, or operating system is specified or verified yet. The commands below are reference examples for the ROS environments noted; they do not imply that this repository has been tested with them.

## Prerequisites

- A working ROS installation and terminal environment for the ROS distribution you plan to use.
- Python compatible with that ROS installation.
- For the bag examples, the corresponding ROS bag command-line tools (`rosbag` for ROS 1 or `ros2 bag` for ROS 2).

The repository does not currently declare Python dependencies or provide an install/setup script. Follow the installation instructions for your chosen ROS distribution, and source its environment before using ROS commands.

## Get started

Clone the repository and enter it:

```bash
git clone https://github.com/chipgoss/ros-python.git
cd ros-python
```

For a typical Linux installation, source the ROS environment in a Bash shell. Replace `<distro>` with your installed distribution; the path may differ on other platforms:

```bash
source /opt/ros/<distro>/setup.bash
```

There is no additional repository setup step yet.

## Record and play bags

Replace the example topic names with topics available in your ROS graph. Stop recording with `Ctrl+C`.

**ROS 1:**

```bash
rosbag record -O session.bag /topic_a /topic_b
rosbag play session.bag
```

**ROS 2:**

```bash
ros2 bag record -o session /topic_a /topic_b
ros2 bag play session
```

ROS 1 writes the recording to a bag file; ROS 2 writes it to a bag directory. Keep generated recordings out of source control unless a small fixture is needed for a test.

## Tests and automation

There is no test suite or automation runner in the repository yet. When Python tests are added using `pytest`, run them from a terminal with the ROS environment sourced:

```bash
python -m pytest
```

For ROS integration practice, tests can start or connect to the nodes they exercise, publish and inspect messages, and verify behavior during bag playback. Document any required ROS distribution, launch steps, and test dependencies alongside each example.

## Repository structure

The project files currently present are:

```text
.
└── README.md
```

No placeholder directories or scripts are present yet.

## Contributing

This is a learning project and is a work in progress. Small, self-contained examples are welcome. Include the ROS distribution and Python version used, explain how to run the example, and add focused tests where practical. Keep generated bags and other large artifacts out of commits unless they are necessary, appropriately sized test fixtures.
