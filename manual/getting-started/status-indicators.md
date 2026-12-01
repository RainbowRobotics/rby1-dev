# Status Display and LED

RB-Y1 shows its state on the status display on the backpack, on the LED strip on the front of the torso and in the system bar of the Web UI.
This page explains what each one shows and what to do for each color.

::: info Applies to
Model A and Model M. Model UB runs the same display and LED software; this page does not describe where its display and LED are.
Robot software 0.11.x and Web UI 0.11.x.
:::

## Overview

| Where | What it shows | Works without a network |
| --- | --- | --- |
| [Status display](#status-display) on the backpack | Control Manager state, Wi‑Fi or hotspot, battery, time, power rails, network name and IP address, software versions, hotspot QR code | Yes |
| [Front LED](#front-led) on the torso | Control Manager state and whether all power rails are on | Yes |
| [Web UI system bar](#web-ui-system-bar) | Power, servo, Control Manager and control state, recent error messages | No |

The display and the LED are driven by the robot software on the robot PC (RPC). They show the state only while the robot software runs.

## Status display

The status display (1) is on the side of the backpack, above the E-Stop button (EMO) (2).

<img :src="$withBase('/images/getting-started/status-indicators/01-backpack-display-location.webp')" alt="Side of the backpack with the status display marked 1 above the E-Stop button marked 2." class="center white-bg" style="width:500px">

### Start-up

After you turn on the RPC, the display shows a logo for about 6 s once the robot software has started. Then it shows the status screen.
<!-- OWNER-CHECK(Q23): time from pressing the RPC power button until the status screen appears (deck says 1-2 min; not measured) -->
The status screen is updated 5 times per second.

### Status screen

<img :src="$withBase('/images/getting-started/status-indicators/02-display-areas.webp')" alt="Close-up of the status display with its areas numbered 1 to 7; the network name and IP address are blurred." class="center white-bg" style="width:450px">

This photo was taken with older robot software and with all power rails off. Your versions and colors will differ.

| No. | Area | What it shows |
| --- | --- | --- |
| 1 | Control Manager state (dot next to the logo) | White: `Idle`.<br>Blue: `Enabled`, no command runs.<br>Green: `Enabled`, a command runs or waits to start.<br>Red: `MinorFault` or `MajorFault`. |
| 2 | Network icon | Wi‑Fi icon: the RPC is connected to a Wi‑Fi network.<br>Hotspot icon: the robot hotspot runs.<br>No icon: neither. |
| 3 | Battery | Battery icon in five steps (0, 25, 50, 75 and 100 %) and the charge level in percent. |
| 4 | Time | Time (`HH:MM`, 24-hour) and weekday of the RPC clock. |
| 5 | Power rails | `5v`, `12v`, `24v` and `48v`, each with a green dot (on) or a red dot (off). The 48 V rail powers the joints. The E-Stop button cuts it. |
| 6 | Network name and IP address | Two lines of vertical text on the right edge: the name (SSID) of the Wi‑Fi network and the IP address of the RPC with its prefix length, for example `192.168.1.23/24`. Long text scrolls. Shown only while the RPC is connected to a Wi‑Fi network. |
| 7 | Versions | `RPC:` the robot software version. `SDK:` the rby1-sdk version built into the robot software, not the SDK on your PC. `-` means the version could not be read. |

Notes:

- The dot (1) does not blink, and it stays white in `Idle` even when some power rails are off (see the rail dots (5)). To tell a `MinorFault` from a `MajorFault`, use the [front LED](#front-led) or the [Web UI](#web-ui-system-bar).
- In hotspot mode the display shows no network name and no IP address. The RPC address on the hotspot is always `192.168.12.1` (see [Network and Ports](network-and-ports.md)).
- If the time is wrong, set the RPC clock with the SDK (`robot.set_system_time()`, see [Connection Troubleshooting](connection-troubleshooting.md#faq)).

### Hotspot messages

When you press the **R-PC HOTSPOT** button on the [backpack panel](hotspot-and-webui.md#backpack-panel), the display shows these messages in place of the status screen:

| Display | Meaning |
| --- | --- |
| `Please wait ...` | The hotspot is starting. The message can appear again while the robot software tries other radio settings. |
| QR code (about 5 s) | The hotspot is ready. Scan the code to join it. Then the status screen comes back with the hotspot icon. |
| `Error` (about 4 s) | The hotspot could not start. Release the **R-PC HOTSPOT** button and press it again. |

<img :src="$withBase('/images/safety_and_precautions/power_and_battery/hotspot_qr.png')" alt="QR code for the hotspot Wi-Fi on the backpack display." class="center white-bg" style="width:300px">

The QR code contains the hotspot name and password that are set on the robot. Anyone who can see the display can join the hotspot, so change the default password (see [Hotspot & Web UI](hotspot-and-webui.md)).
To show the QR code again, release the **R-PC HOTSPOT** button and press it again. This restarts the hotspot, and devices on the hotspot are disconnected.

## Front LED

The LED strip on the front of the torso shows the Control Manager state and whether all power rails are on.

<div class="media-grid" style="--cols:4">

<div>

<img :src="$withBase('/images/software/robot_main_program/led_white.jpg')" alt="Front LED strip lit white." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/software/robot_main_program/led_blue.jpg')" alt="Front LED strip lit blue." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/software/robot_main_program/led_green.jpg')" alt="Front LED strip lit green." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/software/robot_main_program/led_red.jpg')" alt="Front LED strip lit red." class="white-bg">

</div>

</div>

| Control Manager state | Front LED |
| --- | --- |
| `Idle`, all power rails on | Solid white |
| `Idle`, one or more power rails off | Blinking white |
| `Enabled`, no command running | Solid blue |
| `Enabled`, a command is running or about to start | Solid green |
| `MinorFault` | Blinking red |
| `MajorFault` | Solid red |

A blinking LED fades on and off about every 0.5 s.

A program can also set the LED color with the SDK (`set_led_color`). That color replaces the state color for the requested duration (1 s by default), and then the LED shows the state color again. While an SDK color is shown, the LED does not show the Control Manager state, faults included.

## Web UI system bar

The system bar at the top of the Web UI shows four state indicators and an error history icon. The steps that use them are in [Hotspot & Web UI](hotspot-and-webui.md#unpacking-wizard) (Step 1 and Step 2), and the screens are described in [Web UI](../software/web-ui.md#layout).

| Indicator | Red | Amber | Light blue | Grey | Green |
| --- | --- | --- | --- | --- | --- |
| **Power** lamp | No power rail is on | Some rails are on, some are off | All rails are on | — | — |
| **Servo** lamp | No joint servo is on | Some joint servos are on | All joint servos are on | — | — |
| **Control Manager** | `Major Fault` | `Minor Fault` | `Enabled` | `Idle` | — |
| **Control** | — | — | `Switching` (a command waits to start) | `Idle` (no command) | `Executing` |

Notes:

- The colors are not the same as on the LED: the Web UI shows `Enabled` in light blue, `Minor Fault` in amber and `Switching` in light blue.
- On Model A the **Servo** lamp does not check `head_0` and `head_1`. On Model M it also does not check `left_arm_5` and `left_arm_6`. For these joints, look at the **I** column of the joint table on the **Dashboard**.
- The bar is updated every 0.5 s. Until the page has received the robot state, the lamps are red and both chips show `Idle`, whatever the real state is. If the robot state stops arriving, the indicators keep their last colors; reload the page and check the connection.

### Error history

The alert icon at the right end of the system bar turns red and shows a count when the robot software logs an error. Click it to open **Error History**, which lists the most recent error messages with their time (up to 50, newest first). **Clear** empties the list.
The list holds only the errors logged while the page is open. Reloading the page empties it. For older messages, read the logs (see [Logs](connection-troubleshooting.md#logs)).

::: info Web UI 0.10.x
The error history icon is new in Web UI 0.11.0. In 0.10.x, use the log instead.
:::

## What to do

| What you see | Meaning | What to do |
| --- | --- | --- |
| LED blinking white; red `48v` dot; **Power** lamp amber | `Idle`, some power rails are off, for example after the E-Stop was pressed | Release the E-Stop (see [E‑Stop Basics](estop-basics.md)), then power on (**Power On** in the Web UI, or `robot.power_on(".*")`). |
| LED solid white; **Servo** lamp red or amber | Power is on, the servos are off or not all on | Turn on the servos, then enable the Control Manager (see [Hotspot & Web UI](hotspot-and-webui.md#unpacking-wizard), Step 2 and Step 3). |
| LED solid white and the state does not change to `Enabled` | Enabling failed | See [Enable fails](../sdk/troubleshooting/fault-diagnosis.md#enable-fails). |
| LED solid blue | Ready: `Enabled`, no command runs | Send commands. |
| LED solid green | A command runs or waits to start | Wait for it to finish, or cancel it with **CANCEL CONTROL** in the Web UI or `robot.cancel_control()`. |
| LED blinking red | `MinorFault`: a command or the hardware readiness failed. The Control Manager does not turn the power off. | Find the cause in the [error history](#error-history) or the log ([Causes of a MinorFault](../sdk/troubleshooting/fault-diagnosis.md#causes-of-a-minorfault)), then [recover](../sdk/troubleshooting/fault-diagnosis.md#recover). |
| LED solid red | `MajorFault`: the robot software turned the power off | Find the cause in the [error history](#error-history) or the log ([Causes of a MajorFault](../sdk/troubleshooting/fault-diagnosis.md#causes-of-a-majorfault)). If the E-Stop was pressed while the Control Manager was enabled, release it. Then [recover](../sdk/troubleshooting/fault-diagnosis.md#recover). |
| LED color that matches no state | A program set the LED color with `set_led_color` | Check the program. The LED shows the state again when the requested duration ends. |
| Display dark or showing only the logo; LED off | The RPC is off, or the robot software is still starting | Check that **R-PC ON/OFF** is pressed in (see [Backpack panel](hotspot-and-webui.md#backpack-panel)) and wait. If nothing changes, see [Connection Troubleshooting](connection-troubleshooting.md). |
| No network icon and no IP address on the display | The RPC is not on a Wi‑Fi network and the hotspot is off | Press the **R-PC HOTSPOT** button, or connect the RPC to your network (see [External Access Point](connect-external-ap.md)). |
| `Error` on the display after pressing **R-PC HOTSPOT** | The hotspot could not start | See [Connection Troubleshooting](connection-troubleshooting.md#cannot-join-the-hotspot). |
| Web UI indicators do not change | The page receives no robot state | See [Connection Troubleshooting](connection-troubleshooting.md#cannot-open-the-web-ui). |

::: warning CAUTION
Turning the power and the servos on and enabling the Control Manager makes the robot hold its joints with the motors. Keep the E-Stop button within reach and keep people away from the robot while you recover from a fault.
:::

---

Verified against: rby1 core dev 670f086 `core/hardware/display.cpp`, `core/hardware/display.h`, `core/robots/rby1a/robot_app.cpp` (also `rby1m`, `rby1ub`: start-up logo, hotspot messages and QR code, Wi‑Fi status), `core/robots/robot_app_base.cpp` (versions), `core/robots/*/robot_hardware.cpp` (power rail names), `core/base/system.h`, `core/modules/default_led.cpp`, `core/modules/default_led.h`, `core/hardware/led_control_mamager.cpp`; display and LED code unchanged since v0.10.7; Web UI v0.11.0 `rby1-web/rby1-frontend/src/components/SystemBar.vue` (error history added since v0.10.7), `src/composable/useRobotStateStream.js`, `src/composable/useLogStream.js`, `src/composable/logStream.js`; rby1-sdk v0.10.2 `python/robot.cpp`, `include/rby1-sdk/model.h`. Display location and photos: RB-Y1 Quick Start Guide (2026-07) slides 18-19 and RB-Y1 Hardware (2026-07) slide 13; the location was not checked against code.
