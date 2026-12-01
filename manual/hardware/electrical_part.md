# Electrical Part

## Power System

<img :src="$withBase('/images/hardware/electronical_part/power-system1.png')" alt="Power flow: battery or external power source in the mobile base, up to the body and down both arms" class="center white-bg" style="width:200px">

### Input Source

- The system operates using either a **battery** or an **external power source (SMPS)**.
- If you use an **SMPS** (Switched-Mode Power Supply) instead of the battery, put a **back-EMF** protection device between the SMPS and the robot. Motors that slow down feed energy back into the supply, and the voltage spikes can damage the SMPS or the robot.
- This manual does not specify the protection device or the SMPS rating. Contact the support team before you connect an SMPS.

### Power Distribution

- Power cables run inside the lower body, so little wiring is visible.
- From there, power goes to each part of the body.
- The internal routing also protects the cables.

### Shutdown Methods

How the E-Stop works depends on whether the robot has a Safety Control Board (SCB). The SCB is installed only in KC-certified v1.2 robots. For the SCB version, see [Shutdown Methods (SCB Installed)](#shutdown-methods-scb-installed).

#### Robots without SCB

- **E-Stop button (EMO)**
   - A physical emergency switch on the backpack that cuts the 48 V power to the joints.
   - Keep it within reach while the robot operates.

- **Remote E-Stop** (wireless remote controller)
   - Works like the E-Stop button.

::: warning Important
Both the E-Stop button (EMO) and the Remote E-Stop cut off the 48 V power from the PDU to the terminal board, which feeds the joints. This is a hardware-level shutdown.
The robot PC (RPC) keeps running, so the Web UI and the SDK stay connected and report the E-Stop as pressed.
:::

::: warning Joints without brakes
When the 48 V power is cut, the brakes engage on the torso and arm joints that have brakes.
`right_arm_6`, `left_arm_6` and the wheels have no brakes. On v1.0 and v1.1, `head_0` and `head_1` also have no brakes.
These joints can move under load after an E-Stop: the wrists and the head can turn, and the mobile base can roll on a slope.
See [E-Stop Basics](../getting-started/estop-basics.md#what-happens-when-the-estop-is-pressed).
:::

::: warning Caution
You can also disconnect the input power behind the front cover (see [Disconnect the Battery for Long-Term Storage](../precautions/power_and_battery.md#disconnect-the-battery-for-long-term-storage)).
Use this for packing or long-term storage.
It cuts all power at once. Shut down in the normal order first (see [Shutdown Order](../precautions/power_and_battery.md#shutdown-order)).
:::

<img :src="$withBase('/images/hardware/electronical_part/power_system2.png')" alt="Power wiring without SCB: 48-55 V DC source, XT60-M inlet, power cable in the leg, PDU with FET switch, terminal board, then the arm, torso and wheel joints" class="center rounded-img" style="width:600px">

### Power System (SCB Installed)

::: warning Important
SCB (Safety Control Board) is installed only in KC-certified version 1.2 robots.
:::

The robot power system is structured as follows:

- **Battery → PDU → SCB → Terminal Board → Each Module**

The SCB is responsible for safety-related power control, including emergency stop handling.

<img :src="$withBase('/images/hardware/electronical_part/power_system3.png')" alt="Power path with SCB: main battery, PDU, SCB, terminal board, then the joints; the EMO connects to the SCB and the remote receiver to the PDU" class="center rounded-img" style="width:600px">

### Shutdown Methods (SCB Installed)

- **E-Stop button (EMO)**
   - A physical emergency switch on the backpack that cuts the 48 V power to the joints.
   - Keep it within reach while the robot operates.
   - When the E-Stop button is pressed:
      - The SCB cuts the 48 V power to the terminal board.
      - The joints behind the terminal board lose their 48 V power. The robot PC (RPC) keeps running.
      - The robot software also commands the brakes to engage on the torso and arm joints that have brakes (on v1.2, also the head joints).

<img :src="$withBase('/images/hardware/electronical_part/emo_shutdown.png')" alt="E-Stop button shutdown with SCB: the SCB cuts the 48 V output to the terminal board" class="center rounded-img" style="width:600px">

- **Remote E-Stop** (wireless remote controller)
   - A wireless emergency stop that works like the E-Stop button.
   - Use it when you are away from the robot.
   - When button 1 on the Remote E-Stop is pressed:
      - The receiver receives and validates the signal.
      - The PDU cuts the 48 V power supplied to the SCB.
      - As a result, the joints behind the SCB and the terminal board lose their 48 V power. The robot PC (RPC) keeps running.

<img :src="$withBase('/images/hardware/electronical_part/remote_control_shutdown.png')" alt="Remote E-Stop shutdown with SCB: the PDU cuts the 48 V supply to the SCB" class="center rounded-img" style="width:600px">

---
### Backpack

The backpack holds the robot's control unit and its external connections.

- **External power**: 24 V, 12 V and 5 V outputs, 8 A each. Bypass ports connect the tool flange to the control unit.
- **User PC (UPC) ports**: 2 USB, 2 Ethernet and 1 HDMI. The two Ethernet ports have different speeds: the UPC port supports **10 Gbps** and the other port **1 Gbps**.
- **Controls**: the antennas, the power buttons and the E-Stop button (EMO).

#### External Power Specifications

| Voltage |	Current Capacity |
| ------- | ---------------- |
| 24V     |	8A               |
| 12V     |	8A               |
| 5V      |	8A               |

<img :src="$withBase('/images/hardware/electronical_part/backpack.png')" alt="Backpack with external power outputs, UPC ports, antennas, power buttons and E-Stop button" class="center white-bg" style="width:600px">

The robot's body is designed to distribute power and communication to each critical module for smooth operation.

**Key Components Installed in the Body:**

- **Robot PC (RPC)**: UP Xtreme i12. It runs the robot software and controls the joints.
- **User PC (UPC)**: Jetson AGX Orin. It runs your programs.
- **E-Stop button (EMO)**: cuts the 48 V power to the joints in hardware.
- **PDU** (Power Distribution Unit): Manages power distribution.
- **OLED**: Displays robot status.
- **LED** Strip: Visual robot status indicator.
- **Pan-Tilt Mount**: For mounting vision devices.

---
### User PC (UPC) and Robot PC (RPC)

- The **UPC** is a **Jetson AGX Orin Module 64G** on a **carrier board (AverMedia D315)**. It runs your programs.

- The **RPC** is an **UP Xtreme i12** with a **12th Gen Intel® Core™** processor. It runs the robot software that controls the joints.

<img :src="$withBase('/images/hardware/electronical_part/rpc-upc.png')" alt="User PC (Jetson AGX Orin) and robot PC (UP Xtreme i12)" class="center white-bg" style="width:600px">

#### Robot PC (RPC)
The RPC (UP Xtreme i12) gets its power from a DC-DC converter in the PDU. Its power switch is on the top of the robot. A 4-channel M.2 CAN module in the RPC connects it to the joints (see [Communication System Overview [CAN]](#communication-system-overview-can)).

#### User PC (UPC)
The UPC (Jetson AGX Orin) can be replaced with another PC if necessary. It also gets its power from a DC-DC converter in the PDU. Its power switch is on the top of the body. The UPC controls the gripper; connect the communication module that matches your gripper (see [Gripper](../options/gripper.md)).

---
### PDU (Power Distribution Unit)

The PDU has around 20 connectors, and incorrect wiring can lead to operational issues. Special caution is necessary when handling the PDU, particularly around its DC-DC converters, as they can become very hot during operation.

::: warning Important
Be cautious not to touch the DC-DC converters while the power is on, as they can become hot.
:::

<img :src="$withBase('/images/hardware/electronical_part/pdu.png')" alt="Power Distribution Unit (PDU) board" class="center rounded-img" style="width:400px">

---
### Terminal Board and Fuse Information

The Terminal Board inside the robot contains four fuses:

- Fuse types: 5x20mm
- Ratings: 15A fuses

Replace a fuse only with one of the same type and rating.

<img :src="$withBase('/images/hardware/electronical_part/terminal-fuse.png')" alt="Fuses on the terminal board" class="center white-bg" style="width:400px">

<img :src="$withBase('/images/hardware/electronical_part/terminal_board.png')" alt="Terminal board" class="center white-bg" style="width:400px">

---
### Cable Connection Board

This board manages the power and signal connections between the robot's modules.

<img :src="$withBase('/images/hardware/electronical_part/cable-connection-board.png')" alt="Cable connection board" class="center white-bg" style="width:600px">

---
### Tool Flange Connection

The tool flange has two connectors. Connector A is for users: it provides a 6-line bypass to the UPC. Connector B connects to the tool flange board, which the RPC controls. The tool flange also features an I/O interface, supporting direct connections to the robot’s force/torque (F/T) sensor or gripper. Additionally, the Direct Teaching Button allows users to manually guide the robot’s movements.

<img :src="$withBase('/images/hardware/electronical_part/connection-info.png')" alt="Tool flange connectors A and B" class="center white-bg" style="width:600px">

---
### Communication System Overview [CAN]

::: info Note
Users cannot access these CAN channels. Only the robot PC (RPC) uses them.
:::

The RPC has **4 CAN channels**:

| Channel | Devices |
| --- | --- |
| `can0` (right arm) | `right_arm_0` – `right_arm_6`, right tool flange, right F/T sensor |
| `can1` (left arm) | `left_arm_0` – `left_arm_6`, left tool flange, left F/T sensor |
| `can2` (torso) | `torso_0` – `torso_5` (Model UB: its torso joints) |
| `can3` (wheel) | wheels, PDU, SCB, and on Model A/M v1.2 and v1.3 robots `head_0` and `head_1` |

On v1.0 and v1.1 robots, the head uses Dynamixel actuators on a serial bus, not CAN. Model UB always uses Dynamixel actuators for the head, in every version.
The original hardware version table lists no F/T sensors for Model M v1.3. The robot core still reads both F/T sensor nodes on every version.
The [CAN Checker](../rpc_management_tools/can_checker.md) tool uses the same channel names.

Data:

- The motor drivers send their status and the joint encoder values over CAN.

Command flow:

- Your program on the UPC sends commands to the RPC over **Ethernet**.
- The RPC processes the commands and drives the joints over CAN.

<img :src="$withBase('/images/hardware/electronical_part/can.png')" alt="CAN wiring: M.2 CAN module in the RPC, four CAN channels through the PDU and terminal board to the right arm, left arm, torso and wheels" class="center rounded-img" style="width:600px">

---
### Communication System Overview [LAN & BYPASS]

<img :src="$withBase('/images/hardware/electronical_part/communication_system.png')" alt="LAN and bypass paths: UPC and RPC in the body, bypass lines to both tool flanges, LAN to the mobile base" class="center rounded-img" style="width:200px">

#### Access through the UPC
- Your programs on the UPC communicate with the RPC over LAN.
- The UPC sends the commands that control RB-Y1 to the RPC.

#### RPC to mobile base
- The RPC is connected to the mobile base over LAN.
- If your robot has LiDAR sensors on the mobile base, their data also travels over this LAN link.
- The robot software on the RPC does not use LiDAR data. It does no LiDAR-based obstacle or collision avoidance.
- The LiDAR sensors send their data to the UPC. Your program reads it there, for example with the ROS 2 [LiDAR tool](../ros2/ros2_driver/tools.md#lidar).

#### Bypass Connection:
- A direct hardware link exists between the body and the tool flange (TF).
- This connection allows communication for devices like grippers.

#### Peripheral Devices:
- The user can connect additional devices, such as USB-to-serial converters, for extended functionality.

Verified against: rby1 core 670f086 `README.md`, `core/robots/rby1a/robot_hardware.cpp`, `core/robots/rby1m/robot_hardware.cpp`, `core/robots/rby1ub/robot_hardware.cpp`, rby1-sdk v0.10.2 (no LiDAR handling).
