# Motor Driver

The parts of an RB-Y1 joint actuator, the ratings of each actuator size, and the protection that the motor drivers and the robot software apply to every joint.

::: info Applies to
Model A and Model M (actuator table); [Built-in Protection](#built-in-protection) also applies to Model UB. Robot software 0.11.x.
:::

## Actuator System Overview

Each torso and arm joint has its own actuator with a built-in motor driver. The drawing shows a typical actuator taken apart.

<img :src="$withBase('/images/hardware/motor_driver/01-actuator-parts.webp')" alt="Exploded view of an RB-Y1 joint actuator with its twelve parts numbered from the harmonic gear on the left to the driver board on the right." class="center white-bg" style="width:800px">

1. **Harmonic gear**: the strain wave gear that reduces the motor speed.
2. **Housing**
3. **BLDC motor stator**
4. **Rotor magnet**
5. **Motor cover**
6. **Brake**
7. **Encoder**: a single-turn absolute encoder.
8. **Solenoids**: two electromagnets for the brake.
9. **Encoder board**
10. **Controller frame**
11. **Gear for the multi-turn encoder**: lets the encoder count full turns.
12. **Driver board**: the motor driver. It talks to the robot PC (RPC) over CAN (see [Communication System Overview [CAN]](electrical_part.md#communication-system-overview-can)).

`right_arm_6`, `left_arm_6` and the wheels have no brake (see [Joints Without a Brake](../precautions/operation.md#joints-without-a-brake)).

---
## Actuator Detail Specifications

The actuators are named by their size (#32, #25, #17, #14, #14CP/C). The first row shows the SDK joints that use each size.

| Type | #32 | #25 | #17 | #14 | #14CP/C |
| --- | --- | --- | --- | --- | --- |
| SDK joints | `torso_0` – `torso_2` | `torso_3` – `torso_5` | `right_arm_0` – `right_arm_2`, `left_arm_0` – `left_arm_2` | `right_arm_3`, `left_arm_3` | `right_arm_4`, `right_arm_5`, `left_arm_4`, `left_arm_5` |
| Continuous Torque (Nm) | 250 | 125 | 65 | 35 | 14 |
| Repeated Peak Torque (Nm) | 433 | 204 | 70 | 36 | 36 |
| Momentary Peak Torque (Nm) | 841 | 369 | 143 | 70 | 70 |
| Gear Ratio | 101:1 | 101:1 | 101:1 | 101:1 | 100:1 |
| Output Speed (deg/s) | 120 | 180 | 180 | 180 | 360 |
| Motor Encoder Resolution (bit) | 14 | 14 | 14 | 14 | 14 |
| Transmission Error (arcsec) | ~50 | ~50 | ~50 | ~50 | ~50 |
| Stiffness (Nm/rad) | 110,000 | 50,000 | 14,000 | 6,100 | 6,100 |
| Motor Torque Constant (Nm/A) | 0.15 | 0.10 | 0.10 | 0.10 | 0.055 |

- On Model A v1.2 and Model M v1.2 and v1.3, `head_0` and `head_1` also use 100:1 CAN actuators with a torque constant of 0.055 Nm/A. On v1.0 and v1.1 robots, the head uses Dynamixel actuators. Model UB always uses Dynamixel actuators for the head, not CAN.
- `right_arm_6` and `left_arm_6` are not in this table. They have a 200:1 reduction on Model A and Model M v1.0 – v1.2, and a 100:1 reduction on Model M v1.3 (see [Mechanical Part](mechanical_part.md#torque-specifications)).
- These are actuator ratings. The joint range and speed limits that the controller enforces are in [Joint Range and Speed Limits](overview.md#joint-range-and-speed-limits).

---
## Built-in Protection

The motor drivers and the robot software check every joint in each control cycle. While the Control Manager is enabled, any condition in the table below ends all commands and puts the Control Manager in **Major Fault**.

| Condition | Detected by | Web UI flag |
| --- | --- | --- |
| Jam: the joint is blocked (JAM) | Motor driver | **J** |
| Over-current (CUR) | Motor driver | **C** |
| Large deviation from the reference position (BIG) | Motor driver | **B** |
| The position reference jumped too far in one control cycle (INP). Send smooth, continuous targets to avoid it. | Motor driver | **N** |
| A joint that was ready when the Control Manager was enabled is no longer ready, for example because its servo was turned off | Robot software | **I** |
| A joint that had power when the Control Manager was enabled lost its power | Robot software | — |
| The temperature reported by the motor driver is above 120 °C <!-- OWNER-CHECK(Q22): how the driver obtains the joint temperature (measured or estimated from current) --> | Robot software | **Temp (°C)** column |
| Tracking error: a torso or arm joint is more than 0.2 rad (about 11.5°) away from its target, for example after a collision | Robot software | — |
| The robot state from the hardware has not been updated for 200 ms | Robot software | — |
| A power rail (`5v`, `12v`, `24v`, `48v`) was turned on or off | Robot software | — |

- The flags are in the **Joints** table on the Web UI **Dashboard** (see [Web UI](../software/web-ui.md#dashboard)). The **I** lamp is also on when a servo is simply off.
- The J, C, B and N flags come from the CAN actuators only. The Dynamixel head actuators (v1.0, v1.1 and Model UB) do not report them.
- In Major Fault, the robot software sets the target of each joint to its current position. Then it turns off the 48 V power and the power rails named in the `major_fault_power_off_target` parameter (all rails by default), and saves a fault log.
- The robot software reacts to these conditions only while the Control Manager is enabled.

::: warning CAUTION
A Major Fault turns off the 48 V power. The brakes then hold the joints that have brakes, but `right_arm_6`, `left_arm_6`, the wheels, and on v1.0 and v1.1 `head_0` and `head_1`, are not held and can move under load.
:::

For the log message of each condition and the recovery steps, see [Causes of a MajorFault](../sdk/troubleshooting/fault-diagnosis.md#causes-of-a-majorfault) and [Recover](../sdk/troubleshooting/fault-diagnosis.md#recover).

Verified against: rby1 core 670f086 and v0.11.0 `core/control/control_manager.cpp` (driver status bits 8-11, temperature check, 0.2 rad tracking check on the body joints, 200 ms state timeout, joint power, ready and power rail checks, Major Fault), `core/control/control_manager.h` (`kTemperatureErrorThreshold` 120), `core/hardware/driver/rbmotor.h` (JAM, CUR, BIG, INP bits; INP = "Big Input Error"), `core/robots/rby1a/robot_app.cpp` and `core/robots/robot_app_base.cpp` (power off `48v` plus `major_fault_power_off_target`, fault log), `core/robots/rby1a/parameters.h` (default `.*`), `rby1-web/rby1-frontend/src/components/DashboardComponents/RobotStatusTable.vue` (I, J, C, B, N flags); core v0.10.7 has the same checks and flags; rby1-sdk v0.10.2 `include/rby1-sdk/model.h` (body joints = torso and arms). Actuator parts from the RB-Y1 hardware training deck (2026-07), slide 10; INP meaning ("Position Reference Continuity Error") from slide 8.
