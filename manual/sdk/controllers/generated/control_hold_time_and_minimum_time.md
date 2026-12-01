# Motion Timing and Filtering

Four settings decide how long a command runs and how smoothly the robot follows it: minimum time, control hold time, the cutoff frequency of the target filter, and canceling time, plus the robot-wide time scale that slows all of them.
This page explains each one, with plots recorded in the simulator.

::: info Applies to
Model A, Model M and Model UB with robot software 0.11.x and rby1-sdk 0.10.2. The parameter names, defaults and ranges on this page are the same on all three models.
:::

| Setting | Where you set it | Default | What it changes |
| --- | --- | --- | --- |
| [Minimum time](#minimum-time) | `set_minimum_time()` on the command builder, per command | 0 s: as fast as the limits allow | How long the motion to the target takes |
| [Control hold time](#control-hold-time) | `CommandHeaderBuilder().set_control_hold_time()`, per command | 0 s | How long the command stays active after the target is reached |
| [Cutoff frequency](#cutoff-frequency) | Robot parameter `<command>.cutoff_frequency` | 15 Hz | How closely and how smoothly the robot follows the planned trajectory |
| [Canceling time](#canceling-time) | Robot parameter `<command>.canceling_time` | 0.1 s | How long the robot takes to stop after a command is canceled |

For a joint position command, the robot software builds the target in this order every 2 ms control cycle:

```mermaid
graph LR
    A["Your target<br/>(position, limits, minimum time)"] --> B["Trajectory<br/>(trapezoidal velocity profile)"]
    B --> C["Low-pass filter<br/>(cutoff frequency)"]
    C --> D["Control Manager<br/>(adds gravity torque)"]
    D --> E["Motor drivers"]
```

---
## Control State Transition

<img :src="$withBase('/images/sdk/control_hold_time_and_minimum_time/robot_control_state_transitions.png')" alt="State diagram of a command: Initializing, then moving to the target and maintaining it, then finished when the control hold time expires." class="center rounded-img" style="width:600px">

The feedback of a command (`RobotCommandFeedback`) reports its status and, when it has ended, its finish code:

| Status | Meaning |
| --- | --- |
| `Idle` | The command has not started. |
| `Initializing` | The robot software prepares the command. |
| `Running` | The command runs. |
| `Finished` | The command has ended. Read `finish_code`: `Ok` when it ended normally. |

The diagram calls the end state *ControlFinished*; in the SDK it is the status `Finished`.
All finish codes are listed in [Fault Diagnosis](../../troubleshooting/fault-diagnosis.md#finish-codes).

---
## Minimum Time

Minimum Time represents the minimum duration required for the robot to reach the target state.

Set it on the command builder, for example `rby1_sdk.JointPositionCommandBuilder().set_minimum_time(3.0)` (seconds).
If you do not set it, the minimum time is **0 s** and the robot moves as fast as the velocity and acceleration limits allow.

### How It Works (Minimum Time)

- Larger values: The robot reaches the target more slowly.
- Smaller values: The robot reaches the target more quickly.
- Constraints: If Minimum Time is set faster than the hardware specifications or speed/acceleration limits allow, the robot may not reach the target within that time, and the actual time to reach the target will naturally increase.

For a joint position command, the robot software plans a trapezoidal velocity profile for each joint: accelerate, move at a constant velocity, decelerate.

1. It computes the time each joint needs at its velocity and acceleration limits.
2. The duration of the motion is the larger of the minimum time and the time of the slowest joint.
3. For every other joint, it lowers the constant velocity so that all joints of the command start and arrive together. The acceleration stays at the limit.

The limits are the values you pass with `set_velocity_limit()` and `set_acceleration_limit()` (rad/s and rad/s²).
Without them, the robot uses the joint limits of the robot model, multiplied by the parameters `default.velocity_limit_scaling` and `default.acceleration_limit_scaling` (both 1.0 by default; see [Parameter Reference](./parameter.md)).

For velocity commands (`JointVelocityCommandBuilder`, `SE2VelocityCommandBuilder`), the minimum time is the time to reach the target velocity.

#### Example

The plot below moves the right arm to the pose of tutorial Example 5, in which `right_arm_3` goes from 0° to −120° and the other joints move less, with a velocity limit of 90°/s and an acceleration limit of 90°/s² on all right-arm joints, and compares four minimum times. The dashed line marks the requested minimum time.

<img :src="$withBase('/images/sdk/control_hold_time_and_minimum_time/01-minimum-time.png')" alt="Four plots of the right_arm_3 target angle over time for minimum times of 0.5, 1, 3 and 5 seconds." class="center white-bg" style="width:600px">

- With these limits the fastest possible move takes about 2.3 s: 1 s to accelerate to 90°/s, about 0.3 s at constant velocity, 1 s to decelerate.
  A minimum time of 0.5 s or 1 s is shorter than that, so both moves take about 2.3 s and look the same.
- With 3 s the constant velocity drops to about 49°/s; with 5 s to about 25°/s. Because the acceleration stays at 90°/s², the ramps get shorter and the motion looks almost linear.

---
## Control Hold Time

Control Hold Time defines the duration for which the robot maintains the target (position/velocity) after reaching it.

Set it in the command header, for example `rby1_sdk.CommandHeaderBuilder().set_control_hold_time(0.3)` (seconds; C++: `CommandHeaderBuilder().SetControlHoldTime(0.3)`).
If it is not set, the hold time is **0 s**.

::: danger WARNING
For velocity commands of the mobile base (`SE2VelocityCommand` and `JointVelocityCommand`), "maintaining the target" means
**the robot keeps moving at the last target velocity** for the whole Control Hold Time, and only then decelerates to a stop.
If your program stops sending commands (crash, network loss), the robot keeps moving for that time.
Keep the hold time for velocity commands short: a few times the stream period.
:::

### How It Works (Control Hold Time)

- When a control command is sent, the robot moves toward the target while considering constraints such as speed and acceleration limits.
- Once the target is reached, the robot maintains the target state for the duration of the Control Hold Time.
- After the Control Hold Time expires, the control ends, and the command status becomes `Finished`.

For a joint position command, the command ends this long after it received its last target:

> trajectory duration + filter settling time + control hold time + canceling time

- The filter settling time is 5 / (2π × cutoff frequency): about 0.05 s at the default 15 Hz (see [Cutoff Frequency](#cutoff-frequency)).
- At the end the command ramps its clock down over the canceling time (0.1 s by default) before it reports `Finished`. The target is already reached, so the robot does not move during this ramp.

With `send_command(...).get()`, the call returns only after the hold time has passed.

---
## Common Mistake

One common mistake is setting the Control Hold Time too short, especially in **Stream Mode**. As shown in the [state diagram](#control-state-transition), the control remains active only until the command status becomes **`Finished`**. If the Control Hold Time is too short and the stream cycle is too long, the stream may expire, causing the control to end prematurely.

To better understand how Control Hold Time affects each mode, let’s examine its impact:

### Once Mode

- A single control command is sent, and the robot moves toward the target.
- Once the target is reached, the robot maintains the state (position/velocity) for the duration of the Control Hold Time.

#### Impact in Once Mode

- If the Control Hold Time is too short, the robot may not maintain the target long enough to complete its intended task.
A well-configured Control Hold Time ensures the robot holds its target state as needed before the command status becomes **`Finished`**.

### Stream Mode

- Commands are sent continuously, allowing dynamic updates to the target while the control remains active.

#### Impact in Stream Mode

- If the Control Hold Time is too short and the stream cycle is too long, the command may become **`Finished`** too early, causing the stream to expire.
- A properly configured Control Hold Time ensures the robot remains active between stream updates, preventing interruptions.

Each new target on the stream starts a new trajectory from the current point and velocity of the running trajectory, so the motion stays smooth, and the timing above starts again.
The hold time is read from **each** message: a message without a command header uses a hold time of 0 s.
So set the hold time in every message you send on the stream:

```python
import time
import rby1_sdk as rby

def right_arm_target(q, hold_time=0.3):
    return rby.RobotCommandBuilder().set_command(
        rby.ComponentBasedCommandBuilder().set_body_command(
            rby.BodyComponentBasedCommandBuilder().set_right_arm_command(
                rby.JointPositionCommandBuilder()
                .set_command_header(rby.CommandHeaderBuilder().set_control_hold_time(hold_time))
                .set_minimum_time(0.1)
                .set_position(q)  # 7 values in rad
            )
        )
    )

stream = robot.create_command_stream()
for q in targets:  # your list of right-arm targets, one every 0.1 s
    stream.send_command(right_arm_target(q))
    time.sleep(0.1)
```

When the command has finished, the stream is closed. A further `stream.send_command()` raises `RuntimeError` with the message `This command stream is expired`.
To continue, create a new stream with `robot.create_command_stream()`.

The plot below sends a new `right_arm_2` target once per second on a stream, with a minimum time of 0.5 s per target.
Without a hold time the command finishes before the second target arrives, and the stream expires. With a hold time of 1.0 s the command is still active when the next target arrives.

Keep minimum time + hold time clearly longer than the longest gap between two messages on the stream.
Once the hold time has run out, the command is in its canceling time: a target that arrives then does not keep the command alive, and the stream expires.

<img :src="$withBase('/images/sdk/control_hold_time_and_minimum_time/02-hold-time-stream-gap.png')" alt="Two plots of the right_arm_2 target on a stream with one target per second: without a hold time the stream expires after the first target, with a 1 second hold time all targets are followed." class="center white-bg" style="width:600px">

#### Examples

- If the Control Hold Time is set to 1 second, and no new input is received within **1 second** after the robot reaches the last target, the control transitions to the finished state.
- If the stream sends a new command every **0.1 s**, a Control Hold Time of about **0.3 s** keeps the control active between updates and tolerates a late or lost message,
  while the robot stops shortly after the stream stops.
- Do not use a long hold time (for example, tens of seconds) to keep a stream alive. With velocity commands the robot would keep moving for that long if the stream stops.

---
## Cutoff Frequency

The robot software passes the target of the four commands in the table below through a first-order low-pass filter every 2 ms before it sends it to the motor drivers.
The cutoff frequency sets how fast this filter follows the planned trajectory.

- **Higher values:** the robot follows the trajectory more closely and with less delay, but steps in the target reach the joints less smoothed.
- **Lower values:** smoother motion, but the robot lags behind the trajectory. The lag is about 1 / (2π × cutoff frequency): 0.01 s at 15 Hz, 0.16 s at 1 Hz.
- **Very low values make commands last longer.** A joint position or Cartesian command ends only after the filter has settled, 5 / (2π × cutoff frequency) after the trajectory: 0.05 s at 15 Hz, 0.8 s at 1 Hz, 8 s at 0.1 Hz.

Each command type has its own parameter. All four have the default **15 Hz** and the range **1e-3 to 100 Hz**:

| Parameter | Used by |
| --- | --- |
| `joint_position_command.cutoff_frequency` | `JointPositionCommandBuilder` |
| `joint_group_position_command.cutoff_frequency` | `JointGroupPositionCommandBuilder` |
| `cartesian_command.cutoff_frequency` | `CartesianCommandBuilder` |
| `optimal_control_command.cutoff_frequency` | `OptimalControlCommandBuilder` |

Other commands (velocity, impedance, gravity compensation, jog, stop, real-time) have no cutoff frequency.
The robot reads these parameters when a command starts. A changed value applies to commands sent afterwards, not to a command or stream that is already running.

The plot below moves the torso and both arms with a minimum time of 2 s and a hold time of 0.5 s, and shows the `torso_2` target for three values of `joint_position_command.cutoff_frequency`.

<img :src="$withBase('/images/sdk/control_hold_time_and_minimum_time/03-cutoff-frequency.png')" alt="The torso_2 target angle over time for cutoff frequencies of 1, 15 and 50 hertz: the 1 hertz curve lags behind and has rounder corners." class="center white-bg" style="width:600px">

With 1 Hz the first move also ends about 0.75 s later, because the filter has to settle, so the second move starts later.

### Change the Cutoff Frequency for a Test

`set_parameter()` saves the new value in the parameter database of the robot PC (RPC) by default (`write_db=True`).
For a test, use `write_db=False` and restore the saved value afterwards:

```python
name = "joint_position_command.cutoff_frequency"

robot.set_parameter(name, "5", write_db=False)  # until reset_parameter() or a restart
# ... send your commands ...
robot.reset_parameter(name)                      # back to the saved value
```

To go back to the default 15 Hz after a saved change, call `robot.factory_reset_parameter(name)`.
See [Parameter Reference](./parameter.md#read-and-set-parameters) for all parameter calls.

::: warning CAUTION
A value set with `set_parameter()` and the default `write_db=True` stays after a restart and changes how the robot moves for every program that uses this command type.
Use `write_db=False` for tests, and check the value with `robot.get_parameter()` before you run other programs.
:::

---
## Canceling Time

Canceling time is how long a command takes to stop after it is canceled. During this time the command slows its own clock from full speed to zero, so the robot decelerates smoothly and stops **where it is**, not at the target. Then the command reports `Finished`.

Velocity commands for the mobile base (`SE2VelocityCommand` and `JointVelocityCommand`) are an exception.
During the canceling time the base keeps about its current velocity. Then the command ends and the target velocity drops to zero at once.

The optimal control command has no canceling time: it ends at once when canceled.

A command is canceled in these cases:

- You call `robot.cancel_control()`. It cancels all running commands.
- You call `cancel()` on the handler that `send_command()` returned, or on a stream.
- A command with a higher priority takes over the same joints. The new command waits until the old one has stopped.

A command with the same or a lower priority on the same joints is refused: it ends at once with finish code `Preempted`, and the running command continues. With robot software up to 0.11.0, SDK 0.10.2 shows this finish code as `Canceled`; see [Command finish codes](../../troubleshooting/fault-diagnosis.md#finish-codes).

| Parameter | Default | Range |
| --- | --- | --- |
| `jog_command.canceling_time` | 0.1 s | 1e-3 to 10 s |
| `<command>.canceling_time` for the joint position, joint group position, Cartesian, joint impedance, Cartesian impedance, joint velocity, SE2 velocity and stop commands | 0.1 s | 1e-3 to 1 s |

The full list is in [Parameter Reference](./parameter.md#8-motion-filtering--canceling). Like the cutoff frequency, the value is read when a command starts, and `set_parameter()` saves it by default.

The plot below moves `right_arm_2` by 20° with a minimum time of 4 s and calls `robot.cancel_control()` 1.5 s after the start (dashed line), with canceling times of 0.1 s and 1.0 s.

<img :src="$withBase('/images/sdk/control_hold_time_and_minimum_time/04-canceling-time.png')" alt="Two plots of the right_arm_2 angle around a cancel request: with 0.1 seconds the joint stops almost at once, with 1.0 second it slows down over one second." class="center white-bg" style="width:600px">

::: danger WARNING
Canceling a command is not an emergency stop. After a cancel the robot keeps moving for the canceling time: up to 1 s, or up to 10 s for a jog command.
A moving mobile base does not slow down during this time: it keeps about its velocity, and then its target velocity drops to zero at once.
To stop the robot at once, use the E-Stop button (see [E-Stop Basics](../../../getting-started/estop-basics.md)).
:::

---
## Time Scale

The time scale slows the clock of **all** commands on the robot, including commands from other programs and ROS 2.
With a time scale of 0.5, a position move takes twice its planned time, and hold times and filter settling are stretched by the same factor.
Velocity commands for the mobile base (SE2 and joint velocity) keep their commanded speed; only their acceleration and hold time are stretched.

- Set it with `robot.set_time_scale(value)` (0.0 to 1.0) or with **Time Scale** in the [Send Position](../../../software/web-ui.md#send-position) card of the Web UI.
- It stays set until you change it or the robot software restarts. If motions are slower than expected, check `robot.get_time_scale()` and set it back to 1.0.

::: warning CAUTION
At a time scale of 0.0, position moves pause where they are, but a moving mobile base keeps its velocity until you cancel the command (`robot.cancel_control()`) or press the E-Stop.
:::

---
## Try It in the Tutorial Notebook

The SDK notebook <a href="https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/python-tutorial.ipynb" target="_blank" rel="noopener noreferrer">python-tutorial.ipynb</a> (rby1-sdk v0.10.2) has the experiments on this page: Example 4 (cutoff frequency), Example 5 (minimum time) and Example 10 (canceling time).
Run it against the [simulator](../../../simulators/index.md) first.

::: warning CAUTION
Before you run the notebook on a robot, note what it changes:

- It enables the Control Manager in Unlimit mode (`unlimited_mode_enabled=True`). See [Unlimit Mode](../../../precautions/control_and_system.md#unlimit-mode) for how to go back to the standard mode.
- Examples 4 and 5 save `joint_position_command.cutoff_frequency` permanently: Example 4 leaves it at 50 Hz, Example 5 at 5 Hz. Afterwards, call `robot.factory_reset_parameter("joint_position_command.cutoff_frequency")`.
- Example 4 records state index 4 as `torso_2`. This is true only on Model A; on Model M index 4 is `torso_0`.

Example 10 restores its canceling time at the end.
:::

---

Verified against: robot software `core/control/impl/joint_position_control.h` (trapezoidal trajectory, low-pass filter, settling time, canceling ramp, end of command), `core/control/impl/joint_velocity_control.h`, `core/control/impl/mobility_se2_velocity_control.h`, `core/control/impl/cartesian_control.h`, `core/control/impl/jog.h` (jog canceling), `core/service/srv_optimal_control_command.cpp`, `core/service/srv_robot_command_builder.cpp` (joint velocity command only for the mobile base), `core/control/control_manager.cpp` (time scale, cancel, priority), `core/service/srv_command_base.h` and `core/service/srv_joint_position_command.h` (hold time per message, minimum time default), `core/service/service.cpp` (stream, cancel, parameters read per command), `core/robots/rby1a/parameters.h` (same in rby1m, rby1ub), `core/robots/rby1a/robot_command_builder.h`, `core/base/parameters.h`; rby1-sdk v0.10.2 `include/rby1-sdk/math/trapezoidal_motion_generator.h`, `include/rby1-sdk/model.h` (2 ms cycle), `src/robot.cpp` (stream expiry), `python/robot.cpp`, `python/robot_command_builder.cpp`, `protos/rb/api/robot_command.proto` (`Status`, `FinishCode`), `python/robot_command_feedback.cpp` (Python names), `python-tutorial.ipynb` (Examples 4, 5, 10). Plots recorded in the MuJoCo simulator (Model A, image `rby1-sim:0.10.6-a_v1.2`, the newest simulator image), not on a robot.
