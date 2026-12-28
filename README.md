# Catch Them All

> **Note:** This project is based on an exercise from a ROS 2 course.
> The implementation is my own, and I added the following beyond the course scope:
> QoS profiles (`TRANSIENT_LOCAL`) for late-joining subscribers,
> a launch file with YAML-based parameters, and a configurable target-selection
> strategy (nearest vs. oldest turtle).



https://github.com/user-attachments/assets/1a325f1a-773f-47b9-b737-39f6b989eacf



## What it does

`turtle1` continuously receives the list of living turtles, selects a target,
drives towards it using a proportional controller, and reports the catch.
The caught turtle is then removed from the simulation and from the list.

## Architecture

Three nodes communicate over topics and services:

```mermaid
graph LR
    S[turtle_spawner]
    C[turtle_controller]
    T[turtlesim_node]

    S -->|/alive_turtles| C
    C -->|/catch_turtle| S
    S -->|/spawn, /kill| T
    T -->|/turtle1/pose| C
    C -->|/turtle1/cmd_vel| T
```

| Node | Role |
|---|---|
| `turtlesim_node` | Simulator, provided by the `turtlesim` package |
| `turtle_spawner` | Spawns turtles at random positions, owns the list of living turtles, kills caught ones |
| `turtle_controller` | Reads the pose of `turtle1`, selects a target, drives there with a P controller |

### Custom interfaces

| Interface | Purpose |
|---|---|
| `Turtle.msg` | Name and x/y position of a single turtle |
| `TurtleArray.msg` | List of all living turtles, published on `/alive_turtles` |
| `CatchTurtle.srv` | Controller tells the spawner which turtle was caught |

### Control loop

The controller runs at 5 Hz. For each cycle it computes the distance
(Pythagoras) and the heading error (`atan2`, normalised to [-π, π]) to the
target, and derives both velocities proportionally:

```
linear.x  = Kp * distance
angular.z = Kp * normalised heading error
```

Both are applied simultaneously, so the turtle drives a curve towards its
target instead of turning in place first.

## Requirements

- ROS 2 Jazzy
- Ubuntu 24.04 (tested under WSL 2)
- `turtlesim` package

```bash
sudo apt install ros-jazzy-turtlesim
```

## Build

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/Pourish/catch-them-all.git
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
```

## Run

Everything at once:

```bash
ros2 launch my_robot_bringup catch_them_all.launch.py
```

Or each node in its own terminal:

```bash
ros2 run turtlesim turtlesim_node
ros2 run packet turtle_spawner
ros2 run packet turtle_controller
```

## Parameters

| Node | Parameter | Default | Description |
|---|---|---|---|
| `turtle_spawner` | `spawn_frequency` | `1.0` | New turtles per second |
| `turtle_spawner` | `turtle_name_prefix` | `turtle` | Prefix for generated names |
| `turtle_controller` | `catch_closest_turtle_first` | `true` | `true`: nearest turtle, `false`: oldest turtle |

Values are set in `my_robot_bringup/config/catch_them_all.yaml` or on the
command line:

```bash
ros2 run packet turtle_spawner --ros-args -p spawn_frequency:=0.5
```

## Package layout

```
catch-them-all/
├── packet/              # both custom nodes
├── interface/           # custom messages and service
└── my_robot_bringup/    # launch file and parameter config
```

## Notes

`catch_closest_turtle_first` trades efficiency against stability. With `true`
the hunter takes the shortest route but may switch targets mid-approach when a
closer turtle spawns. With `false` it always finishes its current approach.
