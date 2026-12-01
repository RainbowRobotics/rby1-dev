# SDK Basics: Connect, Power, State, Enable

Connect to the robot or the simulator with the Python SDK, turn on power and servos, read the state and enable the Control Manager.
The page ends with a first motion command, sent once and as a stream.

::: info Applies to
Model A, Model M and Model UB with rby1-sdk 0.10.2 and robot software 0.11.x.
The simulator images (robot software 0.10.6) run the same code, except where this page notes a difference.
:::

Install the SDK first ([SDK Installation](../getting-started/sdk-install-and-state.md)).
The sections build on each other, but every code block runs on its own (except the last one, which needs the SDK examples).
Set `ADDRESS` and `MODEL` at the top of each block.

## Where your program runs

The robot software runs on the robot PC (RPC). It serves the SDK over gRPC on port `50051`.
Your program can run on any computer that reaches this port, and the code is the same in every case:

| Your program runs on | `ADDRESS` | Notes |
| --- | --- | --- |
| The user PC (UPC) inside the robot | `192.168.30.1:50051` | Wired link to the RPC. See [User PC (UPC)](upc.md). |
| Your PC on the robot hotspot | `192.168.12.1:50051` | See [Hotspot & Web UI](../getting-started/hotspot-and-webui.md). |
| Your PC on your Wi‑Fi network | `<RPC IP>:50051` | See [External Access Point](../getting-started/connect-external-ap.md). |
| Your PC with the simulator | `localhost:50051` | The simulator runs the robot software on a MuJoCo model. See [MuJoCo](../simulators/mujoco.md). |

Prefer the UPC for programs that stream commands at a high rate: its wired link has less delay than Wi‑Fi.
Try new code on the simulator first. The examples on this page use `localhost:50051`.
For the real robot, change only `ADDRESS` and `MODEL`.

## How a call reaches the robot

Each SDK call becomes a protobuf message, which the gRPC client sends to the gRPC server of the robot software.
Motion commands are put together with command builders first.

```mermaid
flowchart TD
    A["Your program"] --> B["rby1-sdk (Python or C++)"]
    B --> C["Protobuf message"]
    C --> D["gRPC client"]
    D -->|"TCP port 50051"| E["Robot software on the RPC"]
```

Two examples, a power command and a motion command, take these steps:

| Step | Power command | Motion command |
| --- | --- | --- |
| Your program calls | `robot.power_on("48v")` | `robot.send_command(builder)`, or `stream.send_command(builder)` on a stream from `robot.create_command_stream()` |
| rby1-sdk fills the request | `PowerCommandRequest { name: "48v", command: COMMAND_POWER_ON }` | `RobotCommandRequest { robot_command: builder.Build(), priority }` |
| gRPC client calls | `PowerService.PowerCommand` | `RobotCommandService.RobotCommand` (once) or `RobotCommandService.RobotCommandStream` (stream) |
| Robot software on the RPC | switches the power rail | passes the command to the Control Manager |

The message and service definitions are in the [Protobuf (gRPC) API](../sdk/protos/index.md) reference.
Programs in other languages can use them directly.

## Connect and check the model

```python
import rby1_sdk as rby

ADDRESS = "localhost:50051"  # simulator; from the UPC: "192.168.30.1:50051"
MODEL = "a"                  # "a", "m" or "ub": must match the robot or the simulator image

robot = rby.create_robot(ADDRESS, MODEL)
if not robot.connect():  # 5 attempts of 1 s each by default
    raise SystemExit(f"Cannot connect to {ADDRESS}")

info = robot.get_robot_info()
# Model A has 24 joints, Model M 26 and Model UB 18, so a wrong MODEL gives a different count.
if info.degree_of_freedom != robot.model().robot_dof:
    raise SystemExit(f"Wrong model '{MODEL}': the robot has {info.degree_of_freedom} joints")

print("Robot software:", info.version)
print("Power rails:", [p.name for p in info.power_infos])
print("Joints:", [j.name for j in info.joint_infos])
```

`create_robot()` raises `RuntimeError` for an unknown model name. `connect()` returns `False` when nothing answers at `ADDRESS`;
see [Connection Troubleshooting](../getting-started/connection-troubleshooting.md).

## Power and servos

Before the motors can move, turn on the power rails and then the servos (the motor drivers of the joints).

| Call | Selects | Returns |
| --- | --- | --- |
| `robot.power_on(pattern)`, `robot.power_off(pattern)` | power rails | `True` on success |
| `robot.is_power_on(pattern)` | power rails | `True` if every matching rail is on |
| `robot.servo_on(pattern)`, `robot.servo_off(pattern)` | joints | `True` on success |
| `robot.is_servo_on(pattern)` | joints | `True` if every matching joint is ready and reported its state within the last 100 ms |

### Names

| | Robot | Simulator |
| --- | --- | --- |
| Power rails | `5v`, `12v`, `24v`, `48v` | `main` (one rail) |
| Joints | the joint names of the model, for example `torso_0`, `right_arm_3`, `head_1` | the same |

The joint names and their order are listed in [Units and Frames](units-and-frames.md#joint-order).
The display on the backpack shows one dot per rail (see [Status Display and LED](../getting-started/status-indicators.md)); the simulator window shows the single rail `main`:

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/software/sdk-basics/01-robot-display-power-on.webp')" alt="The backpack display with a green dot after each power rail (5v, 12v, 24v, 48v); the network name and the version line are blurred." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/software/sdk-basics/02-simulator-display-power-on.webp')" alt="The simulator status window with a green dot after its only power rail, main." class="center white-bg" style="width:auto;max-width:190px">

</div>

</div>

A green dot means the rail is on, a red dot means it is off.
The white dot next to the logo in both pictures is the Control Manager state (`Idle`); see [Enable the Control Manager](#enable-the-control-manager).

### Patterns

The argument is a regular expression (ECMAScript syntax), and it must match the **whole** name.
Names are lower case, and the match is case-sensitive.

| Pattern | Selects | Example result |
| --- | --- | --- |
| `.*` | everything | all rails (`main` in the simulator); all joints, including the wheels and the head |
| `48v` | exactly `48v` | the 48 V rail only |
| `5v\|12v` | `5v` or `12v` | the 5 V and 12 V rails |
| `left_.*` | every name that starts with `left_` | `left_arm_0` … `left_arm_6`, and on Model A also `left_wheel` |
| `left_arm_.*` | the left arm only | `left_arm_0` … `left_arm_6` |
| `^(?!head_).*` | every name that does not start with `head_` | all joints except `head_0` and `head_1` (the wheels are included) |

Check what a pattern selects before you use it. Python's `re.fullmatch` gives the same result for the patterns above:

```python
import re

import rby1_sdk as rby

ADDRESS = "localhost:50051"
MODEL = "a"

robot = rby.create_robot(ADDRESS, MODEL)
if not robot.connect():
    raise SystemExit(f"Cannot connect to {ADDRESS}")
info = robot.get_robot_info()

def matching(pattern, names):
    return [name for name in names if re.fullmatch(pattern, name)]

print(matching("^(?!head_).*", [j.name for j in info.joint_infos]))
print(matching("48v", [p.name for p in info.power_infos]))  # [] in the simulator
```

A pattern that matches no name does not raise an error everywhere:

| Call | Robot | Simulator |
| --- | --- | --- |
| `power_on`, `power_off`, `servo_on` | returns `True` and changes nothing | returns `False` |
| `is_power_on` | raises `RuntimeError` (`No matched dev name`) | the same |
| `is_servo_on` | returns `True` | the same |

So `power_on("48V")` returns `True` on the robot but turns nothing on. Use the names exactly as `get_robot_info()` reports them.

### Turn on power and servos

This block runs on the robot and on the simulator, because `.*` matches the rails of both:

```python
import rby1_sdk as rby

ADDRESS = "localhost:50051"
MODEL = "a"
POWER = ".*"  # all rails
SERVO = ".*"  # all joints; for example "^(?!head_).*" leaves the head off

robot = rby.create_robot(ADDRESS, MODEL)
if not robot.connect():
    raise SystemExit(f"Cannot connect to {ADDRESS}")

if not robot.is_power_on(POWER) and not robot.power_on(POWER):
    raise SystemExit(f"Power on ({POWER}) failed")
if not robot.is_servo_on(SERVO) and not robot.servo_on(SERVO):
    raise SystemExit(f"Servo on ({SERVO}) failed")
print("Power and servos are on")
```

::: warning CAUTION
On the robot, turning the servos on makes the motors hold the joints.
Keep the E-Stop within reach and keep people away from the robot.
:::

- `servo_on()` fails while the Control Manager is `Enabled`. Turn on every servo you need **before** you enable.
- `servo_on()` fails on the robot when a matching motor driver sends no data (for example, when the power is off) or reports an error.
  The robot log names the joint.
- Do not turn rails or servos on or off while the Control Manager is `Enabled`: a rail that changes, or a controlled joint that
  stops being ready (servo off, driver fault), stops all commands with a fault (see [Fault Diagnosis](../sdk/troubleshooting/fault-diagnosis.md)).

## Read the state

`robot.get_state()` returns the latest state. Every per-joint array (`position`, `velocity`, `torque`, `current`, `is_ready`, ...)
has one entry per joint, in the joint order of the model. Command vectors use the same order, so a wrong index moves the wrong joint.

Do not hard-code the indexes: Model A, Model M and Model UB have different joint orders
(tables in [Units and Frames](units-and-frames.md#joint-order) and on the [Model A](../sdk/models/generated/model_a.md),
[Model M](../sdk/models/generated/model_m.md) and [Model UB](../sdk/models/generated/model_ub.md) pages).
Get them from the model:

```python
import numpy as np

import rby1_sdk as rby

ADDRESS = "localhost:50051"
MODEL = "a"

robot = rby.create_robot(ADDRESS, MODEL)
if not robot.connect():
    raise SystemExit(f"Cannot connect to {ADDRESS}")

model = robot.model()
state = robot.get_state()

print("Torso indexes:", model.torso_idx)
print("Torso [rad]:", state.position[model.torso_idx])
print("Right arm [deg]:", np.rad2deg(state.position[model.right_arm_idx]))
print("Head [rad]:", state.position[model.head_idx])

# One joint by name
i = model.robot_joint_names.index("right_arm_3")
print("right_arm_3 [rad]:", state.position[i], "ready:", state.is_ready[i])

print("Power:", [(p.name, s.state) for p, s in zip(robot.get_robot_info().power_infos, state.power_states)])
```

| Model property | Joints |
| --- | --- |
| `mobility_idx` | wheels (empty on Model UB) |
| `torso_idx` | torso |
| `right_arm_idx`, `left_arm_idx` | right arm, left arm |
| `body_idx` | torso, right arm and left arm, in this order |
| `head_idx` | head |
| `robot_joint_names` | all joint names, in index order |

To receive the state continuously, use `robot.start_state_update(callback, rate)` (SDK example `04_robot_state_stream.py`).
The fields of the state are listed in [SDK Installation](../getting-started/sdk-install-and-state.md#connect-and-read-the-state).
The simulator has no E-Stop, so its `emo_states` list is empty.

## Enable the Control Manager

The Control Manager runs every motion command. It accepts commands only while it is `Enabled`.
The order is: power on, servos on, reset a fault if there is one, enable.

```python
import rby1_sdk as rby

ADDRESS = "localhost:50051"
MODEL = "a"

robot = rby.create_robot(ADDRESS, MODEL)
if not robot.connect():
    raise SystemExit(f"Cannot connect to {ADDRESS}")

if not robot.is_power_on(".*") and not robot.power_on(".*"):
    raise SystemExit("Power on failed")
if not robot.is_servo_on(".*") and not robot.servo_on(".*"):
    raise SystemExit("Servo on failed")

State = rby.ControlManagerState.State
if robot.get_control_manager_state().state in (State.MinorFault, State.MajorFault):
    if not robot.reset_fault_control_manager():  # back to Idle
        raise SystemExit("Fault reset failed: read the robot log")

if not robot.enable_control_manager():  # standard mode: joint ranges are checked
    raise SystemExit("Enable failed: read the robot log")
print(robot.get_control_manager_state().state)  # State.Enabled
```

The dot next to the logo on the display (and in the simulator window) turns from white (`Idle`) to blue (`Enabled`).
It is green while a command runs and red after a fault. See [Control Manager states](../sdk/troubleshooting/fault-diagnosis.md#control-manager-states) for each state.

What to know about enabling:

- **Only the joints that are ready (servo on) when you enable are controlled.** To add joints later,
  disable the Control Manager (`disable_control_manager()`, refused while a command runs), turn on their servos and enable again.
- **Enabling fails** when a fault is not reset, when the hardware is not ready, when the robot state has not been updated
  for 500 ms, or when a ready joint is outside its position range.
  The robot log gives the reason; see [Enable fails](../sdk/troubleshooting/fault-diagnosis.md#enable-fails).
- **Reset** is refused while the state is `Enabled`, and after a `MajorFault` until the fault reaction has finished.
  A `MajorFault` turns off the 48 V rail and, by default, all other rails
  (parameter [`major_fault_power_off_target`](../sdk/controllers/generated/parameter.md#major_fault_power_off_target)),
  so turn the power and the servos on again after the reset. See [Recover](../sdk/troubleshooting/fault-diagnosis.md#recover).
- **Unlimit mode.** `enable_control_manager(unlimited_mode_enabled=True)` skips only the joint range check at enable time.
  Commands still keep their own limits. Use it only to bring a joint back into its range
  ([Enable fails: a joint is outside its range](../sdk/troubleshooting/fault-diagnosis.md#joint-out-of-range)).
- `enable_control_manager()` returns `True` at once when the Control Manager is already `Enabled`, and the mode stays as it was.
  To leave Unlimit mode, disable and enable again.

::: danger WARNING
In Unlimit mode a joint can start outside its range, and the robot can hit itself.
See [Unlimit Mode](../precautions/control_and_system.md#unlimit-mode).
:::

## Send a first command

A motion command is a tree of builders: `RobotCommandBuilder` → `ComponentBasedCommandBuilder` → body, mobility or head command →
a controller such as `JointPositionCommandBuilder`. [Command and Control Architecture](../sdk/controllers/generated/command_and_control_architecture.md)
lists all builders.

There are two ways to send it:

| Call | Use it for | Returns |
| --- | --- | --- |
| `robot.send_command(builder, priority=1)` | one command that runs to its end, for example a move to a pose | a handler: `get()` waits and returns the feedback; `wait()`, `is_done()`, `cancel()` |
| `robot.create_command_stream(priority=1)` | a command whose target you update continuously, for example teleoperation | a stream: call `send_command(builder)` for every new target; `cancel()` ends it |

Commands sent while the Control Manager is not `Enabled` are refused: the command ends at once with a finish code other than `Ok`
(see [Command finish codes](../sdk/troubleshooting/fault-diagnosis.md#finish-codes)).

### Send once: move to the zero pose

::: warning CAUTION
On the robot, this moves the torso and both arms to the zero pose (all angles 0) over at least 10 seconds.
Clear the reach of the arms and the torso, and keep the E-Stop within reach. See [First Motion](../getting-started/first-motion.md).
:::

```python
import numpy as np

import rby1_sdk as rby

ADDRESS = "localhost:50051"
MODEL = "a"

robot = rby.create_robot(ADDRESS, MODEL)
if not robot.connect():
    raise SystemExit(f"Cannot connect to {ADDRESS}")
if not robot.is_power_on(".*") and not robot.power_on(".*"):
    raise SystemExit("Power on failed")
if not robot.is_servo_on(".*") and not robot.servo_on(".*"):
    raise SystemExit("Servo on failed")
State = rby.ControlManagerState.State
if robot.get_control_manager_state().state in (State.MinorFault, State.MajorFault):
    robot.reset_fault_control_manager()
if not robot.enable_control_manager():
    raise SystemExit("Enable failed")

model = robot.model()


def joint_position(dof):
    return rby.JointPositionCommandBuilder().set_position(np.zeros(dof)).set_minimum_time(10.0)


body = (
    rby.BodyComponentBasedCommandBuilder()
    .set_torso_command(joint_position(len(model.torso_idx)))  # 6 joints; 2 on Model UB (torso_hp, torso_5)
    .set_right_arm_command(joint_position(len(model.right_arm_idx)))
    .set_left_arm_command(joint_position(len(model.left_arm_idx)))
)
command = rby.RobotCommandBuilder().set_command(rby.ComponentBasedCommandBuilder().set_body_command(body))

feedback = robot.send_command(command).get()  # blocks until the motion ends
print(feedback.finish_code)  # FinishCode.Ok when the pose was reached
```

### Stream: move the head

::: warning CAUTION
On the robot, this first moves the head to `[0, 0]` (`head_0`, `head_1`) over at least 3 seconds.
Then it turns the head left and right (`head_0`, up to 0.3 rad to each side) for about 8 seconds.
A stream that starts far from the current pose makes the joints jump to the first target, so always move to the start pose first.
:::

```python
import math
import time

import numpy as np

import rby1_sdk as rby

ADDRESS = "localhost:50051"
MODEL = "a"

robot = rby.create_robot(ADDRESS, MODEL)
if not robot.connect():
    raise SystemExit(f"Cannot connect to {ADDRESS}")
if not robot.is_power_on(".*") and not robot.power_on(".*"):
    raise SystemExit("Power on failed")
if not robot.is_servo_on(".*") and not robot.servo_on(".*"):
    raise SystemExit("Servo on failed")
State = rby.ControlManagerState.State
if robot.get_control_manager_state().state in (State.MinorFault, State.MajorFault):
    robot.reset_fault_control_manager()
if not robot.enable_control_manager():
    raise SystemExit("Enable failed")

head_dof = len(robot.model().head_idx)  # head_0, head_1


def head_command(position, minimum_time):
    return rby.RobotCommandBuilder().set_command(
        rby.ComponentBasedCommandBuilder().set_head_command(
            rby.HeadCommandBuilder(
                rby.JointPositionCommandBuilder()
                # In a stream: holds the last target for 1 s if no new one arrives, then the command ends.
                .set_command_header(rby.CommandHeaderBuilder().set_control_hold_time(1.0))
                .set_position(position)
                .set_minimum_time(minimum_time)
            )
        )
    )


# Start pose of the stream: move there slowly, once, and wait for the end.
feedback = robot.send_command(head_command(np.zeros(head_dof), 3.0)).get()
if feedback.finish_code != rby.RobotCommandFeedback.FinishCode.Ok:
    raise SystemExit(f"Head move failed: {feedback.finish_code}")

PERIOD = 0.01  # s: one new target every 10 ms (about 100 Hz)
stream = robot.create_command_stream()
try:
    start = time.monotonic()
    while (t := time.monotonic() - start) < 8.0:
        head = np.array([0.3 * math.sin(2 * math.pi * t / 4.0), 0.0])  # starts at [0, 0], the start pose
        stream.send_command(head_command(head, 0.1))
        time.sleep(PERIOD)
finally:
    stream.cancel()
```

The control loop of the robot runs every 2 ms, whatever your update rate. About 100 Hz is a good rate for streams
([Software Architecture](architecture.md)). For control hold time and minimum time, see
[Motion Timing and Filtering](../sdk/controllers/generated/control_hold_time_and_minimum_time.md).

### Helpers in the SDK examples

Most SDK examples start with `initialize_robot()` and move with `movej()`. These two functions are **not** part of the
`rby1_sdk` package. They are defined in `examples/python/00_helper.py` of the
[rby1-sdk repository](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/00_helper.py):

- `initialize_robot(address, model, power=".*", servo=".*")` connects, turns on the power and the servos, resets a fault and enables
  the Control Manager in the standard mode. It ends the program (`exit(1)`) when a step fails.
- `movej(robot, torso=None, right_arm=None, left_arm=None, minimum_time=0)` sends a joint position command with `send_command`,
  waits for the end and returns `True` when the finish code is `Ok`.

A module name cannot start with a digit, so the examples load the file with `importlib`.
This block needs the examples: clone the [rby1-sdk repository](https://github.com/RainbowRobotics/rby1-sdk) at tag `v0.10.2`
and run your program from `examples/python`, or copy `00_helper.py` next to your program:

```python
import importlib

ADDRESS = "localhost:50051"
MODEL = "a"

helper = importlib.import_module("00_helper")  # 00_helper.py in the current folder
robot = helper.initialize_robot(ADDRESS, MODEL)  # exits the program when a step fails
print(robot.get_control_manager_state().state)  # State.Enabled
```

## Next steps

- [Command and Control Architecture](../sdk/controllers/generated/command_and_control_architecture.md): all controllers and builders.
- [Examples](../examples/ex.md): the SDK examples by topic.
- [Fault Diagnosis](../sdk/troubleshooting/fault-diagnosis.md): Control Manager states, faults and recovery.

---

Verified against: rby1-sdk v0.10.2 `python/robot.cpp` (`connect` defaults, `power_on`, `servo_on`, `enable_control_manager`,
`send_command`, `create_command_stream`, stream and command handlers), `src/robot.cpp` (`IsPowerOn`, `IsServoOn` matching with
`std::regex_match`, return values of `EnableControlManager` and `ResetFaultControlManager`, gRPC services used),
`python/model.cpp`, `python/robot_info.cpp`, `python/robot_state.cpp`, `python/control_manager_state.cpp`,
`python/robot_command_builder.cpp` (`HeadCommandBuilder`, `CommandHeaderBuilder`), `python/robot_command_feedback.cpp`, `include/rby1-sdk/model.h`,
`python/rby1_sdk/__init__.py` (`create_robot`), `protos/rb/api/power.proto`, `power_service.proto`, `robot_command.proto`, `robot_command_service.proto`,
`examples/python/00_helper.py`, `04_robot_state_stream.py`, `23_zero_pose.py`, `26_cancel_control.py`, `32_command_stream.py`;
robot core 0.11.x (dev 670f086; the same in v0.10.6) `core/robots/rby1a/robot_hardware.cpp` (power rail names, power and
servo-on matching, result for no match; the same in `rby1m` and `rby1ub`), `core/hardware/simulation.cpp` and
`core/robots/robot_simulation_base.h` (rail `main`, no E-Stop, result for no match), `core/service/service.cpp` (servo-on refused
while enabled), `core/control/control_manager.cpp` (`Enable` incl. the 500 ms state timeout, `Disable`, `ResetFault`, power or ready change while enabled),
`core/robots/rby1a/robot_app.cpp` and `parameters.h` (`major_fault_power_off_target`), `core/hardware/display.cpp` (rail dots,
Control Manager state dot; the same code for the display and the simulator window).
Pattern results checked with `std::regex_match` (ECMAScript) and Python `re.fullmatch`.
Source deck: RB-Y1 SDK deck (2026-07), slides 4-5, 10, 13-20, 30 and 37; display photo and simulator window from slide 15, Idle and Enabled dots from slide 17.
