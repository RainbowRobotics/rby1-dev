# Send Once, Stream and Real-Time Control

Your program can send a command once, stream new targets to a running command, or run its own controller in real time.
This page explains the three execution modes, their rates and their limits.

::: info Applies to
Model A, Model M and Model UB with rby1-sdk 0.10.2 and robot software 0.11.x. Names are the Python names.
:::

## The three modes

| | Send once | Stream | Real-time control |
| --- | --- | --- | --- |
| SDK call | `robot.send_command(builder, priority=1)` | `robot.create_command_stream(priority=1)`, then `stream.send_command(builder)` | `robot.control(callback, port=0, priority=1)` |
| What you send | One command | A first command, then new targets for it | Joint targets and torques for **every joint**, every 2 ms |
| Who makes the motion | The robot (trajectory, limits, filter) | The robot, from each new target | Your callback |
| Connection | gRPC (TCP port 50051) | gRPC stream (TCP port 50051) | Started over gRPC, then UDP every cycle |
| Use it for | Moves to a pose, sequences, tests | Teleoperation, tracking a moving target | Your own position, velocity or torque controller |

In all three modes the Control Manager on the robot PC (RPC) computes every running command in the same control loop,
once every 2 ms (500 Hz). The mode only changes how targets reach that loop.

```mermaid
%%{init: {"htmlLabels": false, "flowchart": {"htmlLabels": false}}}%%
%% SVG text labels: the site's paragraph line height clips multi-line HTML labels.
flowchart LR
    P["Your program<br/>(UPC, your PC<br/>or a simulator host)"]
    CM["Control Manager<br/>on the RPC computes<br/>all running commands<br/>every 2 ms"]
    D["Motor drivers"]
    P -->|"Send once: one command<br/>gRPC, TCP 50051"| CM
    P -->|"Stream: new targets<br/>about 100 Hz<br/>gRPC, TCP 50051"| CM
    CM -->|"Real-time: robot state<br/>every 2 ms, UDP"| P
    P -->|"Real-time: ControlInput<br/>every 2 ms, UDP"| CM
    CM --> D
```

## Rates

- **Control loop:** 2 ms (500 Hz), for every command and every mode.
- **Stream:** send new targets at about **100 Hz** (every 10 ms), as the SDK examples `25_wiggle_motion` and
  `35_leader_arm_teleop_with_monitor` do. This is a recommended rate, not a limit: the robot does not enforce it.
  Between your updates the robot keeps computing the command every 2 ms. See [Software Architecture](../../software/architecture.md).
- **Real-time control:** your callback must answer every 2 ms cycle.

These rates assume a wired link, as between the user PC (UPC) and the RPC. Over Wi-Fi or a longer network path,
delays vary more, and a real-time loop may miss cycles. Run real-time control on the UPC or on a PC with a wired connection.

## Code on this page

The snippets are written for the [simulator](../../simulators/index.md). Run this setup block first;
[SDK Basics](../../software/sdk-basics.md) explains each step.

```python
import numpy as np
import rby1_sdk as rby

ADDRESS = "localhost:50051"  # simulator; on the robot, for example "192.168.30.1:50051"
MODEL = "a"                  # "a", "m" or "ub": the model of your robot or simulator image

robot = rby.create_robot(ADDRESS, MODEL)
if not robot.connect():
    raise SystemExit("Cannot connect to the robot")
if not robot.is_power_on(".*"):
    robot.power_on(".*")
if not robot.is_servo_on(".*"):
    robot.servo_on(".*")
if robot.get_control_manager_state().state in (
    rby.ControlManagerState.State.MinorFault,
    rby.ControlManagerState.State.MajorFault,
):
    robot.reset_fault_control_manager()
if not robot.enable_control_manager():
    raise SystemExit("Cannot enable the Control Manager")
model = robot.model()
```

::: warning CAUTION
On the robot, the snippets turn the head (`head_0`, up to 0.3 rad to each side).
Keep the E-Stop within reach and try them in the [simulator](../../simulators/index.md) first.
:::

## Send once

`send_command()` sends one command and returns a handler at once. The robot plans the motion and runs it to the end.
You cannot change the target of a running command; cancel it or send a command with a higher priority instead.

```python
rc = rby.RobotCommandBuilder().set_command(
    rby.ComponentBasedCommandBuilder().set_head_command(
        rby.JointPositionCommandBuilder().set_position([0.3, 0.0]).set_minimum_time(2.0)
    )
)
handler = robot.send_command(rc, 10)  # returns at once; the robot runs the command
# ... your program can do other work here ...
feedback = handler.get()              # blocks until the command has ended
print(feedback.finish_code)           # FinishCode.Ok when it ended normally
```

The handler also has `wait()`, `is_done()` and `cancel()`. `robot.cancel_control()` cancels every running command.
The finish codes are listed in [Fault Diagnosis](../troubleshooting/fault-diagnosis.md#finish-codes).

## Stream

A stream keeps one command running and lets you change its targets while it runs.

- The **first** command on a stream starts the command, with the stream's priority.
- **Later** commands update the targets of that command. Use the same builders for the same components in every command:
  a component that gets a different builder keeps its old target, and the robot reports no error.
- **Set the control hold time in every command.** Each command replaces the hold time of the one before;
  a command without a header has a hold time of 0 s.
- If no new command arrives within the hold time after the target is reached, the command ends and the stream closes.
  The next `stream.send_command()` then raises `RuntimeError: This command stream is expired`. Create a new stream.
- `stream.send_command(builder, timeout_ms=1000)` waits for the robot's answer and returns the feedback.
  Without an answer within `timeout_ms`, it cancels the stream and raises `RuntimeError: Timeout`.
  Call it from one thread at a time.
- `stream.cancel()` ends the command. It slows down over its canceling time, so call `robot.wait_for_control_ready(timeout_ms)`
  before you send the next command on the same joints. Until then, a new command with the same or a lower priority is refused.

A hold time of a few update periods keeps the command alive when one update is late, and stops the robot soon after your program stops.
See [Control Hold Time](./generated/control_hold_time_and_minimum_time.md#control-hold-time).

```python
import math
import time

PERIOD = 0.01  # s: 100 Hz
header = rby.CommandHeaderBuilder().set_control_hold_time(0.3)  # bridges a late update

stream = robot.create_command_stream(10)  # priority 10
t0 = time.monotonic()
while (t := time.monotonic() - t0) < 5.0:
    head = [0.3 * math.sin(2 * math.pi * 0.2 * t), 0.0]  # head_0 swings ±0.3 rad at 0.2 Hz
    rc = rby.RobotCommandBuilder().set_command(
        rby.ComponentBasedCommandBuilder().set_head_command(
            rby.JointPositionCommandBuilder()
            .set_command_header(header)  # set it in every command
            .set_position(head)
            .set_minimum_time(PERIOD * 5)
        )
    )
    stream.send_command(rc)  # waits for the robot's answer (timeout 1 s)
    time.sleep(PERIOD)
stream.cancel()                     # ends the command (it decelerates over its canceling time)
robot.wait_for_control_ready(1000)  # wait until no command runs before you send the next one
```

Examples: [32_command_stream.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/32_command_stream.py),
[33_cartesian_command_stream.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/33_cartesian_command_stream.py).

## Real-time control

In real-time control your program is the controller. Every 2 ms the robot sends its state to your program
and applies the `ControlInput` your callback returns. There are no command builders,
and the robot does not plan a trajectory, apply velocity or position limits, or filter your targets.

::: danger WARNING
Real-time control takes **all joints** of the robot: the torso, both arms, the head and, on Model A and Model M, the wheels.
Your callback sets every one of them in every cycle, and the robot applies the targets as they are.
A wrong target moves a joint at once. Keep every target inside the joint range yourself. A torso or arm target more than 0.2 rad (about 11.5°) away from the measured position
is a `MajorFault`, and the robot turns the power off ([Causes of a MajorFault](../troubleshooting/fault-diagnosis.md#causes-of-a-majorfault)).
In the first cycle, return the measured positions as targets, change targets in small steps,
and keep the E-Stop within reach. Test your controller in the [simulator](../../simulators/index.md) first.
:::

### How it connects

1. `robot.control()` opens a UDP port on your PC. With `port=0` (the default) the operating system chooses a free port.
2. It sends a real-time control command over gRPC that names this port.
3. Every 2 ms the robot sends its state over UDP to that port, at the IP address from which your gRPC connection comes.
4. The SDK calls your callback with the state and sends the returned `ControlInput` back to the robot over UDP.

Your PC must accept these UDP packets:

- Allow incoming UDP in the firewall of your PC. To open a single port, pass a fixed `port=`.
- The robot sends to the address it sees for your gRPC connection. If a NAT, a VPN or port forwarding sits between your PC and
  the robot, that address must lead back to your PC.

### ControlState and ControlInput

The callback receives a `Robot_A_ControlState` (or `_M_`, `_UB_`) and returns a `Robot_A_ControlInput` of the same model.
All arrays have one value per joint, in the joint order of the model ([Joint order](../../software/units-and-frames.md#joint-order)).

| `ControlState` field | Meaning |
| --- | --- |
| `t` | Time of the state (s) |
| `is_ready` | Whether each joint is ready for control |
| `position`, `velocity` | Measured joint positions (rad) and velocities (rad/s) |
| `current`, `torque` | Measured motor currents (A) and joint torques (N·m) |

| `ControlInput` field | Meaning |
| --- | --- |
| `mode` | Per joint: `False` (the default) means `target` is a position in rad. `True` means `target` is a velocity in rad/s; the robot adds it to the position target every cycle |
| `target` | Position (rad) or velocity (rad/s) target per joint |
| `feedback_gain` | Position feedback gain per joint, an integer from 0 to 10 (other values are clamped). With 0 a joint does not hold its position |
| `feedforward_torque` | Extra torque per joint (N·m). The robot adds the gravity torque of its model on top (and a friction compensation torque on the arm joints when [`friction_compensation_enabled`](./generated/parameter.md#friction_compensation_enabled) is 1) |
| `finish` | `True` ends real-time control |

There is no minimum time and no velocity limit: your callback makes the trajectory, for example with
`rby.math.TrapezoidalMotionGenerator` as in example 34.
A new `ControlInput` has all targets 0, all gains 0 and position mode, so fill every field before you return it.

### When it ends

- **Your callback returns `finish = True`.** The joints hold their current position, and `robot.control()` returns `True`.
- **Answers stop arriving.** In a cycle without a new answer, the robot applies the last `ControlInput` again, including its torque.
  After [`real_time_control.max_timeout_count`](./generated/parameter.md#real_time_controlmax_timeout_count) cycles in a row
  without an answer (default 10, which is 20 ms; range 1-500), real-time control ends, the joints hold their current position,
  and `robot.control()` returns `False`.
- **A joint was not ready when you enabled the Control Manager**, for example because its servo was off: real-time control fails at once
  and the Control Manager goes to `MinorFault`. If a joint stops being ready while real-time control runs, the Control Manager goes to
  `MajorFault` and turns the power off ([Causes of a MajorFault](../troubleshooting/fault-diagnosis.md#causes-of-a-majorfault)).
  Turn on the servos of all joints before you enable the Control Manager.
- **Another command takes the joints.** Because real-time control uses all joints, any other command on any joint is refused
  unless its priority is higher; a higher-priority command ends real-time control. Start real-time control only when no other command runs
  (`robot.wait_for_control_ready(timeout_ms)`).

`robot.control()` blocks until real-time control ends. Run it in its own thread, as example 34 does, and keep the callback short:
no file or network access, no long computations. Example 34 also turns off Python's garbage collector (`gc.disable()`) while the loop runs.

### Example

This callback holds the measured pose, swings `head_0` by up to 0.2 rad for 4 s and then ends.

```python
import math

ControlInput = {"a": rby.Robot_A_ControlInput,
                "m": rby.Robot_M_ControlInput,
                "ub": rby.Robot_UB_ControlInput}[MODEL]
head_0 = model.head_idx[0]
start = {}


def control(state):
    if not start:
        start["t"] = state.t
        start["q"] = state.position.copy()  # hold the measured pose
    t = state.t - start["t"]
    target = start["q"].copy()
    target[head_0] += 0.2 * math.sin(2 * math.pi * 0.5 * t) * min(t, 1.0)  # small, slow swing

    i = ControlInput()           # mode = False: position targets for every joint
    i.target = target
    i.feedback_gain.fill(10)     # 0-10
    i.feedforward_torque.fill(0) # N·m, on top of the gravity torque the robot adds
    i.finish = t >= 4.0          # True ends real-time control
    return i


ok = robot.control(control)      # blocks until finish is True or the loop ends
print("finished normally" if ok else "ended by the robot or an error")
```

Example: [34_real_time_control.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/34_real_time_control.py)
(a trapezoidal trajectory to a pose; it runs `robot.control()` in a thread).
The C++ structs are described in [ControlInput & ControlState](../cpp/client/control-loop-types.md).

## Choosing a mode

- Start with **send once**. It is the simplest, and the robot keeps the motion smooth and within its limits.
- Use a **stream** when the target changes while the robot moves, for example from a joystick, a leader arm or a vision system.
- Use **real-time control** only when you need your own control law every 2 ms, for example a torque controller.
  You then take over the work that the robot's controllers do: trajectory, limits and safety checks.

Which controller to send in the first two modes is explained in [Choosing a Controller](./choosing-a-controller.md).

## API reference

- [Robot client (Python)](../python/client/index.md): `send_command`, `create_command_stream`, `control`, the handlers and the
  real-time types, for example [`Robot_A_ControlInput`](../python/generated/rby1_sdk.Robot_A_ControlInput.md) and
  [`Robot_A_ControlState`](../python/generated/rby1_sdk.Robot_A_ControlState.md).
- [ControlInput & ControlState (C++)](../cpp/client/control-loop-types.md).

---

Verified against: rby1-sdk v0.10.2 `python/robot.cpp` (`send_command`, `create_command_stream`, stream `send_command` with
`timeout_ms`, `cancel`, `control` with `port=0` and `priority=1`, `wait_for_control_ready`, `ControlInput` and `ControlState` bindings),
`src/robot.cpp` (stream errors `This command stream is expired`, `Last command does not finish yet` and `Timeout`; `Control()` binds the
UDP port, sends `RealTimeControlCommand` with it, answers to the sender of each state packet and returns `true` only after `finish`),
`include/rby1-sdk/robot.h` (`ControlInput`: `mode`, `target`, `feedback_gain`, `feedforward_torque`, `finish`; no minimum time),
`include/rby1-sdk/net/udp_server.h`, `include/rby1-sdk/model.h` (`kControlPeriod = 0.002`), `protos/rb/api/whole_body_command.proto`,
`examples/python/25_wiggle_motion.py`, `32_command_stream.py`, `33_cartesian_command_stream.py`, `34_real_time_control.py`,
`35_leader_arm_teleop_with_monitor.py`; robot core 0.11.x (dev 670f086) `core/control/impl/rt.h` (state sent every cycle,
all-joint mask, position and velocity modes, target copied without a position clamp, gain clamp 0-10, last input reused, timeout end, ready check),
`core/service/service.cpp` (peer IP of the gRPC call, stream update and close when the command finishes),
`core/service/srv_robot_command_builder.cpp`, `srv_command_base.h` (hold time per command), `srv_arm_command.cpp` (a different builder
in a stream update is ignored), `core/control/control_manager.cpp` (2 ms loop, priority rule, gravity torque added at the target, friction compensation torque,
position limits checked only at Enable, joints not ready at Enable left out, MajorFault when a joint's ready or power drops,
0.2 rad tracking check, MinorFault on a failed state check, `WaitForControlReady`), `core/robots/rby1a/parameters.h`
(`real_time_control.max_timeout_count` 10, 1-500; `friction_compensation_enabled` 0; the same in `rby1m` and `rby1ub`).
All snippets ran in order against the MuJoCo simulator image `rby1-sim:0.10.6-m_v1.2` with rby1-sdk 0.10.2, with the simulator
in a Docker bridge network (simulation only; not run on a robot). Stream expiry, an ignored builder change, a refused low-priority command
and the real-time timeout (a 100 ms stall in the callback) were also checked there.
Source decks: RBY1_SDK.pptx (training set 260720), slides 19 and 37-40 (the wired-link note is from slide 37); RBY1_RPC.pptx, slide 14 (500 Hz loop).
