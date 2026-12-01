# Glossary

Terms used across this manual, in alphabetical order.

| Term | Meaning |
| --- | --- |
| **Base** (`base`) | The root link of the robot model. Its frame has x forward, y left and z up. See [Units and Frames](units-and-frames.md#base-frame). |
| **Body** | The torso and both arms. A body command controls these joints (`model.body_idx`). |
| **Brake** | Holds a joint when its motor is off. Some joints have a release button; others are released only in software. See the [model pages](../sdk/models/index.md). |
| **Bypass line** | A wired line from the user PC (UPC) side to Connector A of each tool flange, separate from the CAN bus that the robot PC (RPC) uses. Connector A gives 6 bypass lines for your devices, for example the gripper. See [Electrical Part](../hardware/electrical_part.md#tool-flange-connection). <!-- OWNER-CHECK(Q24): confirm the roles of the bypass lines (6-line arm bypass to the UPC side) before they are labelled in more detail --> |
| **CANCEL CONTROL** | Web UI button that cancels the running command (`cancel_control()`). The power stays on. |
| **Canceling time** | How long a command takes to slow down to a stop after `cancel_control()`, or after a higher-priority command takes over its joints. Joint position and Cartesian commands also end with this ramp after their hold time, when they finish normally. Most commands have their own parameter `<command>.canceling_time` (default 0.1 s, range 0.001 to 1 s; jog up to 10 s). See [Canceling Time](../sdk/controllers/generated/control_hold_time_and_minimum_time.md#canceling-time) for the list. |
| **Cartesian command** | A command that moves a link (for example `ee_right`) to a pose given in another link's frame (for example `base`). |
| **Command** | A request to move the robot, built with the SDK builders (`RobotCommandBuilder`). See [Command and Control Architecture](../sdk/controllers/generated/command_and_control_architecture.md). |
| **Command stream** | A command channel that stays open, so your program can update the target many times (`create_command_stream()`). See [Send Once, Stream and Real-Time Control](../sdk/controllers/execution-modes.md). |
| **Component** | A part of the robot that a component-based command addresses: mobility, body (torso, right arm, left arm) and head. |
| **Control Hold Time** | How long a command stays active after it reaches its target. See [Control Hold Time](../sdk/controllers/generated/control_hold_time_and_minimum_time.md#control-hold-time). |
| **Control Manager** | The part of the robot software that runs commands. States: Idle, Enabled, Minor Fault, Major Fault. See [Robot Main Program](robot_main_program.md). |
| **Control period** | 2 ms: the cycle of the robot software and of real-time control. |
| **Cutoff frequency** | The cutoff of the low-pass filter that smooths the target of joint position, joint group position, Cartesian and optimal control commands. Parameter `<command>.cutoff_frequency`, default 15 Hz, range 0.001 to 100 Hz. A lower value gives a softer, slower motion. `set_parameter()` saves the value on the robot by default, so it stays after a reboot. See [Cutoff Frequency](../sdk/controllers/generated/control_hold_time_and_minimum_time.md#cutoff-frequency) and [From command to motor](robot_main_program.md#from-command-to-motor). |
| **E-Stop** (EMO) | The emergency stop button on the robot. Pressing it cuts the 48 V power to the actuators in hardware. See [E‑Stop Basics](../getting-started/estop-basics.md). |
| **`ee_right`, `ee_left`** | The end-effector links of the right and left arm. |
| **Execution modes** | The three ways to send commands: **Send once** (`send_command()`: one command that runs to its end), **Stream** (`create_command_stream()`: one command whose target you update) and **Real-time** (`robot.control()`: your callback sets all joints every 2 ms over UDP). See [Send Once, Stream and Real-Time Control](../sdk/controllers/execution-modes.md). |
| **Finish code** | Why a command ended: `Ok`, `Canceled`, `Preempted`, ... With robot software up to 0.11.0, the SDK shows most codes shifted by one name (a preempted or refused command shows `Canceled`). See [Fault Diagnosis](../sdk/troubleshooting/fault-diagnosis.md#finish-codes). |
| **F/T sensor** | Force/torque sensor at the wrist. Whether Model M v1.3 has one is not confirmed; see [Hardware Versions](../sdk/models/hardware-versions.md#differences-between-versions). |
| **gRPC** | The protocol of the robot software API, on port 50051. The SDK uses it. See the [Protobuf API Reference](../sdk/protos/index.md). |
| **Gripper** | Optional two-finger gripper controlled from the UPC. See [Gripper](../options/gripper.md). |
| **Hardware version** | Build version of a model (v1.0 to v1.3). See [Hardware Versions](../sdk/models/hardware-versions.md). |
| **Hotspot** | The Wi‑Fi network that the RPC opens while the HOTSPOT button is pressed in (default SSID `RBY1`, RPC address `192.168.12.1`). |
| **Joint names** | Names such as `torso_1`, `right_arm_2`, `head_0`. See [Units and Frames](units-and-frames.md#joint-order). |
| **Leader arm** | A pair of small arms that an operator moves to teleoperate the robot. Older documents call it *master arm*. See [Leader Arm](../options/leader_arm.md). |
| **LeRobot** | Open-source robot learning framework. RB-Y1 support is in [rby1-lerobot](https://github.com/RainbowRobotics/rby1-lerobot). See [Teleoperation & Data Collection](../options/teleoperation.md). |
| **Minimum Time** | The shortest time a command takes to reach its target. |
| **Mobility** | The wheels of Model A and Model M. Model UB has none. |
| **Model A, M, UB** | The three robot models: differential base, mecanum base, upper body only. See [Robot Models](../sdk/models/index.md). |
| **Parameter** | A setting stored on the RPC, for example `default.velocity_limit_scaling`. See [Parameter Reference](../sdk/controllers/generated/parameter.md). |
| **Power rails** | The robot power outputs `5v`, `12v`, `24v` and `48v`. `power_on(".*")` turns on all of them. |
| **Priority** | An integer sent with a command (default 1). A higher priority takes over joints from a running command; a command with the same or lower priority on the same joints is refused. See [Robot Main Program](robot_main_program.md#control-manager). |
| **PW/CAN connector** | The arm connector that carries the power (PW) and the CAN bus. In the wrist it connects the wrist pitch (WP) module and the tool flange to the rest of the arm; the tool flange board and the F/T sensor are devices on the CAN bus of their arm. Service procedures release it by pressing its latch. |
| **Real-time control** | Control at 500 Hz over UDP, where your program sends joint targets and torques every 2 ms (`robot.control()`). |
| **Robot PC (RPC)** | The computer inside the robot that runs the robot software, the gRPC server and the Web UI. |
| **Robot software** (core) | The program on the RPC. Its version is shown as **RPC** in the Web UI Dashboard. |
| **RPC Updater** | The tool that installs a new robot software version on the RPC. See [RPC Updater](../rpc_management_tools/rpc_updater.md). |
| **SDK** | rby1-sdk, the C++ and Python library to control the robot (`rby1_sdk` in Python). |
| **SE2 velocity** | A planar velocity of the mobile base: `[vx, vy]` in m/s and a yaw rate in rad/s. |
| **Servo** | A joint motor that is on and holds or moves the joint. `servo_on()` turns servos on. |
| **Simulator** | The robot software running with a simulated robot (MuJoCo or Isaac Sim). See [Simulation](../simulators/index.md). |
| **Soft stop** | An optional sequence before the robot software turns off the 48 V power: position lock, brakes engaged, gravity compensation reduced over about 0.5 s, then 48 V off. It runs only when the parameter [`soft_stop_enabled`](../sdk/controllers/generated/parameter.md#soft_stop_enabled) is `1` (default `0`) and a software power-off request includes 48 V. The Web UI **ESTOP** and **All Power Off** buttons also run it. It does not apply to the E-Stop button, which cuts the power in hardware. |
| **Switching** | A control state of the Control Manager: at least one accepted command is waiting to start, for example a higher-priority command that waits until the running command on the same joints has stopped. See [Control States](robot_main_program.md#control-states). |
| **Tool flange** | The interface at the end of each arm, with switchable 12 V / 24 V output. |
| **Unlimit** | Enables the Control Manager even when a joint is outside its range (the range check at enable is skipped). Use it only to bring a joint back into its range. |
| **URDF / MJCF** | Robot model files: URDF for kinematics and dynamics, MJCF for MuJoCo. They are in the `models` folder of rby1-sdk. |
| **User PC (UPC)** | The computer inside the robot for your own programs (Jetson AGX Orin). See [User PC (UPC)](upc.md). |
| **Web UI** | The browser interface on the RPC at port 5173. See [Web UI](web-ui.md). |
| **WP module** | The wrist pitch actuator module of `right_arm_5` or `left_arm_5`, between `right_arm_4` and `right_arm_6` (left arm likewise). On Model A, Model UB and Model M v1.0 to v1.2, service procedures detach it together with the parts after it (tool flange, F/T sensor, gripper). See [Detaching Guide](../maintenance/detaching_guide.md#detach-and-attach-the-wrist-pitch-wp-module). |
| **Zero pose** | All joint angles at 0: the robot stands straight. |

---

Verified against: the pages linked above; rby1-sdk v0.10.2 `include/rby1-sdk/model.h`, `include/rby1-sdk/robot.h`,
`python/robot.cpp` (`send_command`, `create_command_stream`, `control`, `set_parameter` with `write_db=True`);
robot core 670f086 `core/robots/rby1a/robot_hardware.cpp` (power rail names, soft stop sequence, tool flange and F/T sensor on the arm CAN buses),
`core/control/control_manager.h` (states), `core/control/control_manager.cpp` (priority check, `GetControlState`),
`core/control/impl/joint_position_control.h` (low-pass filter, canceling ramp at cancel and at the normal end), `core/control/impl/cartesian_control.h` (same ramp at the normal end), `core/robots/rby1a/parameters.h` (defaults and ranges), `core/base/parameters.h` (saving to the database).
Bypass line, PW/CAN connector and WP module: RBY1_Hardware training deck (260720) slides 26-28 and the WP and tool flange service decks (WP disassembly slides 5-6, tool flange slides 8 and 12);
the cable routing in the wrist is not visible in code.
