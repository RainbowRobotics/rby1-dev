# Leader Arm

The **leader arm** is an optional 14-joint teleoperation device with the same joint layout as the RB-Y1 arms. You move it by hand, and a program on the user PC (UPC) makes the robot arms follow it.

::: info Applies to
Model A and Model M, with rby1-sdk 0.10.2. The SDK teleoperation example supports these two models. On Model M v1.3 the last wrist joint of the robot is different; see [Joint mapping](#joint-mapping).
To check the model and version of your robot, see [Hardware Versions](../sdk/models/hardware-versions.md).
:::

Earlier documents and SDK versions call the leader arm the *master arm*.

Every joint of the leader arm is motorized, unlike passive devices. It has the same joint configuration as the RB-Y1 arms, so you can map it to the robot at the task level or at the joint level. It is scaled to about 65% of the RB-Y1 arm, so it fits in a smaller workspace.

<img :src="$withBase('/images/options/leader_arm/leader_arm0.png')" alt="RB-Y1 standing next to the leader arm, which is mounted on a tripod." class="center white-bg" style="width:400px">

<div>

<iframe src="https://www.youtube.com/embed/A6h2GSoIjt8" allowfullscreen loading="lazy"></iframe>

</div>

## Specifications

The values below are for leader arm v1.2. <!-- OWNER-CHECK(Q12): confirm whether weight, size and motor models also apply to earlier leader arm versions -->

| Item | Value |
| --- | --- |
| Weight | 3.86 kg |
| Size (W x D x H) | 350 x 100 x 600 mm |
| Joints | 14 (7 per arm: 3 shoulder, 1 elbow, 3 wrist), same configuration as the RB-Y1 arms |
| Handles | 2 (one per arm), each with a button and a trigger |
| Actuators | Dynamixel. Shoulder joints: XM540-W150-R. Wrist joints: XM430-W210-R. Elbow joints: see the note below. |
| Bus | RS-485, Dynamixel Protocol 2.0, 2 Mbps |
| Dynamixel IDs | Joints: 0-6 (right arm) and 7-13 (left arm). Handles: 0x80 (right) and 0x81 (left). |
| Connection | One MOCO cable to the **U-PC M/ARM** port on the backpack. On the UPC the bus is `/dev/rby1_leader_arm`. |
| Power | 12 V from the robot. The robot's 12 V power must be on. <!-- OWNER-CHECK(Q12): confirm that the leader arm is supplied with 12 V from the robot (PDU 12 V output) on all shipped units --> |
| Robot model | `models/leader_arm/model.urdf` in rby1-sdk |

::: info Note
The SDK uses a torque constant per joint to convert torque to motor current. Its defaults are 1.6591 N·m/A for the shoulder joints and 1.3043 N·m/A for the elbow and wrist joints, so the SDK treats the elbow motors like the wrist motors. If the motors in your leader arm differ, pass your own values with `LeaderArm.set_torque_constant()` before `initialize()`.
:::
<!-- OWNER-CHECK(Q12): confirm the elbow motor model (the 260720 hardware deck says XM540-W150-R; the SDK default torque constant matches XM430-W210-R) -->

The pinout of the leader arm cable and ports is not published. Use only the supplied MOCO cable.
<!-- OWNER-CHECK(Q12): may the leader-arm wiring diagram and pin map (hardware deck slide 37) be published? -->

## Joint mapping

On Model A and on Model M v1.0-v1.2, each leader arm joint turns about the same axis as the robot arm joint with the same index. The SDK teleoperation example maps them joint by joint: J0-J6 to `right_arm_0`-`right_arm_6`, and J7-J13 to `left_arm_0`-`left_arm_6`.

| Right arm | Left arm | Name in the URDF | Robot joint | Range in the leader arm URDF |
| --- | --- | --- | --- | --- |
| J0 | J7 | Shoulder Pitch | `right_arm_0` / `left_arm_0` | -180° to 180° |
| J1 | J8 | Shoulder Roll | `right_arm_1` / `left_arm_1` | right: -135° to 10°, left: -10° to 135° |
| J2 | J9 | Shoulder Yaw | `right_arm_2` / `left_arm_2` | -155° to 155° |
| J3 | J10 | Elbow | `right_arm_3` / `left_arm_3` | -180° to 5° |
| J4 | J11 | Wrist Yaw1 | `right_arm_4` / `left_arm_4` | -155° to 155° |
| J5 | J12 | Wrist Pitch | `right_arm_5` / `left_arm_5` | -130° to 120° |
| J6 | J13 | Wrist Yaw2 | `right_arm_6` / `left_arm_6` | -180° to 180° |

The ranges are the joint limits in `models/leader_arm/model.urdf`. They are not the ranges of the robot arms. For the robot, see [Joint Range and Speed Limits](../hardware/overview.md#joint-range-and-speed-limits).

On Model M v1.3, the robot wrist is Yaw + Pitch + Roll: `right_arm_6` and `left_arm_6` turn about a different axis than J6 and J13 of the leader arm, and `right_arm_5` and `left_arm_5` move only -50° to 50°. Joint-by-joint mapping then does not give the same hand orientation. The SDK teleoperation example in rby1-sdk 0.10.2 does not detect v1.3: it maps J0-J13 joint by joint, so `right_arm_6` and `left_arm_6` roll where the leader arm joints yaw. Map at the task level, or adapt the mapping in your program before you use it on v1.3.

## Handle and redundancy

The leader arm has redundant degrees of freedom, so you can do the same task in different postures.

<div style="text-align: center;">
  <video width="400" controls autoplay loop muted>
    <source :src="$withBase('/videos/options/leader_arm/leader_arm_redundancy.mp4')" type="video/mp4">
    Your browser does not support the video tag.
  </video>
</div>

Each handle has a **button** and a **trigger**. The SDK reads them from the handle boards and reports them in `LeaderArm.State` as `button_right` and `button_left`, each with two fields:

- `button`: 1 while the button is pressed, 0 when it is released.
- `trigger`: the trigger position, in the range 0 to 1000.

The SDK teleoperation example (`35_leader_arm_teleop_with_monitor`) uses them as follows. Each side works on its own, except for the self-collision check.

- **Button held:** that side of the leader arm is gravity-compensated, so you can move it by hand, and the robot arm on the same side follows it.
- **Button released:** that side of the leader arm holds its pose, and the robot arm holds its position (position lock). The button does not toggle a mode: the robot follows only while you hold it.
- **Trigger:** sets the position of the gripper on the same side. The example divides the trigger value by 1000 and uses the result (0 to 1) as the gripper target.
- **Self-collision check:** the example checks the commanded pose of both arms. If the nearest distance between robot links is under 2 cm, it sends no arm command, for either arm. While a button is held, it then prints `[COLLISION BLOCK]`.

These mappings come from the example. Your own program can use the button and the trigger in other ways.

<div style="text-align: center;">
  <video width="400" controls autoplay loop muted>
    <source :src="$withBase('/videos/options/leader_arm/leader_arm_trigger_button.mp4')" type="video/mp4">
    Your browser does not support the video tag.
  </video>
</div>

<img :src="$withBase('/images/options/leader_arm/leader_arm5.png')" alt="Leader arm handle with the trigger at the front and the button on the side." class="center white-bg" style="width:600px">

## Tripod

The leader arm is mounted on a tripod. You can move it and adjust its height and angle to control the robot from different positions.
The tripod set consists of a Leofoto LM-404C tripod, a Leofoto GC-404C geared center column and a Leofoto LR-50 quick-release clamp. <!-- OWNER-CHECK(Q10): confirm the leader arm set contents (tripod, center column, clamp, MOCO cable) for current shipments -->

<img :src="$withBase('/images/options/leader_arm/leader_arm4.jpg')" alt="An operator holds the handles of the leader arm on its tripod next to the RB-Y1; a cable runs on the floor between them." class="center white-bg" style="width:400px">

<img :src="$withBase('/images/options/leader_arm/leader_arm6.png')" alt="Tripod parts of the leader arm: the tripod, the geared center column and the quick-release clamp." class="center white-bg" style="width:600px">

## Connect the leader arm

1. Connect the MOCO cable between the leader arm and the **U-PC M/ARM** port on the robot backpack. Align the red dot on the connector with the red mark on the port, as shown in [Connecting and Disconnecting the MOCO Cable](../precautions/hardware_handling.md#connecting-and-disconnecting-the-moco-cable).
2. On the UPC, check that the device exists:

   ```bash
   ls /dev/rb*
   ```

   You should see `/dev/rby1_leader_arm` or the older name `/dev/rby1_master_arm`. rby1-sdk 0.10.2 finds either; for the older name it prints a warning. This check shows that the USB-to-RS485 converter is present. It does not show that the leader arm itself answers.
3. If neither link exists, or you get a permission error, set the serial numbers of the USB-to-RS485 converters in the udev rule as described in the [FAQ](../sdk/troubleshooting/faq.md#q-the-leader-arm-teleoperation-example-35_leader_arm_teleop_with_monitor-does-not-run-what-could-be-the-cause-and-how-can-i-resolve-it). In the factory UPC image the rule has placeholder serial numbers, so no link exists until you set them.
4. Run the state check example. It turns on the robot's 12 V power, which also powers the leader arm, controls the leader arm motors and shows the leader arm joint states. Keep people and objects clear of the leader arm while it runs.

   The example sends no motion command to the robot, but it changes the robot's power and control state:

   - At start-up, if the Control Manager is enabled and 12 V is off, it disables the Control Manager, turns on 12 V and enables the Control Manager again.
   - When it exits (Ctrl+C, normal exit or a leader arm fault), it cancels any running robot control, disables the Control Manager and turns off the robot's `12v` power rail. This rail also feeds the backpack 12 V EXT POWER output (see [Supply Voltages](../hardware/electrical_part.md#supply-voltages)).
   - If you set `USE_SOFT_STOP = False` in the script, a leader arm fault turns off every power rail instead, including the `48v` rail that powers the joints.

   ::: warning CAUTION
   Stop other programs on the robot first. Do not run this example while the robot is performing a task: the example can disable the Control Manager at start-up, and when it exits, robot control stops and devices on the `12v` power rail lose power.
   :::

   ```bash
   # In an rby1-sdk checkout; the example loads ../../models/leader_arm/model.urdf
   cd rby1-sdk/examples/python
   python 20_leader_arm_state_check.py --address 192.168.30.1:50051 --model m
   ```

   Use `--model a` for Model A.

For teleoperation with the leader arm, see [Teleoperation & Data Collection](teleoperation.md).

## SDK

- Python: `rby1_sdk.upc.LeaderArm`; C++: `rb::upc::LeaderArm` (`include/rby1-sdk/upc/leader_arm.h`). `MasterArm` is a deprecated alias.
- Examples in rby1-sdk v0.10.2: <a href="https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/20_leader_arm_state_check.py" target="_blank" rel="noopener noreferrer">20_leader_arm_state_check.py</a>,
  <a href="https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/35_leader_arm_teleop_with_monitor.py" target="_blank" rel="noopener noreferrer">35_leader_arm_teleop_with_monitor.py</a>
  (C++ versions with the same numbers are in `examples/cpp/`).

Verified against: rby1-sdk v0.10.2 `include/rby1-sdk/upc/leader_arm.h`, `src/upc/leader_arm.cpp`, `include/rby1-sdk/upc/device.h`, `src/upc/device.cpp`, `include/rby1-sdk/base/dynamixel_bus.h`, `src/base/dynamixel_bus.cpp`, `python/upc.cpp`, `models/leader_arm/model.urdf`, `models/rby1a/urdf/model_v1.*.urdf`, `models/rby1m/urdf/model_v1.*.urdf`, `examples/python/20_leader_arm_state_check.py`, `examples/python/35_leader_arm_teleop_with_monitor.py`; factory UPC image udev rule `99-u2d2.rules`. Weight, size, shoulder and wrist motor models, 12 V supply, trigger range and tripod parts come from the RB-Y1 hardware training deck (2026-07, slides 18 and 33-38; slide 33 describes leader arm v1.2) and are not shown in code.
