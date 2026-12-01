# Overview & Specifications

RB-Y1 is a humanoid robot with a torso, two 7-joint arms and a 2-joint head, on a wheeled mobile base (Model A, Model M) or without one (Model UB). This page lists the models, their main components and specifications, the joint names and the built-in protection.

::: info Applies to
Model A (v1.0 – v1.2), Model M (v1.0 – v1.3) and Model UB (v1.0). The joint tables come from rby1-sdk 0.10.2; the protection list from robot software 0.11.x.
:::

RB-Y1 comes in three models:

- **Model A**: two-wheel differential mobile base, 6-joint torso, two 7-joint arms and a 2-joint head.
- **Model M**: four-wheel mecanum mobile base, with the same torso, arms and head as Model A.
- **Model UB**: upper body only, with a 2-joint torso, two 7-joint arms and a 2-joint head. It has no mobile base.

<div class="media-grid" style="--cols:3">

<div>

<img :src="$withBase('/images/hardware/overview/01-model-a.webp')" alt="RB-Y1 Model A with the two-wheel differential mobile base." class="white-bg">

**Model A**

</div>

<div>

<img :src="$withBase('/images/hardware/overview/02-model-m.webp')" alt="RB-Y1 Model M with the box-shaped mecanum mobile base." class="white-bg">

**Model M**

</div>

<div>

<img :src="$withBase('/images/hardware/overview/03-model-ub.webp')" alt="RB-Y1 Model UB, the upper body without a mobile base, in a simulator view." class="white-bg">

**Model UB** (simulator view)

</div>

</div>

The Model A and Model M renders show the head of v1.0 and v1.1. From v1.2 the head has a different design (see [Head (v1.2)](../sdk/models/hardware-versions.md#head-v12)).

Each model also has a hardware version (v1.0 to v1.3). To check the model and version of your robot, look at the bottom of the Web UI **Dashboard** page, or call `robot.get_robot_info()` in the SDK and read `robot_model_name` and `robot_model_version`.
The differences between hardware versions are listed in [Hardware Versions](../sdk/models/hardware-versions.md).

The SDK joint names of every model are listed in [Joint Range and Speed Limits](#joint-range-and-speed-limits). If a drawing or an older document uses names such as knee or wrist pitch, see [Joint Names in Older Documents](#joint-names-in-older-documents).

---
## Main Components

<img :src="$withBase('/images/hardware/overview/04-main-components.webp')" alt="Model M with numbered markers on the head, an arm, the backpack, the torso and the mobile base." class="center white-bg" style="width:480px">

1. **Head**: two joints, `head_0` and `head_1`.
2. **Arms**: a right and a left arm with seven joints each, `right_arm_0` – `right_arm_6` and `left_arm_0` – `left_arm_6`.
3. **Backpack**: the box on the back of the upper body. Its panel has the external connections and the power buttons (see [Backpack](electrical_part.md#backpack)).
4. **Torso**: the joints between the mobile base and the shoulders, `torso_0` – `torso_5` (Model UB: `torso_hp` and `torso_5`).
5. **Mobile base**: two wheels on Model A, four mecanum wheels on Model M. Model UB has no mobile base.

The figure shows Model M. Model A has the same upper body and torso on its two-wheel base.

---
## Technical Specifications

### General Specifications

A dash (—) means that this manual does not list the value. Contact the support team for it. This manual does not list the size, weight, battery or power supply of Model UB.

| **Attribute** | **Model A** | **Model M** | **Model UB** |
| --- | --- | --- | --- |
| **Size (W x D x H)** | 600 x 690 x 1,400 mm | — | — |
| **Weight** | 131 kg | 170 kg | — |
| **Degrees of Freedom** | 24 DOF | 26 DOF | 18 DOF |
| **Battery** | 50 V, 25 Ah (1,250 Wh) <!-- OWNER-CHECK(Q6): confirm the Model A battery capacity, 1,250 or 1,270 Wh. --> | 50 V, 50 Ah (2,500 Wh) | — |
| **Mobile Base Speed** | 1.5 m/s | — | No mobile base |
| **Arm Payload** | 3 kg (per arm); 2.3 kg with the gripper fitted <!-- OWNER-CHECK(Q6): confirm that "2.3 kg including gripper" means 2.3 kg of object in the gripper, and whether it also applies to the integrated gripper of Model M v1.3. --> | 3 kg (per arm); 2.3 kg with the gripper fitted | — |
| **Arm Reach** | 600 mm (to wrist) + hand | 600 mm (to wrist) + hand | — |
| **Arm Repeatability** | < ±0.05 mm | < ±0.05 mm | — |
| **Power Supply Voltage** | 48 VDC | 48 VDC | — |
| **Ambient Operating Temperature** | Up to 40 °C | Up to 40 °C | — |
| **Exterior Materials** | Aluminum | Aluminum | — |
| **Joint Range and Speed Limits** | See [Joint Range and Speed Limits](#joint-range-and-speed-limits) | See [Joint Range and Speed Limits](#joint-range-and-speed-limits) | See [Joint Range and Speed Limits](#joint-range-and-speed-limits) |

The battery voltage is the marked voltage; the nominal voltage is 51.7 V. See [Battery](battery.md) for the battery packs.

Battery time depends on the model, the motion and the payload. Rainbow Robotics gives up to about 4 hours of operation with a demonstration motion and up to about 9 hours in standby, but does not state for which model. Ask the support team for the values of your robot. <!-- OWNER-CHECK(Q6): confirm the runtime values, the model they were measured on (Model A or Model M; Model M has twice the battery capacity) and the test conditions. -->

---
### Degrees of Freedom

#### Model A DOF

| **Part**  | **# of DOF** |
| --------- | ------------ |
| Wheel     | 1 DOF × 2    |
| Torso     | 6 DOF        |
| Arm       | 7 DOF × 2    |
| Head      | 2 DOF        |
| **Total** | **24 DOF**   |

#### Model M DOF

| **Part**  | **# of DOF** |
| --------- | ------------ |
| Wheel     | 1 DOF × 4    |
| Torso     | 6 DOF        |
| Arm       | 7 DOF × 2    |
| Head      | 2 DOF        |
| **Total** | **26 DOF**   |

#### Model UB DOF

| **Part**  | **# of DOF** |
| --------- | ------------ |
| Torso     | 2 DOF        |
| Arm       | 7 DOF × 2    |
| Head      | 2 DOF        |
| **Total** | **18 DOF**   |

The joint names and indexes in the SDK are listed on the model pages: [Model A](../sdk/models/generated/model_a.md), [Model M](../sdk/models/generated/model_m.md), [Model UB](../sdk/models/generated/model_ub.md).

---
### Weight

#### Model A Weight

| **Part**    | **Weight (kg)**           |
| ----------- | ------------------------- |
| Upper body  | 38 (Arm 11 × 2, Torso 16) |
| Lower body  | 42                        |
| Mobile base | 51                        |
| **Total**   | **131**                   |

#### Model M Weight

| **Part**    | **Weight (kg)**           |
| ----------- | ------------------------- |
| Upper body  | 38 (Arm 11 × 2, Torso 16) |
| Lower body  | 42                        |
| Mobile base | 90                        |
| **Total**   | **170**                   |

---
### Joint Range and Speed Limits

The controller enforces the joint range and speed limits of the robot model (URDF).
The tables below are generated from the URDF files in rby1-sdk v0.10.2 (<a href="https://github.com/RainbowRobotics/rby1-sdk/tree/v0.10.2/models" target="_blank" rel="noopener noreferrer">`models/`</a>); use them, not the actuator ratings, when you plan trajectories.

<!--@include: generated/joint_limits_a.md-->

<!--@include: generated/joint_limits_m.md-->

<!--@include: generated/joint_limits_ub.md-->

---
## Joint Names in Older Documents

Older training material and drawings name the torso joints after a leg (ankle, knee, hip) and the arm joints after a human arm.
The SDK, the URDF files, the Web UI and this manual use only the SDK names in the first column. In the table, `*` stands for `right` or `left`.

The rotation axis is given at the zero position, in the robot base frame (x forward, y left, z up).

| SDK joint | Rotation axis | Name in older documents |
| --- | --- | --- |
| `right_wheel`, `left_wheel` (Model A) | y | Right wheel, left wheel |
| `wheel_fr`, `wheel_fl`, `wheel_rr`, `wheel_rl` (Model M) | y | Right front, left front, right rear and left rear wheel |
| `torso_0` | x | Ankle roll |
| `torso_1` | y | Ankle pitch |
| `torso_2` | y | Knee |
| `torso_3` | y | Hip pitch |
| `torso_4` | x | Hip roll |
| `torso_5` | z | Hip yaw |
| `*_arm_0` | y, tilted by 20° | Shoulder pitch |
| `*_arm_1` | x | Shoulder roll |
| `*_arm_2` | z | Shoulder yaw |
| `*_arm_3` | y | Elbow |
| `*_arm_4` | z | Wrist yaw 1 (Model M v1.3: wrist yaw) |
| `*_arm_5` | y | Wrist pitch |
| `*_arm_6` | z (Model M v1.3: x) | Wrist yaw 2 (Model M v1.3: wrist roll) |
| `head_0` | z | Neck yaw |
| `head_1` | y | Neck pitch |

Model UB has two torso joints: `torso_hp` (pitch, y axis) and `torso_5` (yaw, z axis).
The short actuator codes (for example SP, ELB and WY2) are spelled out in [Actuator Codes](mechanical_part.md#actuator-codes).

The figure below comes from older documents and uses the old names. Use the table above to find the SDK name of each joint.

<img :src="$withBase('/images/hardware/overview/robot-joint-configuration.png')" alt="Model A with its joints labelled by the old names, such as knee, hip yaw and ankle pitch." class="center white-bg" style="width:400px">

---
## Built-in Protection

While the Control Manager is `Enabled`, the robot software checks the robot in every control cycle. It stops all commands, turns off the 48 V power and goes to `MajorFault` when:

- an actuator driver reports a jam (JAM), an over-current (CUR), a large position error (BIG) or an input error (INP);
- a joint temperature reading is above 120 °C;
- a torso or arm joint is more than 0.2 rad (about 11.5°) away from its target;
- no robot state arrives for 200 ms;
- an enabled joint loses power or its ready state, or a power rail is turned on or off.

The parameter `major_fault_power_off_target` sets which other power rails turn off; the default `.*` turns off all of them.
The log messages and the recovery steps are in [Fault Diagnosis](../sdk/troubleshooting/fault-diagnosis.md#causes-of-a-majorfault).

---

Verified against: rby1-sdk v0.10.2 `include/rby1-sdk/model.h` (joint order, `torso_hp` on Model UB), `models/rby1a/urdf/model_v1.2.urdf`, `models/rby1m/urdf/model_v1.3.urdf` and `models/rby1ub/urdf/model.urdf` (joint axes at the zero position, wheel and arm positions); robot core v0.11.0 `core/control/control_manager.cpp` and `control_manager.h` (Major Fault checks, 120 threshold, 0.2 rad, 200 ms); rby1-sdk v0.10.2 `include/rby1-sdk/robot_state.h` (joint temperature in °C), `core/robots/rby1a/robot_app.cpp` and `parameters.h` (`48v|` + `major_fault_power_off_target`, default `.*`).
The model images, the main components, the old joint names, the payload with gripper and the battery times are from the RB-Y1 hardware training deck (2026-07, slides 4-8) and the RB-Y1 training deck (2025-12, slides 9 and 13, neck yaw and pitch); they were not checked against code.
