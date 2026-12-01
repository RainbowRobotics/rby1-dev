# Hotspot & Web UI

The simplest way to connect to the robot the first time is its **hotspot**: your laptop joins the Wi‑Fi network
of the robot PC (RPC) and opens the Web UI in a browser. In the Web UI you check the robot status,
power it on and move it to the zero pose.

::: info Applies to
Model A, Model M and Model UB with robot software (core and Web UI) 0.11.x.
The backpack panel photo and table show Model A and Model M.
<!-- OWNER-CHECK(Q8): is the backpack panel of Model UB the same (buttons, labels and UPC ports)? -->
In 0.10.x the hotspot and the steps of the **Unpacking** wizard are the same.
The **RPC Hotspot** and **UPC Network (NAT)** cards in **Settings** are new in 0.11.0.
Model UB: see the note in Step 4 of the Unpacking wizard.
:::

::: warning CAUTION
The steps below power the robot, enable its servos and move it to the zero pose.
Read [E‑Stop Basics](estop-basics.md) first, keep the E‑Stop button (EMO) or the Remote E-Stop (wireless remote controller) in your hand,
and clear the space around the robot.
:::

## Backpack panel

The buttons and the user PC (UPC) ports are on the top panel of the backpack.

<img :src="$withBase('/images/getting-started/hotspot-and-webui/01-backpack-panel.webp')" alt="Top panel of the backpack with the R-PC ON/OFF, R-PC HOTSPOT and U-PC ON/OFF buttons and the HDMI, USB and Ethernet ports of the UPC, marked 1 to 7." class="center white-bg" style="width:600px">

| No. | Label on the panel | Function |
| --- | --- | --- |
| 1 | **R-PC ON/OFF** | Power button of the robot PC (RPC), which runs the robot software and the Web UI |
| 2 | **R-PC HOTSPOT** | Starts the RPC hotspot (see [Connect to the hotspot](#connect-to-the-hotspot)) |
| 3 | **U-PC ON/OFF** | Power button of the user PC (UPC), which runs your programs |
| 4 | HDMI | Monitor output of the UPC |
| 5 | USB 3.2 (2 ports) | Keyboard, mouse or other USB devices for the UPC |
| 6, 7 | Ethernet (2 ports) | Network ports of the UPC: one 1 Gbit/s port and one 10 Gbit/s port <!-- OWNER-CHECK(Q8): which of the two Ethernet ports is 1 Gbit/s and which is 10 Gbit/s, and whether both connect to the UPC (hardware/electrical_part.md says only one is a UPC port) --> |

**R-PC ON/OFF** and **R-PC HOTSPOT** are latching push buttons. Press the button once and it stays pressed in: the function is on.
Press it again and it springs back up: the function is off.
For **R-PC ON/OFF**, pressed in means the RPC is on and released means it is off.
To turn on the UPC, press **U-PC ON/OFF**.
<!-- OWNER-CHECK(Q8): is U-PC ON/OFF latching; does releasing R-PC ON/OFF or U-PC ON/OFF cut power without an OS shutdown? -->

The **U-PC M/ARM** port is for the cable of the optional leader arm
(see [Hardware Handling](../precautions/hardware_handling.md#connecting-and-disconnecting-the-moco-cable)).
This page does not describe the other controls on the panel, such as the small unlabelled button in the U-PC frame.
Do not use them unless support asks you to.
<!-- OWNER-CHECK(Q8): function of the unlabelled button in the U-PC frame and of U-PC M/ARM -->

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/getting-started/hotspot-and-webui/02-rpc-button-on.webp')" alt="The R-PC ON/OFF button pressed in and level with its ring, which means the RPC is on." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/getting-started/hotspot-and-webui/03-rpc-button-off.webp')" alt="The R-PC ON/OFF button released and standing above its ring, which means the RPC is off." class="white-bg">

</div>

</div>

## Connect to the hotspot

1. Check that the E-Stop button is released.

2. Turn on the RPC: press **R-PC ON/OFF** (1) so that it stays pressed in
   (see also [Electrical Part](../hardware/electrical_part.md#robot-pc-rpc)), and wait until it has started.

3. Press the **R-PC HOTSPOT** button (2). It stays pressed in, and the hotspot runs while it is pressed in.
   If the button is already pressed in, press it once to release it, then press it again.

   The display shows `Please wait ...`, then a QR code when the hotspot is ready.

   <div class="media-grid" style="--cols:2">

   <div>

   <img :src="$withBase('/images/safety_and_precautions/power_and_battery/hotspot_button.png')" alt="HOTSPOT button on the backpack" class="white-bg">

   </div>

   <div>

   <img :src="$withBase('/images/safety_and_precautions/power_and_battery/hotspot_qr.png')" alt="QR code on the backpack display" class="white-bg">

   </div>

   </div>

4. On your laptop or phone, scan the QR code, or join the Wi‑Fi network by hand:
   - SSID: `RBY1`
   - Password: `RBY1@@@@`

   These are the factory defaults.

   ::: info Note
   - While the hotspot runs, the RPC is disconnected from any other Wi‑Fi network.
     When you release the **R-PC HOTSPOT** button, the hotspot stops and the RPC connects to its saved Wi‑Fi network again.
   - The hotspot gives no internet access. While your laptop is on the hotspot, it is offline
     unless it has a second connection, for example a network cable.
   :::

5. Open the Web UI in a browser: `http://192.168.12.1:5173`. The dashboard shows the robot status
   (power, battery, E-Stop, joint angles and logs).

   <img :src="$withBase('/images/getting-started/webui_dashboard.png')" alt="dashboard" class="center white-bg" style="width:800px">

::: tip Change the hotspot password
Everyone who knows the default password can join the hotspot and control the robot.
After the first setup, set your own SSID and password in **Settings** → **RPC Hotspot** (robot software 0.11.0 and later).
On older versions, set the parameters `hotspot.ssid` and `hotspot.password`, for example with
`robot.set_parameter("hotspot.password", "\"<new password>\"")` in the SDK.
Use 8 to 63 characters, without spaces. The new values are used the next time the hotspot starts.
:::

## Alternative: connect through the UPC

The UPC is connected to the RPC over the robot's internal network, so you can open the Web UI on the UPC
without the hotspot or any network setup.

1. Connect a monitor to the HDMI port (4) and a keyboard and mouse to the USB ports (5).
2. Make sure that the RPC is on (**R-PC ON/OFF** pressed in), then press **U-PC ON/OFF** (3).
3. On the UPC desktop, open a web browser and go to `http://192.168.30.1:5173`.

All addresses are listed in [Network and Ports](network-and-ports.md). For more about the UPC, see [User PC (UPC)](../software/upc.md).

## Unpacking wizard

From the left menu, select **Unpacking** to open the setup wizard.

<img :src="$withBase('/images/getting-started/webui_sidebar.png')" alt="sidebar" class="center white-bg" style="width:800px">

- **Step 0**

  Unpack the robot completely and connect the charger, so the battery does not run low.

  <img :src="$withBase('/images/getting-started/webui_unpacking_step0.png')" alt="step0" class="center white-bg" style="width:800px">

- **Step 1. Turn Power On**

  Click **Power On** to supply power to the robot.
  The **Power** lamp in the system bar at the top shows the state of the robot's power rails:

  - **Light blue**: all power rails are on.
  - **Amber** (orange): some rails are on and some are off. A pressed E-Stop is one cause:
    it keeps the 48 V rail for the joints off. Release the E-Stop and try again.
  - **Red**: all power rails are off. Both lamps also stay red until the page has received the robot state,
    so check the connection if they never change.

  The **Servo** lamp uses the same colors for the joint servos (Step 2): red when none is on,
  amber when some are on, light blue when all are on.
  The Servo lamp does not check `head_0` and `head_1`. On Model M it also does not check `left_arm_5` and `left_arm_6`.
  For these joints, look at the **I** column (actuator not ready) of the joint table on the **Dashboard**.

  <img :src="$withBase('/images/getting-started/webui_unpacking_step1.png')" alt="step1" class="center white-bg" style="width:800px">

- **Step 2. Active Servo**

  Click **Servo On**. This turns on the joint motors of all joints defined in the model and starts homing.
  Wait until homing has finished before you continue.
  If some joints (for example the head or the wheels) are removed, turn on the servos only for the remaining
  joints in the **Control Panel**.

  <img :src="$withBase('/images/getting-started/webui_unpacking_step2.png')" alt="step2" class="center white-bg" style="width:800px">

- **Step 3. Enable Control Manager**

  Click **Enable(Unlimit)** so that the robot can execute commands. The state changes to **Enabled**.
  If the state shows **Fault**, press **Reset** and try again.

  ::: warning CAUTION
  The Unpacking wizard enables the Control Manager only in **Unlimit** mode.
  Unlimit skips the joint operating range check at enable time, so the Control Manager enables even when a joint
  is outside its range, as it is in the packing pose. Moving a joint that is already outside its range can still
  make the robot hit itself.
  Use it only for unpacking, and switch to the standard mode in the last step
  (see [Unlimit Mode](../precautions/control_and_system.md#unlimit-mode)).
  :::

  <img :src="$withBase('/images/getting-started/webui_unpacking_step3.png')" alt="step3" class="center white-bg" style="width:800px">

- **Step 4. Move to Zero Pose**

  Click **Zero** to send the robot to the zero pose.
  The robot moves slowly to a standing position.
  Keep the Remote E-Stop in your hand and make sure the path is clear.
  To cut the 48 V power to the joints immediately, press button 1 on the Remote E-Stop or the E-Stop button (EMO).
  <!-- OWNER-CHECK(Q23): confirm that button 1 is the E-Stop button of the Remote E-Stop on every shipped remote -->
  **CANCEL CONTROL** at the top of the screen cancels the motion without cutting the power; the motion does not resume.

  ::: info Note
  The wizard text calls this button **SOFT STOP**. The button at the top of the screen is labelled **CANCEL CONTROL**.
  :::

  ::: info Model UB
  On Model UB, **Zero** in the wizard does not move the robot in robot software 0.11.x.
  Skip it and complete **Finish** (Disable, then Enable). Then move the robot to the zero pose with **ZERO**
  on the **Samples** card of the **Control Panel** (see [Move to the Ready pose](#move-to-the-ready-pose)).
  :::

  <img :src="$withBase('/images/getting-started/webui_unpacking_step4.png')" alt="step4" class="center white-bg" style="width:800px">

- **Finish**: switch to the standard mode (required)

  The robot is still in **Unlimit** mode after Step 4.
  Press **Disable**, then press **Enable** on this page to switch the Control Manager to the standard mode,
  in which the joint operating range is checked.
  Do this before you use the SDK, teleoperation or ROS 2.

  <img :src="$withBase('/images/getting-started/webui_unpacking_step5.png')" alt="finish" class="center white-bg" style="width:800px">

### Move to the Ready pose

The wizard does not move the robot after **Finish**: it stays in the zero pose.
To start work from a lower, ready posture, you can move it to the **Ready** pose. In this pose both elbows are bent,
and on Model A and Model M the torso is also lowered:

1. Check that the Control Manager is **Enabled** in the standard mode (see **Finish** above) and that the path is clear.
   Keep the Remote E-Stop in your hand.
2. Open the **Control Panel** and press **READY** on the **Samples** card.

The move takes at least the time set with the **Minimum Time (Sec)** slider on the **Send Position** card
of the **Control Panel** (10 s by default).
The pose depends on the robot model and version. Only the joint groups whose servos are on and ready move.
**ZERO** on the same card moves the robot back to the zero pose; **PACKING** folds it into the shipping pose.

If nothing moves and no message appears, check that the **Dashboard** receives the robot state.
The buttons also do nothing if the Web UI has no preset for your robot model and version; in that case, contact support.

<img :src="$withBase('/images/getting-started/hotspot-and-webui/04-ready-pose.webp')" alt="The robot in the Ready pose, with the torso lowered and both elbows bent." class="center white-bg" style="width:400px">

## Web UI at a glance

A full description of every screen is in [Web UI](../software/web-ui.md).

| Place | Content |
| --- | --- |
| System bar (top line) | **Power**, **Servo**, **Control Manager** and **Control** states |
| Top bar | **CANCEL CONTROL** and **ESTOP** (see [E‑Stop Basics](estop-basics.md#ways-to-stop-the-robot)) |
| **Dashboard** | Uptime, CPU, memory, current, battery and E-Stop (**EMO**) cards, and the log |
| **Robot Viewer** | 3D view of the robot |
| **Control Panel** | Power, servos, brakes, Control Manager, tool flange power and simple motions |
| **Settings** | Parameters, **RPC WiFi Settings**, **RPC Hotspot**, **UPC Network (NAT)** and **Utilities** (log downloads). Some cards exist only in newer robot software. |
| **Unpacking** | The setup wizard above |

## Next

- [External Access Point](connect-external-ap.md): move the robot onto your Wi‑Fi network.
- [Network and Ports](network-and-ports.md): all addresses and ports.
- [Connection Troubleshooting](connection-troubleshooting.md) if the hotspot or the Web UI does not work.

---

Verified against: robot core v0.11.0 and v0.10.7 `core/robots/rby1a/robot_app.cpp`, `core/robots/rby1m/robot_app.cpp`
and `core/robots/rby1ub/robot_app.cpp` (hotspot button: on while pressed in, off when released;
display shows `Please wait ...`, then the QR code; station Wi‑Fi disconnected when the hotspot starts and reconnected when it stops),
`core/base/hotspot.h` (`create_ap -n`: no internet sharing), `core/base/system.h` (internal network `192.168.30.1/24`),
`core/robots/rby1a/parameters.h` (`hotspot.ssid` `RBY1`, `hotspot.password` `RBY1@@@@`),
`core/robots/rby1a/robot_hardware.cpp` and `core/robots/rby1m/robot_hardware.cpp` (power rails; a pressed E-Stop keeps the 48 V rail off);
Web UI (core v0.11.0) `UnpackingStepper.vue` (no motion after **Finish**), `ControlComponents/TemplatePosture.vue`
(**Samples** ZERO / READY / PACKING presets for Model A v1.0 to v1.2, Model M v1.0 to v1.3 and Model UB v1.0, only servo-ready groups;
without a preset or robot state the button only logs a console warning),
`composable/state.js` (Minimum Time default 10 s), `SendPosition.vue` (**Minimum Time (Sec)** slider on the **Send Position** card), `NavigatorDrawer.vue`, `SystemBar.vue` (Power and Servo lamp colors;
the Servo lamp reads only the first 22 joints), `DashboardComponents/RobotStatusTable.vue` (**I** column),
`DashboardComponents/RpcStatusCards.vue`, `pages/control-pannel.vue`, `pages/settings.vue` (v0.10.7: WiFi, Utilities and parameters only; v0.11.0 adds Hotspot and PortForward),
`SettingComponents/Hotspot.vue`, `WiFi.vue`, `PortForward.vue`, `Utilities.vue`;
`rby1-web/docker-compose.web.yaml` (Web UI on port 5173);
rby1-sdk v0.10.2 `python/robot.cpp` (`set_parameter` example for `hotspot.ssid`);
rby1-sdk v0.10.2 `include/rby1-sdk/model.h` (joint order of Model A and Model M).
Not checkable in code, from the RB-Y1 Quick Start Guide (260720): backpack panel labels and ports (slides 16, 21),
latching R-PC power button (slide 17), UPC connection steps (slide 21), Ready pose photo (slide 25, middle photo).
The **U-PC M/ARM** leader arm port is from [Hardware Handling](../precautions/hardware_handling.md).
