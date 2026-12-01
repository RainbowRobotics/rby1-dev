# Robot Main Program

The robot main program is the robot software on the robot PC (RPC). It does the job of the control box of a collaborative robot arm: it takes high-level commands from your program, computes the control every 2 ms and drives the motors.

::: info Applies to
Model A, Model M and Model UB with robot software 0.11.x and rby1-sdk 0.10.2. Where older robot software behaves differently, the text says so.
:::

<!-- (Robot PC System Overview) -->

::: info Note
The diagram below provides an overview of the **Robot Main Program**, which is the core software system on the robot PC (RPC) responsible for processing commands and controlling the robot's behavior.
:::

<img :src="$withBase('/images/software/robot_main_program/inside-rpc.png')" alt="The robot PC software in three parts: Hardware, Control Manager running at 500 Hz, and the gRPC Service that turns robot commands into controls." class="center white-bg" style="width:600px">

---
### Hardware

- **Hardware Management**: Manages all hardware components, including motor drivers, sensors, and power systems.

- **Robot State Construction**: Processes data from these components to construct the robot state.

- **Control Output**: Transmits control outputs from the controller to the hardware (motor drivers).

<img :src="$withBase('/images/software/robot_main_program/inside-rpc-hardware.png')" alt="The Hardware part: power management, hardware connection management and the hardware abstraction layer for the real robot or the simulator." class="center white-bg" style="width:400px">

---
### Control Manager

::: info Note
For the controllers and the commands that use them, see [Controllers](../sdk/controllers/index.md).
:::

- **Control Management**: Runs the commands (controls) you send. Several commands run at the same time when they use different joints,
  for example one command for the right arm and one for the head.
- **Priority**: Every command has a priority (an integer; default `1`, set with `send_command(builder, priority)` or `create_command_stream(priority)`).
  When a new command uses a joint that a running command already uses:
  - if the new priority is **higher**, the new command takes over and the running command ends;
  - if the new priority is **the same or lower**, the new command is refused and ends.

  In both cases the SDK shows the finish code `Canceled` (robot software up to 0.11.0), not `Preempted`.
  See [Command finish codes](../sdk/troubleshooting/fault-diagnosis.md#finish-codes).

  A refused command is not queued. Two commands with the default priority on the same joints therefore do not run one after the other:
  the second one is refused at once. To replace a running command, cancel it first with `cancel_control()`, wait until it has finished,
  or send the new command with a higher priority.
  The same rule applies to commands that are still waiting to start: of two waiting commands on the same joints, the one with the higher priority is kept;
  at the same priority, the one that arrived first is kept.
- **Robot State Utilization**: Takes the robot state from the hardware to produce the appropriate control output.

<img :src="$withBase('/images/software/robot_main_program/inside-rpc-controller.png')" alt="The Control Manager: it runs the controls at 500 Hz on the robot state and checks the state for faults." class="center white-bg" style="width:400px">

### Control Manager States

| State | How it is entered | Running commands | How to leave it |
| --- | --- | --- | --- |
| **Idle** | After boot, after `disable_control_manager()` or after a fault reset | None. No control output is transmitted. | `enable_control_manager()` |
| **Enabled** | `enable_control_manager()` succeeded | Commands run. If no command runs, the joints hold their position (position lock). Only joints whose servos are on are controlled. | `disable_control_manager()` (refused while a command runs; cancel it first with `cancel_control()`) |
| **Minor Fault** | A command or the hardware readiness failed, for example one command took 1.8 ms or more to compute in a 2 ms cycle, or the soft stop sequence started (only when [`soft_stop_enabled`](../sdk/controllers/generated/parameter.md#soft_stop_enabled) is `1`) | All commands are canceled and each joint target is reset to its current position. The Control Manager does not turn the power off. | `reset_fault_control_manager()` → `Idle`, then `enable_control_manager()` |
| **Major Fault** | A motor, power or state error, for example a motor driver error, a torso or arm joint more than 0.2 rad away from its target, or no robot state for 200 ms | All commands are canceled and the robot software turns off the 48 V power and the rails that match [`major_fault_power_off_target`](../sdk/controllers/generated/parameter.md#major_fault_power_off_target) (default: all rails). | Wait until the fault reaction ends, `reset_fault_control_manager()`, power and servos on, then `enable_control_manager()` |

The causes of each fault, the log messages and the full recovery steps are in [Fault Diagnosis](../sdk/troubleshooting/fault-diagnosis.md#causes-of-a-majorfault).

::: warning CAUTION
Enabling the Control Manager makes the motors hold the joints. Keep the E-Stop within reach when you enable it or recover from a fault.
:::

### Control States
- **Idle**: No control process is occurring.
- **Executing**: A control process is currently running.
- **Switching**: At least one accepted command is waiting to start.
  After a command is accepted, the control state is `Switching` until the command starts in the next control cycle.
  If the new command has a higher priority than a running command on the same joints, the control state stays `Switching` until that running command has stopped.
  The control state is `Switching` whenever a command waits, even while other commands run.

### From command to motor

This is what happens to a joint position command (`JointPositionCommandBuilder`) between your program and the motor.
All steps run in the Control Manager loop every 2 ms (500 Hz), however often your program sends commands.

```mermaid
flowchart LR
    cmd["Joint position command<br/>target, minimum time,<br/>velocity and acceleration limits"]
    traj["Trapezoidal<br/>velocity profile"]
    lpf["Low-pass filter<br/>cutoff_frequency"]
    ff["Add gravity torque<br/>at the target position<br/>(and friction, if enabled)"]
    drv["Motor driver over CAN<br/>position in encoder pulses,<br/>feedforward current,<br/>feedback gain 0 to 10"]
    cmd --> traj --> lpf --> ff --> drv
```

1. **Trajectory.** The command computes a point on a trapezoidal velocity profile from the current target to your target.
   The profile stays within the velocity and acceleration limits and takes at least the minimum time.
   If you set no limits, the command uses the joint limits of the robot model multiplied by
   [`default.velocity_limit_scaling`](../sdk/controllers/generated/parameter.md#defaultvelocity_limit_scaling) and
   [`default.acceleration_limit_scaling`](../sdk/controllers/generated/parameter.md#defaultacceleration_limit_scaling).
2. **Low-pass filter.** A first-order low-pass filter smooths the profile.
   Its cutoff frequency is the parameter `joint_position_command.cutoff_frequency` (default 15 Hz).
   A high value follows the profile closely; a low value gives a softer motion that lags behind the profile.
   After the profile, the command waits for the filter to settle: about 5 / (2π × cutoff frequency), which is 0.05 s at 15 Hz and 0.8 s at 1 Hz.
   Then come the control hold time and the canceling ramp (0.1 s by default), and only then does the command finish.
   See [Cutoff Frequency](../sdk/controllers/generated/control_hold_time_and_minimum_time.md#cutoff-frequency) and
   [Canceling Time](../sdk/controllers/generated/control_hold_time_and_minimum_time.md#canceling-time) in Motion Timing and Filtering.
3. **Feedforward torque.** The Control Manager adds the gravity torque of the robot model to every controlled joint except the wheels.
   It computes this torque at the **target** positions, not at the measured positions.
   It adds it for every command, and also while no command runs and the joints hold their position.
   If [`friction_compensation_enabled`](../sdk/controllers/generated/parameter.md#friction_compensation_enabled) is `1`,
   it also adds a friction torque computed from the measured joint velocity.
4. **Motor driver.** The robot software sends each motor driver, over CAN, the target position converted to encoder pulses,
   the feedforward torque converted to a motor current, and a feedback gain level from 0 to 10 for the position loop of the driver.
   Position-based commands (joint position, Cartesian, optimal control, jog) send level 10.
   Impedance commands send level 0 and act through the feedforward torque; gravity compensation lowers it to 0, so that you can move the joints by hand.

The other commands replace steps 1 and 2 with their own computation, for example an impedance or Cartesian controller.
In [real-time control](../sdk/controllers/execution-modes.md), your callback sets the target, the feedback gain and a feedforward torque for every joint;
the Control Manager still adds the gravity torque on top.

The torso, the arms and, on Model A v1.2 and Model M v1.2 and v1.3, the head follow these steps.
The wheels receive velocity targets. Heads with Dynamixel actuators (Model A and Model M v1.0 and v1.1, and Model UB) receive position targets only.

### LED States (LED Strip State)

The LED strip on the front of the robot shows the power and Control Manager state:
white in `Idle` (blinking until all power rails are on), blue in `Enabled`, green while a command runs or waits to start,
blinking red in `Minor Fault` and solid red in `Major Fault`.
An SDK LED command (example `12_led`) overrides these colors while it runs.

<div class="media-grid" style="--cols:4">

<div>

<img :src="$withBase('/images/software/robot_main_program/led_white.jpg')" alt="The LED strip on the front of the torso lit white: power is on and the Control Manager is Idle." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/software/robot_main_program/led_blue.jpg')" alt="The LED strip on the front of the torso lit blue: the Control Manager is Enabled." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/software/robot_main_program/led_green.jpg')" alt="The LED strip on the front of the torso lit green: a command runs or waits to start." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/software/robot_main_program/led_red.jpg')" alt="The LED strip on the front of the torso lit red: the Control Manager is in a fault state." class="white-bg">

</div>

</div>

For the LED color of each state and what to do after a fault, see [Fault Diagnosis](../sdk/troubleshooting/fault-diagnosis.md#control-manager-states).

---
### Service

<img :src="$withBase('/images/software/robot_main_program/inside-rpc-service.png')" alt="The Service part: the gRPC server builds controls from robot commands and returns command feedback." class="center white-bg" style="width:600px">

- The **gRPC** server (port 50051) accepts requests from clients, processes them, and returns appropriate responses.

- For available services and RPC methods, see the [Protobuf API Reference](../sdk/protos/index.md), for example the
  [RobotCommandService](../sdk/protos/generated/robot_command_service/robotcommandservice.md) and the
  [ControlManagerService](../sdk/protos/generated/control_manager_service/controlmanagerservice.md).

---
### Boot sequence

When you turn on the RPC, the robot software starts in this order:

1. **Operating system.** A start-up script sets up real-time scheduling and applies the network configuration.
2. **Parameters.** The robot software reads the stored parameters.
   Each robot software build is made for one model (A, M or UB); it does not detect the model at boot.
   If the stored [`robot_model_name`](../sdk/controllers/generated/parameter.md#robot_model_name) is a different model, it resets **all** parameters to their defaults.
3. **Robot model.** It loads the robot model (URDF) for kinematics and dynamics, selected by [`model_name`](../sdk/controllers/generated/parameter.md#model_name).
4. **Hardware and Control Manager.** It starts the communication with the motor drivers and the other devices, and the Control Manager in `Idle`.
5. **Status display and network.** It starts the front LED and the backpack display, checks the Wi‑Fi configuration and prepares the hotspot.
6. **Power at boot.** From robot software 0.11.0, it turns on the power rails in [`boot.power_on_target`](../sdk/controllers/generated/parameter.md#bootpower_on_target) (default: none) in the background. This turns on power only; the servos stay off.
7. **gRPC server.** It starts the gRPC server on port 50051. From now on the SDK, the ROS 2 driver and the RPC tools can connect.
8. **Web UI.** The Web UI starts after the robot software (port 5173, back end on port 8000). See [Web UI](web-ui.md).

The robot does not move during the boot. To move it, turn on the power and the servos and enable the Control Manager
(see [SDK Basics](sdk-basics.md)).

In the [simulator](../simulators/index.md), the same robot software runs with simulated hardware. It shows a window instead of the backpack display and does not set up the Wi‑Fi.

---

Verified against: robot core 670f086 `core/control/control_manager.h` (states and their effect), `core/control/control_manager.cpp`
(`SetControl`: joint-mask overlap and priority check, waiting commands ordered by priority; `Enable`, `Disable`, `ResetFault`; control loop: 90 % execution-time limit, gravity torque at the target position, friction compensation, MinorFault and MajorFault checks, tracking-error check over torso and arm joints only; `GetControlState`: control states),
`core/control/impl/joint_position_control.h` (trapezoidal profile, first-order low-pass filter, settling time, then hold time and canceling ramp before the end, feedback gain), `core/service/srv_joint_position_command.h` (control hold time passed to the control), feedback gains of the other controls in `core/control/impl/`,
`core/robots/rby1a/robot_command_builder.h` (default velocity and acceleration limits), `core/robots/rby1a/robot_hardware.cpp` (motor references per joint group, soft stop),
`core/hardware/driver/rbmotor.cpp` (encoder pulses, current, feedback gain 0 to 10), `core/robots/rby1a/parameters.h` (defaults),
`core/modules/default_led.cpp`, `core/hardware/led_control_mamager.cpp` (LED colors and override), `core/main.cpp`, `core/robots/rby1a/robot_app.cpp` (`Initialize`), `core/robots/robot_app_base.cpp` (`Run`, `PowerOnAtBoot`),
the start-up script and web container definition (`rby1-web`); tags v0.10.7 and v0.11.0 (power at boot added in 0.11.0, start-up script order unchanged); rby1-sdk v0.10.2 `include/rby1-sdk/robot.h`
(`SendCommand(..., int priority = 1)`, `CreateCommandStream(int priority = 1)`, `EnableControlManager`, `ResetFaultControlManager`, `CancelControl`), `python/robot.cpp` (`set_led_color`).
Role of the RPC and the signal path: RBY1_RPC training deck (260720) slides 4, 10 and 14, checked against the code above. What starts the start-up script at boot was not checked.
