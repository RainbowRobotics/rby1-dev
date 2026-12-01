# Mechanical Part

This page explains the actuator codes and lists the actuator ratings and the kinematic structure of the RB-Y1 torso and arms.

::: info Applies to
Model A (v1.0 – v1.2), Model M (v1.0 – v1.3) and Model UB. Torque constants for robot software 0.11.x and 0.12.0 (see the note under [Torque Specifications](#torque-specifications)).
:::

::: info Note
RB-Y1 is a research platform and its hardware is improved often. If a value on this page does not match your robot, contact rby.support@rainbow-robotics.com or ask on
<a href="https://github.com/RainbowRobotics/rby1-sdk/discussions" target="_blank" rel="noopener noreferrer">rby1-sdk Discussions</a>.
:::

---

## Actuator Codes

Older documents and drawings use short codes for the actuators. A leading R or L means right or left, for example RSP is the shoulder pitch actuator of the right arm.
The SDK, the Web UI and this manual use only the SDK joint names. The old joint names are also listed in [Joint Names in Older Documents](overview.md#joint-names-in-older-documents).

| Code | Meaning | SDK joint |
| --- | --- | --- |
| RWH, LWH | Right wheel, left wheel (Model A) | `right_wheel`, `left_wheel` |
| AR | Ankle roll | `torso_0` |
| AP | Ankle pitch | `torso_1` |
| KN | Knee | `torso_2` |
| HP | Hip pitch | `torso_3` |
| HR | Hip roll | `torso_4` |
| HY | Hip yaw | `torso_5` |
| SP | Shoulder pitch | `*_arm_0` |
| SR | Shoulder roll | `*_arm_1` |
| SY | Shoulder yaw | `*_arm_2` |
| ELB | Elbow | `*_arm_3` |
| WY1 | Wrist yaw 1 | `*_arm_4` |
| WP | Wrist pitch | `*_arm_5` |
| WY2 | Wrist yaw 2 (Model M v1.3: wrist roll) | `*_arm_6` |

In the table, `*` stands for `right` or `left`.

---

## Motor Specifications

The tables on this page are actuator ratings. The joint range and speed limits that the controller enforces come from the robot model; see [Joint Range and Speed Limits](overview.md#joint-range-and-speed-limits).

The wheel actuators use a planetary gear. All other joints use a harmonic gear; `right_arm_6` and `left_arm_6` add a pulley stage.

| Actuator | SDK joints (Model A / M) | Gear Type | Motor Power | Max. measurable current / Limit current | Rated Max Output Speed |
| --- | --- | --- | --- | --- | --- |
| `RWH/LWH` | `right_wheel`, `left_wheel` (Model A) | Planetary | 200W | — | 150 RPM (1.5 m/s) |
| `AR`, `AP`, `KN` | `torso_0` – `torso_2` | Harmonic | 250(450)W | 53/46 A | 120°/s |
| `HP`, `HR`, `HY` | `torso_3` – `torso_5` | Harmonic | 200(280)W | 26/23 A | 180°/s |
| `RSP/LSP`, `RSR/LSR`, `RSY/LSY` | `right_arm_0` – `right_arm_2`, `left_arm_0` – `left_arm_2` | Harmonic | 80(180)W | 26/14 A | 180°/s |
| `RELB/LELB` | `right_arm_3`, `left_arm_3` | Harmonic | 50(75)W | 8/7 A | 180°/s |
| `RWY1/LWY1`, `RWP/LWP` | `right_arm_4`, `right_arm_5`, `left_arm_4`, `left_arm_5` | Harmonic | 30(95)W | 8/7 A | 360°/s |
| `RWY2/LWY2` | `right_arm_6`, `left_arm_6` | Harmonic + Pulley | 45W | 8/7 A | see note |

- The actuator codes are explained in [Actuator Codes](#actuator-codes).
- A dash (—) means that the value is not listed.
- Motor Power: some rows give a second value in parentheses, for example 250(450)W. The source table does not say which rating the value in parentheses is (for example peak or maximum), and this manual has not verified it. Contact the support team if you need the exact meaning.
- On Model A, Model UB and Model M v1.0 – v1.2, `right_arm_6` and `left_arm_6` have a 200:1 reduction (twice the ratio of the other wrist joints) and a 12-bit motor encoder. On Model M v1.3, they have a 100:1 reduction and a 14-bit motor encoder. Their controller speed limit is 120°/s (see [Joint Range and Speed Limits](overview.md#joint-range-and-speed-limits)).
- The Model M wheels (`wheel_fr`, `wheel_fl`, `wheel_rr`, `wheel_rl`) are not in this table.

---
## Torque Specifications

This table lists the torque ratings in newton-meters (Nm), the gear ratio, the output speed in degrees per second (deg/s), the motor encoder resolution in bits, the transmission error in arcseconds, the stiffness in Nm/rad and the motor torque constant in Nm/A.

| Type | AR, AP, KN | HP, HR, HY | R/L SP, R/L SR, R/L SY | R/L ELB | R/L WY1, R/L WP | R/L WY2 |
| --- | --- | --- | --- | --- | --- | --- |
| SDK joints | `torso_0` – `torso_2` | `torso_3` – `torso_5` | `*_arm_0` – `*_arm_2` | `*_arm_3` | `*_arm_4`, `*_arm_5` | `*_arm_6` |
| Continuous Torque (Nm) | 250 | 125 | 65 | 35 | 14 | 14 |
| Repeated Peak Torque (Nm) | 433 | 204 | 70 | 36 | 36 | 36 |
| Momentary Peak Torque (Nm) | 841 | 369 | 143 | 70 | 70 | 70 |
| Gear Ratio | 101:1 | 101:1 | 101:1 | 101:1 | 100:1 | 200:1 (Model M v1.3: 100:1) |
| Output Speed (deg/s) | 120 | 180 | 180 | 180 | 360 | 120 (controller limit) |
| Motor Encoder Resolution (bit) | 14 | 14 | 14 | 14 | 14 | 12 (Model M v1.3: 14) |
| Transmission Error (arcsec) | ~50 | ~50 | ~50 | ~50 | ~50 | ~50 |
| Stiffness (Nm/rad) | 110,000 | 50,000 | 14,000 | 6,100 | 6,100 | 6,100 |
| Motor Torque Constant (Nm/A) | 0.15 | 0.10 | 0.10 | 0.10 | 0.055 | 0.0414 (Model M v1.3: 0.0837, not yet confirmed) |

The gear ratios and the encoder resolution of `right_arm_6` and `left_arm_6` are the values that the robot software uses. The torque constants are those of the motors; robot software 0.11.x uses a different value for `right_arm_6` and `left_arm_6` (see the note). The other WY2 values are the ratings published for the wrist actuators.

Model UB has two torso joints. The robot software uses the torque constant of the AR, AP, KN column for `torso_hp` and of the HP, HR, HY column for `torso_5`.

::: info Note
Robot software 0.11.x uses 0.0837 Nm/A for `right_arm_6` and `left_arm_6` on every model. On Model A, Model UB and Model M v1.0 – v1.2 this has two effects on these two joints:

- The torque that the robot reports is about twice the real value.
- A feedforward or impedance torque that you command is delivered at about half its value. Position control is not affected.

Robot software 0.12.0 uses 0.0414 Nm/A, the torque constant of the WY2 motor (Model M v1.3: 0.0837 Nm/A). After an update to 0.12.0, the same stiffness or torque limit on these joints gives twice the torque of before, so halve the values that you tuned on 0.11.x.

The reported joint torque is calculated from the motor current (current × torque constant × gear ratio); it is not measured.
:::

---
## Kinematic Structure

The figure shows the joint frames of the right arm of Model A in the URDF. The base frame has x forward, y left and z up. Each circle marks a joint origin, and the curved arrows show the positive direction of rotation.

<img :src="$withBase('/images/hardware/mechanical_part/01-arm-joint-axes.png')" alt="Side and front line drawings of Model A with the joint origins and rotation directions of right_arm_0 to right_arm_6 marked." class="center white-bg" style="width:600px">

- `right_arm_0` rotates about an axis tilted by 20° from the y axis; the other arm joints rotate about the x, y or z axis of the base frame at the zero position (see [Joint Names in Older Documents](overview.md#joint-names-in-older-documents)).
- The three shoulder axes (`right_arm_0` – `right_arm_2`) meet in one point, and so do the three wrist axes (`right_arm_4` – `right_arm_6`). The URDF puts the joint origins there.
- On Model M v1.3, `right_arm_6` and `left_arm_6` rotate about the x axis (wrist roll) instead of the z axis.
- The URDF does not use Denavit–Hartenberg parameters. For kinematics, take the joint origins and axes from the URDF of your hardware version (see [Hardware Versions](../sdk/models/hardware-versions.md)), or call `robot.get_dynamics()`, which loads the URDF from the robot.

---
## Robot Dimensions

See [General Specifications](overview.md#general-specifications) for the size and weight of each model.

::: info Note
Physical limits and control limits can differ. The control limits are in the URDF files of each model in rby1-sdk v0.10.2:
<a href="https://github.com/RainbowRobotics/rby1-sdk/tree/v0.10.2/models/rby1a/urdf" target="_blank" rel="noopener noreferrer">Model A</a>,
<a href="https://github.com/RainbowRobotics/rby1-sdk/tree/v0.10.2/models/rby1m/urdf" target="_blank" rel="noopener noreferrer">Model M</a>,
<a href="https://github.com/RainbowRobotics/rby1-sdk/tree/v0.10.2/models/rby1ub/urdf" target="_blank" rel="noopener noreferrer">Model UB</a>.
:::

---

Verified against: robot core v0.11.0 and dev 670f086 `core/robots/rby1a/robot_hardware.h`, `core/robots/rby1m/robot_hardware.h`, `core/robots/rby1ub/robot_hardware.h` (gear ratios, encoder counts, torque constants; 0.0837 for `right_arm_6` and `left_arm_6` in v0.11.0, 0.0414 from v0.12.0 except Model M v1.3), `core/hardware/driver/rbmotor.cpp` and `robot_hardware.cpp` (torque = current × torque constant × gear ratio; `SendReference` divides a commanded torque by the torque constant); rby1-sdk v0.10.2 `include/rby1-sdk/model.h` (joint order), `models/rby1a/urdf/model_v1.2.urdf`, `models/rby1m/urdf/model_v1.3.urdf` and `models/rby1ub/urdf/model.urdf` (joint axes and origins; shoulder and wrist joint origins coincide in every model).
The actuator codes and their meanings are from the RB-Y1 hardware training deck (2026-07, slide 7) and the joint axes; the figure is from the RB-Y1 training deck (2025-12, slide 20). The ratings that come from the original actuator tables were not checked against code.
