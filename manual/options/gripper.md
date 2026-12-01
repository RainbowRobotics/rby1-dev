# Gripper

The standard two-finger gripper is an option for the RB-Y1 arms. It uses one Dynamixel XM430-W210 actuator per gripper, and a program on the user PC (UPC) controls it.

::: info Applies to
Model A and Model M up to v1.2, with the gripper option. The gripper was redesigned in v1.1 (see [Hardware Versions](../sdk/models/hardware-versions.md)).
On Model M v1.3 the end effector is integrated, so the gripper cannot be replaced. The wiring and control sections on this page describe the replaceable gripper.
:::

<img :src="$withBase('/images/options/gripper/01-dimensions.png')" alt="Dimension drawing of the gripper: top, front, side and bottom views (one bottom view without fingers), and section A-A of the finger mounting holes." class="center white-bg" style="width:700px">

## Specifications

The drawing and the values below describe one gripper design. They may not apply to every gripper version. <!-- OWNER-CHECK(Q10): which gripper version (v1.0 or redesigned v1.1+) the 2024-08 drawing and this table describe, and whether the 133 mm height in the old spec sheet is still right (the drawing shows 92.2 mm body, 152.7 mm with fingers) -->

| Item | Value |
| --- | --- |
| Actuator | Dynamixel XM430-W210 |
| Stroke | 100 mm |
| Work range (fully open) | 100 x 60.5 mm |
| Finger speed | 40 mm/s |
| Weight | 530 g |
| Size (L x W x H) | 126 x 55 x 133 mm |
| Service tab | 2 x M4 tapped holes, depth 7 mm, 30 mm apart |
| Finger mounting | per finger: 2 x M3 tapped holes, depth 4 mm, and 2 x Ø3 mm pin holes |

The drawing shows a height of 152.7 mm from the mounting face to the fingertips.

## Service tab

The gripper has a **service tab** on its top ring: two M4 tapped holes, 30 mm apart (marked `2x M4 TAP DP7` in the drawing). Use it to mount small user modules or to hold cables, with a bracket that fits this hole pattern. The holes are 7 mm deep, so choose screws that do not reach the bottom of the holes.

## Communication and power

| Item | Value |
| --- | --- |
| Device on the user PC (UPC) | `/dev/rby1_gripper` (U2D2 USB-to-RS485 converter) |
| Protocol | Dynamixel Protocol 2.0 |
| Baud rate | 2 Mbps |
| Dynamixel ID | right gripper: 0, left gripper: 1 |
| Operating mode at power on | Current control |
| Supply voltage | 12 V (the SDK example sets the tool flange output to 12 V) |

::: info NOTICE
Set the tool flange output to **12 V** for this gripper. Do not set it to 24 V: the Max Voltage Limit of the gripper actuator is 16 V, and 24 V can damage the gripper permanently. To set it, see [Tool Output Voltage](../hardware/tool-flange.md#tool-output-voltage). See also [Tool Flange Voltage for the Gripper (12V)](../precautions/hardware_handling.md#tool-flange-voltage-for-the-gripper-12v).
:::

The default Dynamixel settings are shown below. The example image shows the left gripper (ID 1).

<img :src="$withBase('/images/options/gripper/rby1_gripper_dynamixel_parameters.png')" alt="Dynamixel control table of the gripper: XM430-W210, ID 1, 2 Mbps, Protocol 2.0, current control" class="center white-bg" style="width:600px">

## Wiring

The gripper signals run through the bypass lines of the arm to the bypass terminal blocks on the robot backpack: **R-ARM BYPASS** for the right arm and **L-ARM BYPASS** for the left arm. A **short bar** on each terminal block connects bypass line BP0 to the **UPC DN** pin and BP1 to the **UPC DP** pin (see the diagram below). <!-- OWNER-CHECK(Q24): confirm the short-bar pairing BP0 to UPC DN and BP1 to UPC DP on both ARM BYPASS blocks --> The UPC DP and UPC DN pins lead to the U2D2 converter that is installed in the power distribution unit (PDU) and connected to the UPC.

Fit both short bars before you use the grippers: one on **R-ARM BYPASS** (1) and one on **L-ARM BYPASS** (2). The short bars come with the robot. <!-- OWNER-CHECK(Q10): confirm that two gripper short bars are in the package (is the "2x terminal board" in the package list the short bar?) -->

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/options/gripper/02-short-bar.webp')" alt="Two gripper short bars: green 8-pin terminal plugs, each with two white jumper wires." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/options/gripper/03-short-bars-mounted.webp')" alt="Backpack panel with one short bar plugged into the R-ARM BYPASS terminal block, marked 1, and one into the L-ARM BYPASS terminal block, marked 2." class="white-bg">

</div>

</div>

The diagram shows the connections that the short bars make.

<img :src="$withBase('/images/options/gripper/rby_gripper_io_connection.png')" alt="Gripper wiring on the backpack panel: on each ARM BYPASS terminal block, BP0 is connected to UPC DN and BP1 to UPC DP." class="center white-bg" style="width:600px">

The device name `/dev/rby1_gripper` comes from a udev rule on the UPC (see the udev steps in the [FAQ](../sdk/troubleshooting/faq.md#q-the-leader-arm-teleoperation-example-35_leader_arm_teleop_with_monitor-does-not-run-what-could-be-the-cause-and-how-can-i-resolve-it)).

## Control from the SDK

The leader arm teleoperation example contains gripper control code that works with the default settings above:
<a href="https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/35_leader_arm_teleop_with_monitor.py" target="_blank" rel="noopener noreferrer">examples/python/35_leader_arm_teleop_with_monitor.py</a> (class `Gripper`) and
<a href="https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/cpp/35_leader_arm_teleop_with_monitor.cpp" target="_blank" rel="noopener noreferrer">examples/cpp/35_leader_arm_teleop_with_monitor.cpp</a>.
You can copy the gripper code into your own program without changes.

The example itself is a full teleoperation program, not a gripper test. With its default arguments, the Python example:

1. powers on all power rails and sets the tool flange output of both arms to 12 V,
2. turns on the servos of the torso and both arms,
3. enables the Control Manager,
4. checks that the leader arm is connected,
5. moves the torso and both arms to a ready pose (about 5 s),
6. opens `/dev/rby1_gripper` at 2 Mbps and finds the open and closed limits of both grippers (homing),
7. moves the leader arm to the ready pose and starts leader arm teleoperation.

The C++ example follows similar steps, but by default it turns on all servos and starts the grippers before it moves the robot to the ready pose. To run the examples, see [Leader arm teleoperation (SDK example)](teleoperation.md#leader-arm-teleoperation-sdk-example).

::: danger WARNING
The robot moves when the example starts. Before you run it, clear the area around the robot of people and objects, and keep the E-Stop within reach.
:::

::: warning CAUTION
Homing moves both grippers to their open and closed limits. Keep your fingers and objects out of the grippers when you start the example.
:::

Verified against: rby1-sdk v0.10.2 `include/rby1-sdk/upc/device.h`, `include/rby1-sdk/base/dynamixel_bus.h`, `python/robot.cpp` (`set_tool_flange_output_voltage`), `examples/python/35_leader_arm_teleop_with_monitor.py`, `examples/cpp/35_leader_arm_teleop_with_monitor.cpp`. Dimensions, work range, service tab and finger mounting holes come from the RB-Y1 hardware training deck (2026-07, slides 16 and 30-32); the short bar comes from the RB-Y1 quick start guide (2026-07, slide 12); the BP0/BP1 to UPC DN/DP pairing is read from the backpack wiring diagram on this page. They are hardware facts and are not shown in code. The 16 V Max Voltage Limit is the value in the actuator control table shown above.
