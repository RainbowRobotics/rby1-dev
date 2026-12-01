# Software Architecture

RB-Y1 splits its software between the robot PC (RPC), which runs the robot software and the control loop, and the computer that runs your program.
This page shows the parts, how commands reach the robot and where to find the robot models and the simulators.

## System Overview

The software architecture ensures stable performance and safety while providing scalability for the robot. It is designed to cover various application needs and enables quick and efficient development of custom solutions through its scalable structure.

<img :src="$withBase('/images/software/architecture/rby-software-stack-white.png')" alt="Software architecture of RB-Y1: the robot PC runs safety functions, command processing and low-level control; the user PC runs your application on rby1-sdk (C++, Python, ROS 2); they exchange real-time commands and robot state at 500 Hz and non-real-time commands over Ethernet." class="center white-bg" style="width:600px">

<p style="text-align:center;">
[ Software architecture of RB-Y1 ]
</p>

This architecture is composed as follows:

- **Independent robot internal controllers (robot PC, RPC)**: Ensures stable performance and safety. It operates alongside the application control PC (user PC, UPC) to offer scalability.
  See [Robot Main Program](robot_main_program.md) for the program on the RPC and [User PC (UPC)](upc.md) for the UPC.

- **Non-realtime communication channels**: Designed for high-level commands and robot settings, such as power management. These channels use **Google gRPC** (port 50051). Your program builds a command with the SDK builders (builder pattern); the SDK turns it into a protobuf message and sends it to the gRPC server on the RPC. Send new commands at about **100 Hz** (every 10 ms), as the SDK examples `25_wiggle_motion` and `35_leader_arm_teleop_with_monitor` do. This is a recommended update rate, not a limit: the robot does not enforce it. Whatever the update rate, the robot's control loop computes the active command every 2 ms (500 Hz).
  This rate of about 100 Hz and the 500 Hz of real-time control assume a stable wired link, as between the UPC and the RPC; from an external PC over a network, these rates may not hold (see [Rates](../sdk/controllers/execution-modes.md#rates)). Two types of communication patterns are available:

    1. **Once**: Suitable for executing a single command at a time, such as setting a target position or velocity. This method is used for one-time commands that do not require continuous updates.

    2. **Stream**: Designed for continuous command exchange, ideal for tasks where frequent updates are necessary. If you need to send and receive commands regularly, Stream mode is recommended for maintaining smooth operations.

    Both patterns and real-time control are compared in [Send Once, Stream and Real-Time Control](../sdk/controllers/execution-modes.md).

    The robot software has these built-in controllers (commands):

    | Group | Commands |
    | --- | --- |
    | Joint space | Joint position, joint group position (torso only), joint impedance control |
    | Cartesian space | Cartesian, impedance control, Cartesian impedance control, optimal control (body and torso only) |
    | Mobile base | Joint velocity (wheels), SE2 velocity |
    | Whole body | Stop, real-time control (see Realtime command channels below) |
    | Other | Gravity compensation, jog (one joint) |

    Which part of the robot accepts which controller is in [Command and Control Architecture](../sdk/controllers/generated/command_and_control_architecture.md#controllers).
    To pick one for a task, see [Choosing a Controller](../sdk/controllers/choosing-a-controller.md).
    The builders are defined in [`robot_command_builder.h`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/include/rby1-sdk/robot_command_builder.h).
    For the first steps (connect, power, servos, enable, first command), see [SDK Basics](sdk-basics.md).

- **Realtime command channels**: Focused on low-level, time-sensitive commands with responses at 500 Hz (2 ms) using UDP. Users can implement their own position or torque controllers for real-time operations.
  Real-time control takes all joints, so no other command runs at the same time.
  See [`real_time_control.max_timeout_count`](../sdk/controllers/generated/parameter.md#real_time_controlmax_timeout_count) for what happens when packets are late,
  and [Send Once, Stream and Real-Time Control](../sdk/controllers/execution-modes.md) for how to use it.

- **A robot model library**: Provides access to the robot's kinematic and dynamic parameters, allowing users to build customized simulation environments.

- Additional libraries support higher-level operations such as motion and task planning.

- **ROS 2**: the [ROS 2 driver](../ros2/index.md) connects the robot to ROS 2 and MoveIt 2 through the same gRPC interface.

- **Web UI**: a browser interface on the RPC for status, power, servos and settings. See [Web UI](web-ui.md).

---
## Models

The SDK offers **URDF** and **MJCF** (MuJoCo) files for each model and hardware version, which allow users to perform simulations without physical hardware.
These models enable testing of robot movements and strategies in a virtual environment.

::: info Note
The models are in the `models` folder of rby1-sdk. See [Robot Models](../sdk/models/index.md) and [Hardware Versions](../sdk/models/hardware-versions.md)
to find the file for your robot, and [Units and Frames](units-and-frames.md) for the frames and link names.
:::

---
## Simulation Tools

The robot software also runs in simulation: a MuJoCo-based simulator (Docker image) and an Isaac Sim setup.
Both serve the same gRPC interface as the robot, so SDK programs run unchanged.
See [Simulation](../simulators/index.md) for the images, tags and requirements.

---

## Actuator List and Robot State Data

<img :src="$withBase('/images/software/architecture/hardware-overview.png')" alt="RB-Y1 Model A with its joint groups marked: a 2-joint head, two 7-joint arms, a 6-joint torso and a 2-wheel mobile base." class="center white-bg" style="width:600px">

`RobotState.position` (and the other per-joint arrays of the robot state) has one value per joint, in the joint order of the model.
For Model A this is 24 joints:

- right_wheel, left_wheel
- torso_0 to torso_5
- right_arm_0 to right_arm_6
- left_arm_0 to left_arm_6
- head_0, head_1

Model M has four wheels (26 joints) and Model UB has no wheels and a two-joint torso (18 joints).
The order of each model is in [Units and Frames](units-and-frames.md#joint-order) and on the [model pages](../sdk/models/index.md).
In code, read it with `robot.model().robot_joint_names`.

The **torso actuators (torso_0 to torso_5)** are listed from bottom to top, while the arm actuators (right_arm, left_arm) are ordered from shoulder to wrist.

For all fields of the robot state, see the [RobotState proto](../sdk/protos/generated/robot_state/robotstate.md) and the
SDK example `03_robot_state.py`.

<img :src="$withBase('/images/software/architecture/actuator-list.png')" alt="Model A joint layout: right_wheel and left_wheel (mobility), torso_0 at the bottom to torso_5 at the top, right_arm_0 to right_arm_6 and left_arm_0 to left_arm_6 (body), and head_0 and head_1 (head)." class="center white-bg" style="width:600px">

---

Verified against: rby1-sdk v0.10.2 `include/rby1-sdk/model.h` (joint order of A, M, UB), `include/rby1-sdk/robot_state.h`,
`models/` (URDF and MuJoCo files per version), `examples/python/03_robot_state.py`, `examples/python/25_wiggle_motion.py`,
`examples/python/35_leader_arm_teleop_with_monitor.py` (command rate), `src/robot.cpp` (builder → protobuf → gRPC);
controllers: `protos/rb/api/robot_command.proto`, `whole_body_command.proto` (stop and real-time control), `body_command.proto`,
`torso_command.proto`, `arm_command.proto`, `head_command.proto`, `mobility_command.proto`.
Robot core 670f086 `core/main.cpp` (gRPC port 50051), `core/control/control_manager.cpp`, `core/robots/rby1a/robot_app.cpp` (2 ms control loop),
`core/service/service.cpp`, `core/control/impl/rt.h` (real-time control uses all joints).
Wired-link note on the command rates: RBY1_SDK training deck (260720) slide 37.
