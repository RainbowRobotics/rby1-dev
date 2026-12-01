# Hardware Versions

Each robot model is built in several hardware versions (v1.0, v1.1, ...). The version changes the URDF, some joint ranges and some parts, so use the URDF that matches your robot.

::: info Applies to
Model A (v1.0 – v1.2), Model M (v1.0 – v1.3) and Model UB (v1.0). URDF files from rby1-sdk 0.10.2.
:::

## Check the version of your robot

- **SDK**: `robot.get_robot_info().robot_model_version` (for example `v1.2`) and `robot_model_name`.
- **Web UI**: the **Dashboard** shows **Model** and **Model Version** at the bottom (see [Web UI](../../software/web-ui.md#dashboard)).

```python
import rby1_sdk as rby

robot = rby.create_robot("192.168.30.1:50051", "a")  # your address and model
robot.connect()
info = robot.get_robot_info()
print(info.robot_model_name, info.robot_model_version)
```

## Versions and URDF files

The URDF files are in the `models` folder of rby1-sdk (links to v0.10.2):

| Model | Hardware versions | URDF files |
| --- | --- | --- |
| Model A | v1.0, v1.1, v1.2 | [`model_v1.0.urdf`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/models/rby1a/urdf/model_v1.0.urdf), [`model_v1.1.urdf`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/models/rby1a/urdf/model_v1.1.urdf), [`model_v1.2.urdf`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/models/rby1a/urdf/model_v1.2.urdf) |
| Model M | v1.0, v1.1, v1.2, v1.3 | [`model_v1.0.urdf`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/models/rby1m/urdf/model_v1.0.urdf), [`model_v1.1.urdf`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/models/rby1m/urdf/model_v1.1.urdf), [`model_v1.2.urdf`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/models/rby1m/urdf/model_v1.2.urdf), [`model_v1.3.urdf`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/models/rby1m/urdf/model_v1.3.urdf) |
| Model UB | v1.0 (the only version; the robot reports `v1.0`) | [`model.urdf`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/models/rby1ub/urdf/model.urdf) |

The MuJoCo models are in `models/<model>/mujoco/` with the same version suffixes (`model_v1.2.xml`, ...).
`model.urdf` of Model A and Model M is an older file; prefer the versioned file.

To compute kinematics and dynamics with the model that the robot itself uses, call `robot.get_dynamics()`:
it loads the URDF from the robot.

## Differences between versions

| **Section** | **Version 1.0** | **Version 1.1** | **Version 1.2** | **Version 1.3** (Model M only) |
| --- | --- | --- | --- | --- |
| **Intended use** | — | — | Precision manipulation, repetitive work | Teleoperation, research, AI learning |
| **End effector** | Tool flange; the gripper can be replaced | Tool flange; the gripper can be replaced | Tool flange; the gripper can be replaced | Integrated in the wrist; the gripper cannot be replaced |
| **WY2 Motor** | Relative encoder + limit sensor | Absolute encoder | Absolute encoder | Absolute encoder |
| **Wrist Joint Config** | Yaw + Pitch + Yaw | Yaw + Pitch + Yaw | Yaw + Pitch + Yaw | Yaw + Pitch + Roll |
| **F/T Sensor** | F/T sensor + Tool Flange | Integrated F/T sensor + Tool Flange | Integrated F/T sensor + Tool Flange | None (see note below) |
| **Gripper** | Current Gripper | Redesigned Gripper | Redesigned Gripper | Redesigned Gripper |
| **Brake Material** | SUS | SK5 | SK5 | SK5 |
| **Neck Joint** (`head_0`, `head_1`) | Dynamixel 2-DOF (RS485) | Dynamixel 2-DOF (RS485) | High precision reducer 2-DOF (CAN, RB protocol) | High precision reducer 2-DOF (CAN, RB protocol) |
| **Head brakes** | No | No | Yes | Yes |
| **`head_0` range** | -30° ~ 30° | -30° ~ 30° | -170° ~ 170° | -170° ~ 170° |
| **`head_1` range** | -20° ~ 90° | -20° ~ 90° | -120° ~ 120° | -120° ~ 120° |

**Note on F/T sensors:** the F/T sensor row follows the original hardware table, which lists no F/T sensor for v1.3.
Whether a wrist F/T sensor is fitted depends on the configuration of your robot; confirm it with your robot's specification or Rainbow Robotics.
The robot core reads a right and a left F/T sensor on every version, so all versions report
`ft_sensor_right` and `ft_sensor_left` in the robot state. These fields do not show that a sensor is fitted.

Only these URDF files have `FT_sensor_R` and `FT_sensor_L` links: Model A `model_v1.0.urdf`, Model M `model_v1.0.urdf`
and Model UB `model.urdf` (also the older `model.urdf` of Model A and Model M).
The v1.1 and v1.2 URDFs do not have them. In the Model M `model_v1.3.urdf`, the joints to these links are commented out.

All joint ranges per version are in the joint tables of [Model A](generated/model_a.md#joint-range-and-speed-limits) and
[Model M](generated/model_m.md#joint-range-and-speed-limits).

## Changes in detail

### Wrist and end effector (v1.3)

On v1.0 – v1.2 the wrist joints are yaw, pitch, yaw (`right_arm_4`, `right_arm_5`, `right_arm_6`), and the arm ends in a tool flange that carries a replaceable gripper.
On Model M v1.3 the last wrist joint is a roll joint: `right_arm_6` and `left_arm_6` rotate about the x axis instead of the z axis, with a range of ±90°.
The gripper is integrated in the wrist and cannot be replaced.
`right_arm_5` and `left_arm_5` have a range of ±50° on v1.3 (−90° to 110° on v1.2).

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/sdk/hardware-versions/01-wrist-v1-2.webp')" alt="Left wrist of a robot before v1.3, with the yaw, pitch, yaw joints ending in the tool flange, without a gripper." class="white-bg">

**v1.0 – v1.2**: yaw, pitch, yaw wrist with tool flange

</div>

<div>

<img :src="$withBase('/images/sdk/hardware-versions/02-wrist-v1-3.webp')" alt="Left wrist of a Model M v1.3 robot with the yaw, pitch, roll joints and the gripper integrated in the wrist." class="white-bg">

**v1.3**: yaw, pitch, roll wrist with integrated gripper

</div>

</div>

### Tool flange with integrated F/T sensor (v1.1)

On v1.0 a separate F/T sensor is mounted between the tool flange and the gripper. From v1.1 the F/T sensor is built into the tool flange, which makes the arm end shorter.
With the gripper fitted, the length from the wrist pitch axis to the gripper changed from 227.8 mm (v1.0) to 201.1 mm (v1.1 and v1.2).

<img :src="$withBase('/images/sdk/hardware-versions/03-wrist-length.webp')" alt="Line drawings of the arm end with dimensions from the wrist pitch axis, 108.7 mm bare, 195.4 mm with gripper, 227.8 mm with separate F/T sensor and gripper, 201.1 mm with integrated F/T sensor and gripper." class="center white-bg" style="width:600px">

The URDF end-effector frame follows the same change. From the `right_arm_6` joint to the `ee_right` frame, the distance is 154.8 mm in `model_v1.0.urdf` and 126.1 mm in `model_v1.1.urdf` and `model_v1.2.urdf` (125.0 mm in the Model M `model_v1.3.urdf`).
Use the frames of the URDF for kinematics, not the drawing.

### Head (v1.2)

On v1.0 and v1.1 the head joints `head_0` and `head_1` are Dynamixel servos on an RS-485 bus.
From v1.2 they use the same kind of high-precision reducer and CAN motor driver as the other joints, with brakes and a larger range (see the table above).
The v1.2 head also has a mounting bracket for an optional stereo camera. <!-- OWNER-CHECK(Q14): confirm the optional camera model for the head bracket (the 2025-12 deck says ZED X Mini) and whether it is sold for Model A v1.2 as well as Model M. -->

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/sdk/hardware-versions/04-head-v1-0.webp')" alt="Top of the body of a v1.0 robot with the small Dynamixel pan-tilt head." class="white-bg">

**v1.0 and v1.1**: Dynamixel head

</div>

<div>

<img :src="$withBase('/images/sdk/hardware-versions/05-head-v1-2.webp')" alt="Top of the body of a v1.2 robot with the reducer-driven head and a stereo camera on its bracket." class="white-bg">

**v1.2 and v1.3**: reducer-driven head with camera bracket

</div>

</div>

---

Verified against: rby1-sdk v0.10.2 `models/rby1a/urdf/model_v1.0.urdf` … `model_v1.2.urdf`, `models/rby1m/urdf/model_v1.0.urdf` …
`model_v1.3.urdf` (`FT_sensor_R`/`FT_sensor_L` links in the v1.0 files only, commented out in v1.3; head joint limits), `models/rby1ub/urdf/model.urdf` (`FT_sensor_R`/`FT_sensor_L` links), `protos/rb/api/robot_info.proto`
(`robot_model_version`), `include/rby1-sdk/robot.h` (`GetDynamics`); the robot core hardware setup of Model A and Model M
(head on a Dynamixel bus for v1.0/v1.1, CAN RB motors with brakes for v1.2/v1.3; right and left F/T sensor nodes on every version)
and its version string (`v1.0` when the build defines no model version, as for Model UB); the joint axes and ranges of `right_arm_5` and `right_arm_6` and the `ee_right` frame chain in the URDF files above (in `model_v1.0.urdf` the `FT_sensor_R` link follows the `tool_right` flange offset, then `ee_right`).
The WY2 motor, brake material and gripper rows, the sensor type and tool flange text in the F/T sensor row, the intended use, the end effector of v1.3, the 227.8/201.1 mm lengths and the camera bracket are from the hardware tables and figures of the training decks (RB-Y1 hardware training deck, 2026-07, slides 6 and 16; RB-Y1 training deck, 2025-12, slides 11-14) and were not checked against code.
