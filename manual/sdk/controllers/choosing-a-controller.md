# Choosing a Controller

Each controller of the robot software has a command builder in the SDK. This page shows which builder each part of the robot accepts,
what each builder is for, its main settings and when the command ends.

::: info Applies to
Model A, Model M and Model UB with rby1-sdk 0.10.2 and robot software 0.11.x.
Names are the Python names; the C++ builders have the same class names and CamelCase methods (`SetPosition`, `SetControlHoldTime`).
:::

How builders nest into one command is explained in [Command and Control Architecture](./generated/command_and_control_architecture.md).
How to send a command once, as a stream or in real time is explained in [Send Once, Stream and Real-Time Control](./execution-modes.md).

## Controllers at a glance

**Body** means the builder is passed to `set_body_command()` and controls the torso and both arms together
(20 joints; 16 on Model UB). **Torso** and **Arm** mean the builder is passed to `set_torso_command()`,
`set_right_arm_command()` or `set_left_arm_command()` of `BodyComponentBasedCommandBuilder`.
An empty cell means the robot software does not accept the builder there.

| Builder | Family | Mobility | Body | Torso | Arm | Head |
| --- | --- | :-: | :-: | :-: | :-: | :-: |
| [`JointPositionCommandBuilder`](#jointpositioncommandbuilder) | Joint space | | ✓ | ✓ | ✓ | ✓ |
| [`JointGroupPositionCommandBuilder`](#jointgrouppositioncommandbuilder) | Joint space | | | ✓ | | |
| [`JointImpedanceControlCommandBuilder`](#jointimpedancecontrolcommandbuilder) | Joint space | | ✓ | ✓ | ✓ | |
| [`JointVelocityCommandBuilder`](#jointvelocitycommandbuilder) | Joint space (wheels) | ✓ | | | | |
| [`SE2VelocityCommandBuilder`](#se2velocitycommandbuilder) | Base velocity | ✓ | | | | |
| [`CartesianCommandBuilder`](#cartesiancommandbuilder) | Cartesian space | | ✓ | ✓ | ✓ | |
| [`ImpedanceControlCommandBuilder`](#impedancecontrolcommandbuilder) | Cartesian space | | | ✓ | ✓ | |
| [`CartesianImpedanceControlCommandBuilder`](#cartesianimpedancecontrolcommandbuilder) | Cartesian space | | ✓ | ✓ | ✓ | |
| [`OptimalControlCommandBuilder`](#optimalcontrolcommandbuilder) | Cartesian space | | ✓ | ✓ | | |
| [`GravityCompensationCommandBuilder`](#gravitycompensationcommandbuilder) | Utility | | ✓ | ✓ | ✓ | |

Two commands cover the whole robot instead of one component. They go into `WholeBodyCommandBuilder`:

- [`StopCommandBuilder`](#stopcommandbuilder) stops all joints.
- Real-time control runs your own controller on all joints. It has no builder in Python: `robot.control()` sends it for you
  (see [Real-time control](./execution-modes.md#real-time-control)).

Model UB has no mobile base, so it accepts no mobility command.

Pick a builder by what you know about the motion:

| You want to | Use |
| --- | --- |
| Move joints to known angles | `JointPositionCommandBuilder` |
| Move only some torso joints, chosen by name | `JointGroupPositionCommandBuilder` |
| Move joints to angles but yield to contact | `JointImpedanceControlCommandBuilder` |
| Move a hand or the torso top to a pose | `CartesianCommandBuilder` |
| Hold a link at a pose like a spring | `ImpedanceControlCommandBuilder` |
| Move a link to a pose and yield to contact, with joint stiffness and torque limits | `CartesianImpedanceControlCommandBuilder` |
| Combine several link poses, the center of mass and joint targets with weights | `OptimalControlCommandBuilder` |
| Drive the mobile base by speed | `SE2VelocityCommandBuilder` (or `JointVelocityCommandBuilder` per wheel) |
| Move the arms or the torso by hand | `GravityCompensationCommandBuilder` |
| Stop everything | `robot.cancel_control()` or `StopCommandBuilder` |
| Run your own controller every 2 ms | Real-time control with `robot.control()` |

## Common settings

- **Control hold time** is set in the command header, not on the controller:
  `.set_command_header(rby.CommandHeaderBuilder().set_control_hold_time(seconds))`. Without a header it is 0 s.
  For position commands it is the time the target is held after it is reached. For velocity, impedance and gravity compensation
  commands it decides how long the command runs (see each builder below and [Control Hold Time](./generated/control_hold_time_and_minimum_time.md#control-hold-time)).
- **Minimum time** (`set_minimum_time`, s) is the shortest time the motion to the target may take.
  The robot takes longer when the velocity or acceleration limits do not allow it.
- **Vector lengths** must equal the number of joints of the component: 7 for an arm, 6 for the torso (2 on Model UB),
  20 for the body (16 on Model UB), 2 for the head. Use `len(model.right_arm_idx)` and the other index lists of `robot.model()`.
  The robot refuses a command whose position or limit vector has another length.
- **Joint limits you leave out** use the robot defaults: the URDF limits scaled by
  [`default.velocity_limit_scaling`](./generated/parameter.md#defaultvelocity_limit_scaling) and
  [`default.acceleration_limit_scaling`](./generated/parameter.md#defaultacceleration_limit_scaling).
- **Setter order** does not matter. Each setter fills its own field of the command.
- **Leaf builders can be passed directly.** `set_right_arm_command(rby.JointPositionCommandBuilder()...)` works without wrapping
  the builder in `ArmCommandBuilder`; the SDK converts it.

All values are in SI units: rad, rad/s, rad/s², m, m/s, N·m. See [Units and Frames](../../software/units-and-frames.md).

## Code on this page

The snippets on this page are written for the [simulator](../../simulators/index.md) and run in order.
Run this setup block first. It connects, turns on power and servos, enables the Control Manager and defines `run()`,
which sends one command and waits for its end. [SDK Basics](../../software/sdk-basics.md) explains each step.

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


def run(component_command, priority=10):
    """Sends one component-based command, waits until it ends and returns True on success."""
    rc = rby.RobotCommandBuilder().set_command(component_command)
    feedback = robot.send_command(rc, priority).get()
    print(feedback.finish_code)
    return feedback.finish_code == rby.RobotCommandFeedback.FinishCode.Ok
```

On Model UB, skip the `JointGroupPositionCommandBuilder` and `SE2VelocityCommandBuilder` snippets. Model UB has other torso joint names,
so the robot refuses the joint group command, and it has no mobile base to drive.

::: warning CAUTION
On the robot, the snippets move the right arm, the torso and the mobile base.
Clear the reach of the robot, keep the E-Stop within reach, and try them in the [simulator](../../simulators/index.md) first.
:::

## Joint space

### JointPositionCommandBuilder

The most basic and most predictable controller. Use it for known poses, start poses, motion sequences,
and to get close to a target before you switch to a Cartesian controller.

| Setting | Meaning |
| --- | --- |
| `set_position(q)` | Target joint positions (rad) |
| `set_minimum_time(t)` | Minimum motion time (s) |
| `set_velocity_limit(v)`, `set_acceleration_limit(a)` | Per-joint limits (rad/s, rad/s²); optional |

The robot plans a trapezoidal velocity profile to the target and smooths it with a low-pass filter
([`joint_position_command.cutoff_frequency`](./generated/control_hold_time_and_minimum_time.md#cutoff-frequency)).
The command ends when the target is reached and the hold time has passed.

```python
right_arm = np.deg2rad([-45, -30, 0, -90, 0, 45, 0])  # len(model.right_arm_idx) == 7

run(rby.ComponentBasedCommandBuilder().set_body_command(
    rby.BodyComponentBasedCommandBuilder().set_right_arm_command(
        rby.JointPositionCommandBuilder()
        .set_position(right_arm)
        .set_minimum_time(3.0)                                 # s
        .set_velocity_limit(np.full(7, np.deg2rad(60)))        # rad/s
        .set_acceleration_limit(np.full(7, np.deg2rad(120)))   # rad/s²
    )
))
```

Examples: [23_zero_pose.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/23_zero_pose.py),
[24_demo_motion.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/24_demo_motion.py).

### JointGroupPositionCommandBuilder

Moves only the torso joints you name. The other torso joints are not part of the command, so another command can control them.
It is accepted **only as a torso command**.

| Setting | Meaning |
| --- | --- |
| `set_joint_names(names)` | Torso joints to move, for example `["torso_1", "torso_2", "torso_3"]`; no duplicates |
| `set_position(q)` | Targets in the same order and with the same length as the names (rad) |
| `set_minimum_time(t)`, `set_velocity_limit(v)`, `set_acceleration_limit(a)` | As for `JointPositionCommandBuilder` |

The torso joints of Model UB are `torso_hp` and `torso_5`; the names below are for Model A and Model M.

```python
run(rby.ComponentBasedCommandBuilder().set_body_command(
    rby.BodyComponentBasedCommandBuilder().set_torso_command(
        rby.JointGroupPositionCommandBuilder()
        .set_joint_names(["torso_1", "torso_2", "torso_3"])
        .set_position([0.3, -0.6, 0.3])  # rad, in the order of the names
        .set_minimum_time(3.0)
    )
))
```

Example: [30_joint_group_command.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/30_joint_group_command.py).

### JointImpedanceControlCommandBuilder

Moves joints to target positions like a spring and damper in joint space, so the joints yield when they touch something.
Use it for contact tasks, and to reduce bouncing and oscillation at contact.

| Setting | Meaning |
| --- | --- |
| `set_position(q)`, `set_minimum_time(t)` | Target (rad) and minimum time (s), as for joint position |
| `set_stiffness(k)` | Spring stiffness per joint (N·m/rad) |
| `set_damping_ratio(zeta)` | Damping ratio; 1.0 is critical damping |
| `set_torque_limit(tau_max)` | Largest torque per joint (N·m); limits the contact force |
| `set_velocity_limit(v)`, `set_acceleration_limit(a)` | Optional, as for joint position |

The command ends when the target trajectory is complete and the hold time has passed.

```python
run(rby.ComponentBasedCommandBuilder().set_body_command(
    rby.BodyComponentBasedCommandBuilder().set_right_arm_command(
        rby.JointImpedanceControlCommandBuilder()
        .set_command_header(rby.CommandHeaderBuilder().set_control_hold_time(2.0))
        .set_position(np.deg2rad([-30, -20, 0, -80, 0, 30, 0]))
        .set_minimum_time(3.0)
        .set_stiffness(np.full(7, 100.0))     # N·m/rad
        .set_damping_ratio(1.0)
        .set_torque_limit(np.full(7, 10.0))   # N·m
    )
))
```

Examples: [29_joint_impedance_control.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/29_joint_impedance_control.py),
[25_wiggle_motion.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/25_wiggle_motion.py).

### JointVelocityCommandBuilder

Drives each wheel at a joint velocity. It is accepted only as a mobility command.
Use `SE2VelocityCommandBuilder` unless you need to command the wheels one by one.

| Setting | Meaning |
| --- | --- |
| `set_velocity(qdot)` | Wheel velocities (rad/s): 2 on Model A, 4 on Model M |
| `set_acceleration_limit(a)` | Wheel accelerations (rad/s²) |
| `set_minimum_time(t)` | Minimum time to reach the velocity (s) |

### SE2VelocityCommandBuilder

Drives the mobile base by a planar velocity: forward (x), to the left (y) and turning about the vertical axis (z).
It is accepted only as a mobility command.

| Setting | Meaning |
| --- | --- |
| `set_velocity(linear, angular)` | `linear = [vx, vy]` in m/s, `angular = wz` in rad/s |
| `set_acceleration_limit(linear, angular)` | `[ax, ay]` in m/s² and the angular acceleration in rad/s²; without it the robot uses [`default.se2_velocity_command.acceleration_limit`](./generated/parameter.md#defaultse2_velocity_commandacceleration_limit) |
| `set_minimum_time(t)` | Minimum time to reach the velocity (s) |

The base reaches the velocity, keeps it for the control hold time, then slows down to a stop and the command ends.
Model A has a differential drive and cannot move sideways: it ignores `vy`. Model M has mecanum wheels and also moves sideways.

::: danger WARNING
A velocity command moves the whole robot. The base keeps moving for the full control hold time, even if your program stops.
The wheels have no brake, and the robot does not detect people or obstacles.
Keep the hold time short (a few times your update period when you stream), keep the speed low,
clear the path, and keep the E-Stop or the Remote E-Stop within reach. See [Mobile Base](../../precautions/general.md#mobile-base).
:::

```python
run(rby.ComponentBasedCommandBuilder().set_mobility_command(
    rby.SE2VelocityCommandBuilder()
    .set_command_header(rby.CommandHeaderBuilder().set_control_hold_time(1.0))
    .set_velocity([0.1, 0.0], 0.0)                 # linear [vx, vy] in m/s, angular wz in rad/s
    .set_acceleration_limit([0.5, 0.5], 0.5)       # linear in m/s², angular in rad/s²
    .set_minimum_time(1.0)
))
```

This drives forward at 0.1 m/s for about 2 s (1 s to speed up, 1 s hold), then stops.

Example: [37_mobile_test.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/37_mobile_test.py).

## Cartesian space

These builders take target poses of links. A pose `T` is a 4×4 homogeneous transform of `link_name` in the frame of
`ref_link_name`, in meters. [Units and Frames](../../software/units-and-frames.md#link-names) lists the link names.

All builders in this section check for singular postures in every cycle. If the arm comes close to a singular posture
(the manipulability value passes [`manipulability_threshold`](./generated/parameter.md#manipulability_threshold)),
the command fails and the Control Manager goes to `MinorFault`. Keep the targets away from a fully stretched arm
and other singular postures.

### CartesianCommandBuilder

Moves links to target poses. The robot software solves for the joint motion (optimal control and inverse kinematics) in every cycle.

| Setting | Meaning |
| --- | --- |
| `add_target(ref_link_name, link_name, T, linear_velocity_limit, angular_velocity_limit, acceleration_limit_scaling)` | One target per link. All six arguments are required: m/s, rad/s, and a factor on the robot's acceleration limits |
| `add_joint_position_target(joint_name, target_position, velocity_limit=None, acceleration_limit=None)` | Optional posture hint for one joint (rad) |
| `set_stop_position_tracking_error(m)`, `set_stop_orientation_tracking_error(rad)`, `set_stop_joint_position_tracking_error(rad)` | When the errors are this small, the target counts as reached; defaults from the `default.cartesian_command.*` parameters |
| `set_minimum_time(t)` | Minimum motion time (s) |

The command ends when the motion is complete or the tracking errors are below the stop thresholds,
after a short settling time and the hold time.

```python
c, s = np.cos(-np.pi / 4), np.sin(-np.pi / 4)
T_right = np.eye(4)                                   # pose of ee_right in the link_torso_5 frame
T_right[:3, :3] = [[c, 0, s], [0, 1, 0], [-s, 0, c]]  # -45° about y
T_right[:3, 3] = [0.4, -0.4, 0.0]                     # m

run(rby.ComponentBasedCommandBuilder().set_body_command(
    rby.BodyComponentBasedCommandBuilder().set_right_arm_command(
        rby.CartesianCommandBuilder()
        .add_target("link_torso_5", "ee_right", T_right,
                    0.3,   # linear velocity limit, m/s
                    1.0,   # angular velocity limit, rad/s
                    0.5)   # acceleration limit scaling
        .set_minimum_time(3.0)
    )
))
```

Examples: [24_demo_motion.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/24_demo_motion.py),
[28_cartesian_impedance_control.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/28_cartesian_impedance_control.py) (first part),
[33_cartesian_command_stream.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/33_cartesian_command_stream.py) (as a stream).

### ImpedanceControlCommandBuilder

Holds one link at a target pose like a spring and damper in Cartesian space. The robot computes a force and torque
from the pose error of the link and turns it into joint torques. Use it to hold a hand at a pose while it can be pushed away.

| Setting | Meaning |
| --- | --- |
| `set_reference_link_name(name)`, `set_link_name(name)` | Reference frame and controlled link |
| `set_transformation(T)` | Target pose of the link in the reference frame |
| `set_translation_weight([kx, ky, kz])` | Stiffness along x, y, z (N/m); 0 when not set |
| `set_rotation_weight([krx, kry, krz])` | Stiffness about x, y, z (N·m/rad); 0 when not set |
| `set_damping_ratio(zeta)` | Damping ratio; 1.0 when not set |

- It has no trajectory and no minimum time: the full spring force acts from the first control cycle.
  Send a target close to the current pose of the link, for example the pose that a Cartesian command has just reached.
- It runs **for the control hold time** and then ends. Without a hold time it ends at once.

```python
run(rby.ComponentBasedCommandBuilder().set_body_command(
    rby.BodyComponentBasedCommandBuilder().set_right_arm_command(
        rby.ImpedanceControlCommandBuilder()
        .set_command_header(rby.CommandHeaderBuilder().set_control_hold_time(10.0))  # runs for 10 s
        .set_reference_link_name("link_torso_5")
        .set_link_name("ee_right")
        .set_transformation(T_right)                 # the pose reached by the Cartesian command
        .set_translation_weight([1000, 1000, 1000])  # N/m
        .set_rotation_weight([50, 50, 50])           # N·m/rad
        .set_damping_ratio(0.85)
    )
))
```

Examples: [24_demo_motion.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/24_demo_motion.py),
[28_cartesian_impedance_control.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/28_cartesian_impedance_control.py).
Despite its file name, example 28 uses `ImpedanceControlCommandBuilder`.

### CartesianImpedanceControlCommandBuilder

Takes Cartesian targets but controls the joints with joint impedance, in two stages:

1. Optimal control (inverse kinematics) finds joint targets that best reach the Cartesian targets.
2. Joint impedance tracks those joint targets with your stiffness, damping and torque limits.

Use it when a link must move to a pose and still yield to contact, with a limit on the joint torques.

| Setting | Used in | Meaning |
| --- | --- | --- |
| `add_target(ref_link_name, link_name, T, linear_velocity_limit=None, angular_velocity_limit=None, linear_acceleration_limit=None, angular_acceleration_limit=None)` | Stage 1 | One target per link. The limits (m/s, rad/s, m/s², rad/s²) shape how fast the solver moves the target; they are not hardware limits. Without them the robot uses 0.1 m/s and 0.1 rad/s, and the [`default.linear_acceleration_limit`](./generated/parameter.md#defaultlinear_acceleration_limit) and [`default.angular_acceleration_limit`](./generated/parameter.md#defaultangular_acceleration_limit) parameters |
| `add_joint_position_target(joint_name, target_position, velocity_limit=None, acceleration_limit=None)` | Stage 1 | Optional posture hint (rad) |
| `add_joint_limit(joint_name, lower, upper)` | Stage 1 | Narrower range for one joint (rad) |
| `set_nullspace_joint_target(target_position, weight, k_p=0.2, k_d=0.2, cost_weight=1e-3)` | Stage 1 | Preferred posture for all joints of the component |
| `set_reset_reference(True)` | Stage 1 | When this target arrives, restart the solver from the measured joint positions and velocities instead of from its last output (default `False`). Useful when you stream targets after the arm was moved by another command |
| `set_joint_stiffness(k)` | Stage 2 | Joint stiffness (N·m/rad) |
| `set_joint_damping_ratio(zeta)` | Stage 2 | Damping ratio |
| `set_joint_torque_limit(tau_max)` | Stage 2 | Largest torque per joint (N·m) |
| `set_minimum_time(t)`, `set_stop_*_tracking_error(...)` | Both | As for `CartesianCommandBuilder`; stop defaults from the `default.cartesian_impedance_control_command.*` parameters |

```python
T_goal = T_right.copy()
T_goal[2, 3] += 0.1  # 10 cm higher

run(rby.ComponentBasedCommandBuilder().set_body_command(
    rby.BodyComponentBasedCommandBuilder().set_right_arm_command(
        rby.CartesianImpedanceControlCommandBuilder()
        .set_command_header(rby.CommandHeaderBuilder().set_control_hold_time(2.0))
        .add_target("link_torso_5", "ee_right", T_goal,
                    linear_velocity_limit=0.2,        # m/s
                    angular_velocity_limit=0.5,       # rad/s
                    linear_acceleration_limit=1.0,    # m/s²
                    angular_acceleration_limit=2.0)   # rad/s²
        .set_joint_stiffness(np.full(7, 100.0))       # N·m/rad
        .set_joint_damping_ratio(1.0)
        .set_joint_torque_limit(np.full(7, 20.0))     # N·m
        .set_minimum_time(2.0)
    )
))
```

rby1-sdk 0.10.2 has no example program for this builder.

### OptimalControlCommandBuilder

Solves one weighted problem for several goals at once: link poses, the center of mass and joint positions.
It is accepted as a body or torso command. Use it for whole-upper-body postures where the goals compete.

| Setting | Meaning |
| --- | --- |
| `add_cartesian_target(ref_link_name, link_name, T, translation_weight, rotation_weight)` | A link pose goal and its weights |
| `set_center_of_mass_target(ref_link_name, pose, weight)` | A center-of-mass goal |
| `add_joint_position_target(joint_name, target_position, weight)` | A joint goal and its weight |
| `set_velocity_limit_scaling(s)`, `set_acceleration_limit_scaling(s)`, `set_error_scaling(s)` | Speed and error scaling |
| `set_stop_cost(c)`, `set_min_delta_cost(d)`, `set_patience(n)` | When the command counts as converged |

The cost function and the convergence rules are in [Optimal control](./generated/command_and_control_architecture.md#optimal-control).
Example: [24_demo_motion.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/24_demo_motion.py) (weights and limits that work on the robot).

## Utility

### GravityCompensationCommandBuilder

Lets you move the arms or the torso by hand. The joints stop holding their position, and the robot applies only the torque
that its model needs to carry the links against gravity.

| Setting | Meaning |
| --- | --- |
| `set_on(True)` | Switch gravity compensation on |
| Control hold time | How long the joints stay free. When it ends, the joints hold their position again and the command ends |

::: warning CAUTION
The robot carries the links with the gravity torque of its model. A payload or a tool that the model does not include
makes the joint sink when it is free. Hold the arm when the command starts, and take the load off before you use it.
:::

```python
run(rby.ComponentBasedCommandBuilder().set_body_command(
    rby.BodyComponentBasedCommandBuilder().set_right_arm_command(
        rby.GravityCompensationCommandBuilder()
        .set_command_header(rby.CommandHeaderBuilder().set_control_hold_time(5.0))  # free for 5 s
        .set_on(True)
    )
))
```

### StopCommandBuilder

Brings all joints to a stop and holds them. It goes into `WholeBodyCommandBuilder` and covers every joint of the robot. A command on joints that a running command uses starts only if its priority is
**higher** than the running command's; otherwise the robot refuses it (see [Control Manager](../../software/robot_main_program.md#control-manager)).
Send the stop command with a priority above all commands you run, or call `robot.cancel_control()`, which cancels every running command.

```python
robot.cancel_control()  # cancels every running command

stop = rby.RobotCommandBuilder().set_command(
    rby.WholeBodyCommandBuilder().set_command(rby.StopCommandBuilder())
)
robot.send_command(stop, 100).get()  # priority above the running commands
```

Canceled commands slow down over their canceling time ([Canceling Time](./generated/control_hold_time_and_minimum_time.md#canceling-time)).
To stop the robot in an emergency, use the E-Stop, not a command.

Examples: [26_cancel_control.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/26_cancel_control.py) (`cancel_control()` during a motion),
[27_collisions.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/27_collisions.py) (`cancel_control()` on a near collision).

## API reference

- [Robot command builders (Python)](../python/builders/index.md), for example
  [`JointPositionCommandBuilder`](../python/generated/rby1_sdk.JointPositionCommandBuilder.md),
  [`CartesianImpedanceControlCommandBuilder`](../python/generated/rby1_sdk.CartesianImpedanceControlCommandBuilder.md) and
  [`CommandHeaderBuilder`](../python/generated/rby1_sdk.CommandHeaderBuilder.md).
- [Command builders (C++)](../cpp/builders/index.md).
- All examples: [Examples](../../examples/ex.md).

---

Verified against: rby1-sdk v0.10.2 `python/robot_command_builder.cpp` (classes, setters, argument names and defaults, the `set_command`
overloads of `ArmCommandBuilder`, `TorsoCommandBuilder`, `BodyCommandBuilder`, `MobilityCommandBuilder`, `HeadCommandBuilder` and
`WholeBodyCommandBuilder`, implicit conversions), `src/robot_command_builder.cpp` (independent setters), `protos/rb/api/arm_command.proto`,
`torso_command.proto`, `body_command.proto`, `head_command.proto`, `mobility_command.proto`, `whole_body_command.proto`,
`command_header.proto`, `include/rby1-sdk/model.h` (joint counts, Model UB has no mobility joints, `torso_hp`),
`include/rby1-sdk/dynamics/robot.h` (differential drive ignores `vy`), `python/robot.cpp` (`cancel_control`),
`examples/python/23_zero_pose.py`, `24_demo_motion.py`, `25_wiggle_motion.py`, `26_cancel_control.py`, `27_collisions.py`, `28_cartesian_impedance_control.py`,
`29_joint_impedance_control.py`, `30_joint_group_command.py`, `33_cartesian_command_stream.py`, `37_mobile_test.py`;
robot core 0.11.x (dev 670f086) `core/service/srv_robot_command_builder.cpp` (defaults, joint group indices, unknown joint name refused, stop command),
`srv_command_base.h` (hold time 0 without a header), `srv_joint_position_command.h` (vector length check),
`srv_impedance_control.cpp` (weights 0, damping ratio 1), `srv_cartesian_impedance_control_command.cpp` (default limits, `reset_reference`),
`srv_optimal_control_command.cpp` (singularity check),
`core/robots/rby1a/robot_command_builder.h` and `parameters.h` (default parameters; the same in `rby1m` and `rby1ub`),
`core/control/impl/joint_position_control.h`, `joint_impedance_control.h`, `mobility_se2_velocity_control.h`, `cartesian_control.h`,
`cartesian_impedance_control.h`, `impedance_control.h`, `gravity_compensation.h` (how each command ends; singularity check in the Cartesian controllers),
`core/control/control_manager.cpp` (priority rule, gravity torque, MinorFault on a failed state check).
All snippets ran in order against the MuJoCo simulator image `rby1-sim:0.10.6-m_v1.2` with rby1-sdk 0.10.2 (simulation only; not run on a robot).
Source deck: RBY1_SDK.pptx (training set 260720), slides 29-36.
