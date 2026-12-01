# Tool Flange & Wrist F/T Sensor

Each arm ends in a tool flange with a Direct Teaching Button. On v1.0 – v1.2 the tool flange also has two connectors, a switchable 12 V or 24 V tool output and a wrist force/torque (F/T) sensor.
This page explains what each part does and how your program reads and controls it.

::: info Applies to
Model A (v1.0 – v1.2), Model M (v1.0 – v1.3) and Model UB, with robot software 0.11.x and rby1-sdk 0.10.2.
The F/T sensor and the end effector differ between hardware versions; see [Versions](#versions).
To check the model and version of your robot, see [Hardware Versions](../sdk/models/hardware-versions.md).
:::

## Overview

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/hardware/tool-flange/01-wrist-v1-2.webp')" alt="Wrist of a v1.2 arm with markers on the Direct Teaching Button, the tool flange with the integrated F/T sensor, the gripper and the gripper cable." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/hardware/tool-flange/02-wrist-v1-3.webp')" alt="Wrist of a Model M v1.3 arm with markers on the Direct Teaching Button and the integrated end effector." class="white-bg">

</div>

</div>

Left: v1.2. Right: Model M v1.3.

1. **Direct Teaching Button**: hold it to guide the arm by hand (see [Direct Teaching Button](#direct-teaching-button)).
2. **Tool flange** (v1.2: with the integrated F/T sensor) or **integrated end effector** (v1.3).
3. **Gripper** (v1.2).
4. **Gripper cable** (v1.2): connects the gripper to Connector A.

Inside the tool flange is the **tool flange board**. It is a node on the CAN bus of its arm, and the robot PC (RPC) controls it.
The board switches the tool output voltage, reads the Direct Teaching Button and the digital inputs, sets the digital outputs and has an IMU (gyroscope and accelerometer).

| Arm | CAN bus on the RPC | Tool flange board CAN IDs | F/T sensor CAN IDs |
| --- | --- | --- | --- |
| Right | `can0` | `0x100` (command), `0x110`, `0x111` (data) | `0xF0` (command), `0xF1`, `0xF2` (data) |
| Left | `can1` | `0x100` (command), `0x110`, `0x111` (data) | `0xF0` (command), `0xF1`, `0xF2` (data) |

The arm CAN bus is reserved for the robot. The RPC uses it for the joint motors, the tool flange board and the F/T sensor of that arm (see [Electrical Part](electrical_part.md#communication-system-overview-can)).
Your program reads and controls the tool flange through the SDK, the Web UI or the ROS 2 driver.

## Connectors

This section applies to v1.0 – v1.2. On Model M v1.3 the end effector is integrated in the wrist, and this manual does not describe its connectors.
<!-- OWNER-CHECK(Q24): Model M v1.3 integrated end effector: does it have Connector A/B, the bypass lines and the 12/24 V tool output, and which supply voltage does it need? -->

The tool flange has two 8-pin connectors.

| Connector | Used for | Signals |
| --- | --- | --- |
| **Connector A** (RB gripper + bypass) | Your tool, for example the standard gripper | Six bypass lines `BP0` – `BP5` to the user PC (UPC) side, the 12/24 V tool output, GND |
| **Connector B** (F/T sensor + CAN) | Signals of the tool flange board | CAN of the arm bus, 5 V, two digital inputs, two digital outputs, GND |

**Connector A**

| Pin | Signal |
| --- | --- |
| 1 | `BP0` (bypass) |
| 2 | `BP1` (bypass) |
| 3 | `BP2` (bypass) |
| 4 | `BP3` (bypass) |
| 5 | 12/24 V tool output |
| 6 | `BP4` (bypass) |
| 7 | `BP5` (bypass) |
| 8 | GND |

**Connector B**

| Pin | Signal |
| --- | --- |
| 1 | Digital input B |
| 2 | Digital input A |
| 3 | 5 V |
| 4 | Digital output B |
| 5 | Digital output A |
| 6 | CAN L |
| 7 | CAN H |
| 8 | GND |

<!-- OWNER-CHECK(Q24): confirm that the Connector A/B pin tables (Hardware deck s28 drawing, labelled "1.2 Version") are valid for v1.0, v1.1 and v1.2, and what Connector B is used for on each version (the drawing labels it "F/T Sensor + CAN"; is the v1.0 separate F/T sensor connected to it?). -->

::: info NOTICE
Pins 6 and 7 of Connector B are on the CAN bus of the arm, which the joint motors of that arm also use. A device connected to these pins can disturb the communication between the RPC and the joints.
Do not connect your devices to the CAN pins of Connector B.
:::

This manual does not give the current rating of the tool output or the electrical ratings of the digital inputs and outputs.
Contact the support team before you connect a device other than the standard gripper.

```mermaid
flowchart LR
  subgraph Wrist["Tool flange (each arm)"]
    A["Connector A<br/>BP0 – BP5, 12/24 V"]
    B["Connector B<br/>CAN, 5 V, DI/DO"]
    TFB["Tool flange board"]
    FT["Wrist F/T sensor"]
  end
  TFB -- "12/24 V output" --> A
  TFB --- B
  A -- "6 bypass lines" --> T["Backpack terminal block<br/>R-ARM / L-ARM BYPASS"]
  T --> U["Your device on the UPC side"]
  TFB --- BUS["Arm CAN bus<br/>(can0 right, can1 left)"]
  FT --- BUS
  B --- BUS
  BUS --> R["RPC"]
```

### Tool Mounting Interface

Mount your tool on the face of the tool flange. The drawing shows the hole pattern, the locating pin hole and the positions of the connectors and the Direct Teaching Button.

<img :src="$withBase('/images/hardware/tool-flange/03-mounting-drawing.webp')" alt="Drawing of the tool flange showing Connector A and Connector B, the mounting face with the hole pattern, and the Teaching Button." class="center white-bg" style="width:700px">

| Feature | Specification (mm) |
| --- | --- |
| Tapped holes | 4 × M4, depth 7, on pitch circle Ø77, at 45° to the vertical centre line of the drawing |
| Helicoil holes | 4 × M6 (Helicoil insert), depth 9, on pitch circle Ø50, at 45° to the vertical centre line |
| Locating pin hole | 1 × Ø6 (tolerance +0.03 / 0), depth 5.5, on pitch circle Ø50, on the horizontal centre line on the Direct Teaching Button side |
| Connector A | On the side of the flange, on the horizontal centre line, opposite the Direct Teaching Button |
| Connector B | On the side of the flange, 30° from the vertical centre line towards Connector A (axis offset 3) |

<!-- OWNER-CHECK(Q24): the mounting interface comes from the Hardware deck s28 drawing labelled "1.2 Version": is it valid for v1.0 and v1.1, and may the drawing be published as the tool interface? -->

### Bypass Lines

The robot software does not use the bypass lines; they are for your devices.
They run inside the arm to the **R-ARM BYPASS** (right arm) or **L-ARM BYPASS** (left arm) terminal block on the backpack (see [Backpack](electrical_part.md#backpack)).
From there you wire them to your device on the UPC side, for example the RS-485 converter of the standard gripper (see [Gripper](../options/gripper.md#wiring)).
<!-- OWNER-CHECK(Q24): confirm the bypass cable roles: which terminal positions carry BP0 - BP5 and what the factory-fitted jumper wires on both terminal blocks connect. -->

### Connecting the Cable

::: info NOTICE
Forcing the tool flange connector in at the wrong angle can damage it. Align the connector with the keyway before you insert it, and do not force it.
See [Tool Flange Connector](../precautions/hardware_handling.md#tool-flange-connector) for photos.
:::

## Tool Output Voltage

The tool output on pin 5 of Connector A (v1.0 – v1.2) can be **off**, **12 V** or **24 V**. Each arm is set separately.
On Model M v1.3, ask the support team which output the integrated end effector needs before you change it.

::: info NOTICE
The standard RB gripper runs on **12 V**. Its actuator accepts at most 16 V, so a 24 V output can permanently damage it.
Set the output of that arm to 12 V before you use the gripper, and check the voltage after each power-on.
:::

- You can set the output only while the 48 V power is on. Otherwise the robot refuses the command.
- The robot software never changes the output by itself. It sends a voltage command only when you set the output.
- After the 48 V power goes off (for example after an E-Stop) and comes back, set the output again before you use your tool.
<!-- OWNER-CHECK(Q24): which output voltage does the tool flange board apply after the 48 V power comes up (off, 12 V or 24 V)? Do not state a value until confirmed. -->

### Set the Voltage

- **Web UI:** in the **Control Panel**, open the **Tool Flange Power** card (see [Web UI](../software/web-ui.md#control-panel)).
  Select **Right** and/or **Left** (both are selected by default), select **12V** or **24V**, and press **ON**. **OFF** turns the output off.
  The chips above the buttons show the output of each arm (for example `Right: 12V`).
- **Python SDK:** `robot.set_tool_flange_output_voltage("right", 12)`. Use `"left"` for the left arm. The voltage must be `0` (off), `12` or `24`.
  The call returns `False` for any other value, and also when the robot refuses the command (for example while the 48 V power is off).
- **ROS 2:** the `tool_flange_power` service sets **both** tool flanges at once (see [Services](../ros2/ros2_driver/services.md)).

::: info Note
In Web UI 0.10.x the **Tool Flange Power** card has **24V ON**, **12V ON** and **OFF** buttons instead.
:::

```python
import time

import rby1_sdk as rby

robot = rby.create_robot("192.168.30.1:50051", "a")  # your address and model
if not robot.connect():
    raise SystemExit("Robot is not connected")

if not robot.is_power_on("48v"):
    robot.power_on("48v")

ok = robot.set_tool_flange_output_voltage("right", 12)
print("command accepted:", ok)

# The state shows the voltage only after the board reports again.
time.sleep(0.5)
state = robot.get_state()
tf = state.tool_flange_right
print(tf.output_voltage, "V, report age", tf.time_since_last_update)
```

### Read the Voltage Back

`output_voltage` in the robot state is the value that the tool flange board last reported.
When the board stops reporting (for example because the 48 V power is off), the robot state keeps the last value.
Check `time_since_last_update` before you trust it.
The Web UI 0.11.x also keeps showing the last reported voltage and does not show its age. Check the voltage after each power-on.

## Direct Teaching Button

Hold the Direct Teaching Button on the tool flange to move the arm by hand.

- **One button:** the arm of that button becomes free to move.
- **Both buttons:** both arms and the torso become free to move.

While you hold a button, the robot sets the position gains of those joints to zero and keeps only the gravity torque from the robot model.
When you release the button, the gains come back and the arm holds the position where you left it.

The button works only when all these conditions are met:

- The Control Manager is **Enabled**, and no other control is running (no program is sending commands).
- All joints of that arm are enabled. For the torso, all torso joints must be enabled.
- The tool flange board is reporting (its state is less than 0.1 s old).

The robot checks the buttons every 100 ms.
If a program is already controlling the robot, the button does nothing.
While the button control runs (from the first press until shortly after you release the button), the robot refuses commands from programs for the arms and the torso.

::: warning CAUTION
The robot computes the gravity torque from its robot model. If your tool is heavier or lighter than the model, the arm can sink or rise while you hold the button.
When you press one button, hold the arm firmly with your other hand before you press it, and keep the area around the arm clear.
:::

::: danger WARNING
When you press both buttons, the torso is also released. If the model does not match the robot and its tool, the upper body can lean or sink and hit or trap you.

- Press both buttons only when you intend to move the torso. Do not press both buttons with a tool whose mass is not in the robot model.
- Keep your body out of the space under and beside the arms and torso while the buttons are pressed.
- To stop the motion, release the buttons (the position gains come back) or press the E-Stop.

See [Operation precautions](../precautions/operation.md#direct-teaching-buttons).
:::

To read the button in a program, use `switch_A` in the tool flange state (`True` while pressed).
The Web UI **Dashboard** shows it as **Pressed** or **Released** in the **FT Sensor / Tool Flange** card (see [Web UI](../software/web-ui.md#dashboard)).

## Wrist F/T Sensor

The F/T sensor measures the force and torque between the arm and the tool, along three axes each.
The robot core reads a right (`can0`) and a left (`can1`) sensor on every model and version.
When the 48 V power is on and no data has arrived for 0.5 s, the core asks the sensor to start sending again.

| Field | Type | Unit | Meaning |
| --- | --- | --- | --- |
| `ft_sensor_right.force`, `ft_sensor_left.force` | array (3) | N | Force (data step 0.02 N) |
| `ft_sensor_right.torque`, `ft_sensor_left.torque` | array (3) | N·m | Torque (data step 0.0005 N·m) |
| `ft_sensor_right.time_since_last_update`, ... | timedelta | s | Age of the last sensor data |

The fields exist on every robot, even when no sensor is fitted. They do not show that a sensor is fitted.
A sensor that sends data has a small `time_since_last_update`. Without a sensor, no data arrives and the value keeps growing.

```python
import time

import rby1_sdk as rby

robot = rby.create_robot("192.168.30.1:50051", "a")  # your address and model
if not robot.connect():
    raise SystemExit("Robot is not connected")


def on_state(state):
    ft = state.ft_sensor_right
    if ft.time_since_last_update.total_seconds() < 0.1:
        print("force [N]", ft.force, "torque [N·m]", ft.torque)
    else:
        print("no recent F/T data")


robot.start_state_update(on_state, rate=10)  # Hz
try:
    time.sleep(10)  # the callback runs only while the script is alive
finally:
    robot.stop_state_update()
```

- **Zero:** to set the zero (bias) of the sensors, use the [FT Sensor Initialization](../rpc_management_tools/ft_sensor_initialize.md) tool.
- **Web UI:** the **FT Sensor / Tool Flange** card on the **Dashboard** shows the force (N) and torque (N·m) of both arms.
- **ROS 2:** the driver publishes `tool_flange/<side>/wrench` (`geometry_msgs/WrenchStamped`) when its parameter `publish_tool_flange_state` is `true` (the default); see [Topics](../ros2/ros2_driver/topics.md).

This manual does not give the sensor axes, the measuring range or the drawings of the sensor.
<!-- OWNER-CHECK(Q13): may the F/T sensor supplier's spec, axis drawing and drawings (Hardware deck s15) be published? Until then: no axes, range or drawings. -->

## Tool Flange State

The robot state has one tool flange state per arm: `tool_flange_right` and `tool_flange_left`.

| Field | Type | Meaning |
| --- | --- | --- |
| `time_since_last_update` | timedelta | Age of the last report of the tool flange board |
| `gyro` | array (3) | Angular velocity of the tool flange IMU (rad/s) |
| `acceleration` | array (3) | Acceleration of the tool flange IMU (m/s²) |
| `switch_A` | bool | Direct Teaching Button, `True` while pressed |
| `output_voltage` | int | Tool output voltage: 0, 12 or 24 (V) |
| `digital_input_A`, `digital_input_B` | bool | Digital inputs on Connector B |
| `digital_output_A`, `digital_output_B` | bool | Digital outputs on Connector B |

To switch the digital outputs, use `robot.set_tool_flange_digital_output("right", channel, state)` with channel `0` or `1`,
or `robot.set_tool_flange_digital_output_dual("right", state_0, state_1)` to set both at once.
Both calls need the 48 V power on and return `False` when the robot refuses the command.
The SDK example [06_state_tool_flange.py](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/06_state_tool_flange.py) prints both tool flange states.
The ROS 2 driver publishes the IMU on `tool_flange/<side>/imu` when `publish_tool_flange_state` is `true` (the default; see [Topics](../ros2/ros2_driver/topics.md)).

## Versions

| | v1.0 | v1.1, v1.2 | v1.3 (Model M only) |
| --- | --- | --- | --- |
| F/T sensor | Separate F/T sensor | Integrated with the tool flange | None listed |
| End effector | Gripper on the tool flange, connected to Connector A | Gripper on the tool flange, connected to Connector A | Integrated end effector; the gripper cannot be replaced |

Model UB is built in one version and reports `v1.0`. Confirm its F/T sensor with your robot's specification or the support team.
For the other differences between versions, see [Hardware Versions](../sdk/models/hardware-versions.md).

---

Verified against: rby1 core v0.11.0 and dev 670f086 (the tool flange, F/T and default control code is the same in both) `core/hardware/driver/tool_flange.h`, `core/hardware/driver/tool_flange.cpp` (CAN IDs, IMU, switch, voltage and digital I/O decoding, voltage only updated from board reports), `core/hardware/driver/ft_sensor.h`, `core/hardware/driver/ft_sensor.cpp` (CAN IDs, force and torque data step), `core/robots/rby1a/robot_hardware.cpp`, `core/robots/rby1m/robot_hardware.cpp`, `core/robots/rby1ub/robot_hardware.cpp` (CAN buses shared with the arm motors, 48 V check, voltage command only in `ExecuteToolFlangePowerCommand`, state fields, F/T restart), `core/robots/rby1a/robot_app.cpp`, `core/robots/rby1m/robot_app.cpp`, `core/robots/rby1ub/robot_app.cpp` (`SetupDefaultControl`, priority 99), `core/modules/default_control.cpp` (joint mask of arms and torso), `core/control/impl/gravity_compensation.h` (release ramp), `core/control/control_manager.cpp` (gravity feedforward, priority check in `SetControl`), `core/service/service.cpp` (`ToolFlangePowerCommand`); Web UI v0.11.0 `rby1-web/rby1-frontend/src/components/ControlComponents/Toolflange.vue`, `rby1-web/rby1-frontend/src/components/DashboardComponents/SensorsCard.vue`; rby1-sdk v0.10.2 `src/robot.cpp` (`SetToolFlangeOutputVoltage`), `python/robot.cpp` (`send_command` priority 1), `python/robot_state.cpp`, `protos/rb/api/tool_flange.proto`, `examples/python/06_state_tool_flange.py`; rby1-ros2 `rby1_robot_manager/src/rby1_robot_manager_node.cpp` (`publish_tool_flange_state`, default `true`). Connector roles and pinout, tool mounting interface, bypass routing to the backpack, button location, version differences and the v1.3 end effector: RBY1_Hardware.pptx (260720) slides 16, 26, 27 and 28.
