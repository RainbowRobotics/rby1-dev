# Electrical Part

How RB-Y1 distributes power, how the E-Stop cuts it, and how the robot PC talks to the joints over CAN and LAN. You do not need to open the robot for normal use; this page explains what is inside.

::: info Applies to
Model A and Model M, hardware v1.0 to v1.3. The CAN channel layout also applies to Model UB. This manual does not describe the Model UB power system.
To check the model and version of your robot, see [Hardware Versions](../sdk/models/hardware-versions.md).
:::

## Power System

<img :src="$withBase('/images/hardware/electronical_part/power-system1.png')" alt="Power flows from the battery in the mobile base up through the torso to the body and down both arms." class="center white-bg" style="width:200px">

### Input Source

- RB-Y1 runs on its battery (see [Battery](battery.md)). The battery connects to the PDU through an XT60 inlet.
- Do not power the robot from another DC supply (for example an SMPS) instead of the battery unless the support team has approved it for your robot. <!-- OWNER-CHECK(Q7): is SMPS input still supported, and with which back-EMF protection device and supply rating -->
- A motor that slows down feeds energy back into the supply. Without a **back-EMF** protection device, the voltage spikes can damage the supply or the robot.

### Power Distribution

- Power cables run inside the lower body, so little wiring is visible.
- From there, power goes to each part of the body.
- The internal routing also protects the cables.

### Supply Voltages

The PDU (Power Distribution Unit) converts the battery voltage with five DC-DC converters and switches the outputs below.

```mermaid
graph LR
    BAT["Battery"] --> PDU["PDU<br/>5 DC-DC converters"]
    PDU -->|"12 V"| RPC["Robot PC (RPC)"]
    PDU -->|"19 V"| UPC["User PC (UPC)"]
    PDU -->|"5v, 12v, 24v rails"| EXT["Backpack EXT POWER outputs"]
    PDU -->|"12v rail"| LEAD["Leader arm (option)"]
    PDU -->|"48v rail"| SCB["SCB (some robots)"]
    SCB --> TB["Terminal board<br/>4 fuses, 15 A each"]
    PDU -.->|"48v rail, robots without SCB"| TB
    TB --> RA["Right arm"]
    TB --> LA["Left arm"]
    TB --> TO["Torso"]
    TB --> WH["Wheels"]
```

| Output | Feeds | Turned on and off by |
| --- | --- | --- |
| 12 V | Robot PC (RPC) | The RPC power button on the backpack |
| 19 V | User PC (UPC) | The UPC power button on the backpack |
| `5v`, `12v`, `24v` power rails | The EXT POWER outputs on the backpack (see [Backpack](#backpack)). The `12v` rail also feeds the [leader arm](../options/leader_arm.md) through the **U-PC M/ARM** port. | The Web UI **Powers** card, or `power_on()` / `power_off()` in the SDK |
| `48v` power rail | The joints, through the SCB (if fitted) and the terminal board | The Web UI **Powers** card or the SDK; the E-Stop cuts it in hardware |

<!-- OWNER-CHECK(Q8): confirm that the backpack EXT POWER 5 V / 12 V / 24 V outputs are switched by the 5v / 12v / 24v power rails -->

The RPC and UPC supplies are not power rails. The Web UI and the SDK cannot turn them off, and the E-Stop does not cut them.
By default a Major Fault turns off every power rail, including the EXT POWER outputs and the leader arm supply (parameter `major_fault_power_off_target`).
Turning a power rail on or off while the Control Manager is enabled causes a Major Fault (see [Disable the Control Manager Before Changing the Power State](../precautions/power_and_battery.md#disable-the-control-manager-before-changing-the-power-state)).

### Shutdown Methods

How the E-Stop works depends on whether the robot has a Safety Control Board (SCB). For robots with an SCB, see [Shutdown Methods (SCB Installed)](#shutdown-methods-scb-installed).

#### Robots without SCB

- **E-Stop button (EMO)**
   - A physical emergency switch on the backpack that cuts the 48 V power to the joints.
   - Keep it within reach while the robot operates.

- **Remote E-Stop** (wireless remote controller)
   - Works like the E-Stop button. Use button 1. <!-- OWNER-CHECK(Q23): confirm which Remote E-Stop button cuts the 48 V power and how it is marked -->

::: info Note
Both the E-Stop button (EMO) and the Remote E-Stop cut off the 48 V power from the PDU to the terminal board, which feeds the joints. This is a hardware-level shutdown.
The robot PC (RPC) keeps running, so the Web UI and the SDK stay connected and report the E-Stop as pressed.
The **ESTOP** button in the Web UI is not one of these. It is a software stop that needs the network connection (see [The Web UI Stop Buttons Are Not an E-Stop](../precautions/control_and_system.md#the-web-ui-stop-buttons-are-not-an-e-stop)).
:::

::: warning CAUTION
When the 48 V power is cut, the brakes engage on the torso and arm joints that have brakes.
`right_arm_6`, `left_arm_6` and the wheels have no brakes. On v1.0 and v1.1, `head_0` and `head_1` also have no brakes.
These joints can move under load after an E-Stop: the wrists and the head can turn, and the mobile base can roll on a slope.
See [E-Stop Basics](../getting-started/estop-basics.md#what-happens-when-the-estop-is-pressed).
:::

::: info NOTICE
You can also disconnect the input power behind the front cover (see [Disconnect the Battery for Long-Term Storage](../precautions/power_and_battery.md#disconnect-the-battery-for-long-term-storage)).
Use this for packing or long-term storage.
It cuts all power at once. Shut down in the normal order first (see [Shutdown Order](../precautions/power_and_battery.md#shutdown-order)).
:::

### Power System (SCB Installed)

Some RB-Y1 robots have a Safety Control Board (SCB) between the PDU and the terminal board. <!-- OWNER-CHECK(Q7): which robot versions and regions ship with an SCB, and how a customer can tell -->
The SCB handles the safety-related power control, including the E-Stop button.

The robot power system is structured as follows:

- **Battery → PDU → SCB → Terminal Board → Each Module**

The robot software detects the SCB by itself. When an SCB is present, the robot software reads the E-Stop state from the SCB and engages the brakes when the E-Stop is pressed.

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
   - When button 1 on the Remote E-Stop is pressed: <!-- OWNER-CHECK(Q23): same as the Remote E-Stop button above -->
      - The receiver receives and validates the signal.
      - The PDU cuts the 48 V power supplied to the SCB.
      - As a result, the joints behind the SCB and the terminal board lose their 48 V power. The robot PC (RPC) keeps running.

<img :src="$withBase('/images/hardware/electronical_part/remote_control_shutdown.png')" alt="Remote E-Stop shutdown with SCB: the PDU cuts the 48 V supply to the SCB" class="center rounded-img" style="width:600px">

### E-Stop State and the Remote Receiver

- The receiver of the Remote E-Stop is inside the backpack and connects to the PDU (the PDU connector is labelled REMOCON).
- The robot reports one E-Stop state: the **EMO** card on the Web UI **Dashboard**, and `emo_states` in the SDK robot state. It does not tell which E-Stop was pressed.
- Without an SCB, the state comes from the PDU.
- With an SCB, the state comes from the SCB. A Remote E-Stop press may then not show on the **EMO** card. It can show only as the `48v` power rail turning off. <!-- OWNER-CHECK(Q7): does the SCB report a Remote E-Stop press in its E-Stop state, and does the PDU report it on robots without an SCB -->
- After any work inside the backpack, test the E-Stop button and the Remote E-Stop before you use the robot. Turn the 48 V power on, press each E-Stop in turn, and check that the 48 V power goes off. Then release it and recover (see [Recovering after an E-Stop](../getting-started/estop-basics.md#recovering-after-an-estop)).

---
### Backpack

The backpack holds the robot's control unit and its external connections.

<img :src="$withBase('/images/hardware/electrical_part/01-backpack-panel.webp')" alt="Backpack panel drawing with the left and right arm bypass terminals, the external power terminals, the user PC ports, the leader arm port, the power and hotspot buttons, the antennas and the E-Stop button." class="center white-bg" style="width:800px">

- **Terminal blocks** on top of the panel:
  - **L-ARM BYPASS**: the bypass lines `BP0` to `BP5` of the left tool flange, and `UPC DP` / `UPC DN`.
  - **R-ARM BYPASS**: the same for the right tool flange.
  - **EXT POWER**: `+5V`, `+12V` and `+24V` outputs, each with a `GND` terminal.
- **User PC (UPC) ports**: 1 HDMI port, 2 USB 3.2 ports and 2 Ethernet ports (one 1 Gbit/s, one 10 Gbit/s), all connected to the UPC. <!-- OWNER-CHECK(Q8): which Ethernet jack is 10 GbE and which 1 GbE, which NIC is the internal RPC link, which port the GMSL kit removes, and what the UPC DP / UPC DN terminals carry -->
- **U-PC M/ARM** port: the MOCO cable port for the leader arm (see [Leader Arm](../options/leader_arm.md)).
- **Buttons**: **R-PC ON/OFF** (robot PC power), **U-PC ON/OFF** (user PC power) and **R-PC HOTSPOT** (turns on the RPC hotspot Wi-Fi).
- **E-Stop button (EMO)** on the side, and two **antennas**.

For the tool flange end of the bypass lines, see [Tool Flange Connection](#tool-flange-connection).

#### External Power Specifications

| Voltage |	Current Capacity |
| ------- | ---------------- |
| 24V     |	8A               |
| 12V     |	8A               |
| 5V      |	8A               |

<!-- OWNER-CHECK(Q8): is 8 A the limit of each EXT POWER output or of all three together -->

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
The RPC (UP Xtreme i12) gets 12 V from a DC-DC converter in the PDU. Its power button (**R-PC ON/OFF**) is on the backpack panel. A 4-channel M.2 CAN module in the RPC connects it to the joints (see [Communication System Overview [CAN]](#communication-system-overview-can)).

#### User PC (UPC)
The UPC (Jetson AGX Orin) can be replaced with another PC if necessary. It gets 19 V from a DC-DC converter in the PDU. Its power button (**U-PC ON/OFF**) is on the backpack panel. The UPC controls the gripper; connect the communication module that matches your gripper (see [Gripper](../options/gripper.md)).

---
### PDU (Power Distribution Unit)

The PDU sits inside the backpack. It switches the power rails, holds the five DC-DC converters that supply the RPC, the UPC and the power rails, and reports the battery voltage and current, the power rail states and the E-Stop state to the robot software over CAN (`can3`).

The PDU has about 20 connectors. Incorrect wiring can make the robot malfunction. Do not disconnect or rewire PDU connectors; PDU work is done by Rainbow Robotics service.

::: warning CAUTION
The DC-DC converters on the PDU get hot during operation and can burn your skin.

- Do not touch the DC-DC converters while the power is on.
- After power off, let them cool down before you work near the PDU.
:::

<img :src="$withBase('/images/hardware/electronical_part/pdu.png')" alt="Power Distribution Unit (PDU) board" class="center rounded-img" style="width:400px">

---
### Terminal Board and Fuse Information

The terminal board passes the 48 V power and the CAN lines on to the four joint groups. Each group has its own fuse, so the board holds four fuses:

- Fuse type: 5 × 20 mm
- Rating: 15 A, the same for all four fuses

The legend printed on the board shows which fuse protects which group:

| Board label | Joint group |
| --- | --- |
| R-ARM | Right arm |
| L-ARM | Left arm |
| LEG | Torso (`torso_0` to `torso_5`) |
| WHEEL | Wheels |

Fuse replacement is a service task. If the joints of one group get no power while the other groups work, contact the support team.

<img :src="$withBase('/images/hardware/electronical_part/terminal-fuse.png')" alt="The four 15 A fuses on the terminal board and the legend that assigns them to the right arm, left arm, torso and wheels." class="center white-bg" style="width:400px">

---
### Cable Connection Board

This board manages the power and signal connections between the robot's modules.

<img :src="$withBase('/images/hardware/electronical_part/cable-connection-board.png')" alt="Cable connection board" class="center white-bg" style="width:600px">

---
### Tool Flange Connection

On v1.0 – v1.2 each tool flange has two connectors. Connector A carries the six bypass lines to the backpack terminal block and the 12/24 V tool output; Connector B carries the arm CAN bus, which is reserved for the robot: do not connect your devices to its CAN pins.
For the pinout, the tool mounting interface, the tool output voltage, the Direct Teaching Button and the wrist F/T sensor, see [Tool Flange & Wrist F/T Sensor](tool-flange.md).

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
Older documents and comments in the robot software number the same channels CH1 to CH4 (CH1 = `can0`, CH2 = `can1`, CH3 = `can2`, CH4 = `can3`). The Linux interface names on the RPC are `can0` to `can3`.

Data:

- The motor drivers send their status and the joint encoder values over CAN.

Command flow:

- Your program on the UPC sends commands to the RPC over **Ethernet**.
- The RPC processes the commands and drives the joints over CAN.

```mermaid
%%{init: {"htmlLabels": false, "flowchart": {"htmlLabels": false}}}%%
graph LR
    UPC["User PC (UPC)"] -->|"Ethernet"| RPC["Robot PC (RPC)<br/>M.2 CAN module<br/>4 channels"]
    RPC --> PDU["PDU"]
    PDU --> TB["Terminal board"]
    TB -->|"can0"| RA["Right arm joints<br/>right tool flange<br/>right F/T sensor"]
    TB -->|"can1"| LA["Left arm joints<br/>left tool flange<br/>left F/T sensor"]
    TB -->|"can2"| TO["Torso joints"]
    TB -->|"can3"| WH["Wheels<br/>head joints<br/>(v1.2 and later)"]
```

The four CAN channels run from the RPC through the PDU and the terminal board to the joint groups. The PDU and the SCB are nodes on `can3`.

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

#### Cable Types

| Link | Cable |
| --- | --- |
| UPC to RPC | LAN, 8-pin, UTP CAT6A |
| RPC to mobile base | LAN, 4-pin, UTP CAT5e, through a 4-pin bypass cable and board in the torso |
| Backpack to each tool flange (bypass) | 3-pair UTP cable (6 lines), through a 6-pin bypass cable and board in each arm |
| RPC to joints | CAN, 4 channels, through the PDU and the terminal board (see [Communication System Overview [CAN]](#communication-system-overview-can)) |

<!-- OWNER-CHECK(Q24): confirm which cable (8-pin CAT6A, 4-pin CAT5e, 3-pair UTP) serves which link -->

Verified against: rby1 core 670f086 (same in v0.11.0) `README.md`, `core/robots/rby1a/robot_hardware.h` (CH1-CH4 comment), `core/robots/rby1a/robot_hardware.cpp` (CAN devices, power rails `5v`/`12v`/`24v`/`48v`, one EMO, SCB detection, SCB EMO replaces the PDU EMO, `48v` state from the SCB output voltage, brakes), `core/robots/rby1a/robot_app.cpp` and `core/robots/rby1a/parameters.h` (Major Fault powers off `48v` plus `major_fault_power_off_target`, default `.*`), `core/control/control_manager.cpp` (power rail change while enabled is a Major Fault), `core/robots/rby1m/robot_hardware.cpp`, `core/robots/rby1ub/robot_hardware.cpp`, `core/hardware/driver/pdu.cpp`, `core/hardware/driver/scb.cpp`, `rby1-web/rby1-frontend/src/components/DashboardComponents/RpcStatusCards.vue`; rby1-sdk v0.10.2 `protos/rb/api/robot_state.proto`, `examples/python/20_leader_arm_state_check.py` (leader arm on `12v`), no LiDAR handling. Hardware facts that code cannot show (RPC 12 V and UPC 19 V supplies, five DC-DC converters, four 15 A fuses and their groups, backpack panel, cable types, REMOCON connector) come from the RB-Y1 hardware training deck (2026-07), slides 18-22 and 25-27 (leader arm on PDU 12 V, slide 18; Remote E-Stop button 1, slide 20), and the quick start guide, slide 16 (HDMI, two USB 3.2 and two Ethernet ports, all on the UPC).
