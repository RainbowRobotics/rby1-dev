# E‑Stop Basics

Read this page before you power the robot on for the first time. The next pages power the robot,
enable its servos and move it.

::: info Applies to
Model A v1.0 to v1.2 and Model M v1.0 to v1.3, with robot software 0.11.x. Differences between versions are noted in the text.
:::

## Ways to stop the robot

| Control | What it does | Depends on the network |
| --- | --- | --- |
| **E-Stop button (EMO)** on the robot | Cuts the 48 V power to the actuators in hardware | No |
| **Remote E-Stop** (wireless remote controller), button 1 <!-- OWNER-CHECK(Q23): confirm that button 1 is the E-Stop button on every shipped Remote E-Stop --> | Same as the E-Stop button | No |
| Web UI **ESTOP** (top bar) | Software stop: cancels the running command, then sends a power-off command for all power rails | Yes |
| Web UI **CANCEL CONTROL** (top bar), or `robot.cancel_control()` in the SDK | Cancels the running command. The power stays on; the robot holds its position while the Control Manager is enabled. The command does not resume. | Yes |

::: danger WARNING
The package includes an E-Stop button and a remote controller. Both cut the power in hardware.
For details, see [Shutdown Methods](../hardware/electrical_part.md#shutdown-methods).

The Web UI **ESTOP** button is not an emergency stop: it only works while your PC, the network and the robot
software respond. Always keep the E-Stop button or the remote controller within reach.
:::

## E-Stop button and Remote E-Stop

The **E-Stop button** (labelled EMERGENCY STOP) is on the right side of the backpack, below the status display.
Press it to stop the robot. It stays pressed in until you release it:
turn the red cap clockwise until it springs back up.

<img :src="$withBase('/images/getting-started/estop-basics/01-estop-button-location.webp')" alt="The red E-Stop button with its yellow EMERGENCY STOP ring on the right side of the backpack, below the status display." class="center white-bg" style="width:600px">

The **Remote E-Stop** is a small wireless remote controller with three numbered buttons.
Button 1 activates the E-Stop; buttons 2 and 3 have no function.
<!-- OWNER-CHECK(Q23): confirm the button numbering (button 1 = E-Stop, buttons 2 and 3 not assigned) for all shipped Remote E-Stops -->
Keep it within reach whenever the robot is powered.

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/getting-started/remote_emo.jpg')" alt="Remote E-Stop (wireless remote controller)" class="white-bg">

</div>

<div>

<img :src="$withBase('/images/getting-started/emo.jpg')" alt="E-Stop button" class="white-bg">

</div>

</div>

## Before the first power‑on

- Keep the E‑Stop button or the remote controller in your hand during all first tests.
- Check that the E‑Stop button is released (turn it clockwise until it springs up) before you power on.
- Clear the space around the robot: the zero‑pose motion moves the torso and both arms.
- After the first power‑on, press the E‑Stop once and check that the robot stops, before any teleoperation,
  SDK control or navigation. [First Motion](first-motion.md#3-test-the-e-stop) shows how.

See also [Safety](../precautions/index.md) and [Shutdown Methods](../hardware/electrical_part.md#shutdown-methods).

## What happens when the E‑Stop is pressed

- The 48 V power to the actuators is cut. The robot PC (RPC) keeps running, so the Web UI and the SDK stay connected.
- The brakes engage on the torso and arm joints that have brakes.
- `right_arm_6`, `left_arm_6` and the wheels have **no brakes**. On v1.0 and v1.1, `head_0` and `head_1`
  also have no brakes (from v1.2 the head joints have brakes). The wrists and the head can turn under load,
  and the mobile base can roll on a slope. See the brake tables in [Model A](../sdk/models/generated/model_a.md)
  and [Model M](../sdk/models/generated/model_m.md).
- If the Control Manager was enabled, it goes to **Major Fault**.
- The robot state reports the E‑Stop as pressed (`emo_states` in the SDK robot state, the **EMO** card in the Web UI).
- While the E‑Stop is pressed, power on fails: the Web UI system bar shows **Power** in orange and the log shows
  `EMO Error: Please check EMO Switch`.

## Recovering after an E‑Stop

1. Make sure the cause of the stop is removed and the area around the robot is clear.
2. Release the E‑Stop button: turn it clockwise until it springs up.
   If you stopped the robot with the Remote E‑Stop, also reset the Remote E‑Stop.
   <!-- OWNER-CHECK(Q23): how to reset after a Remote E-Stop stop (latching or momentary?); replace the line above with the exact reset action -->
3. In the Web UI, turn the power on again. If power on fails with `EMO Error: Please check EMO Switch` in the log,
   or the `48v` power rail does not turn on, an E‑Stop is still active: check both the E‑Stop button and the
   Remote E‑Stop. If the stop does not clear, contact support.
4. Enable the servos again.
5. Enable the Control Manager. If its state shows **Fault**, press **Control Reset** first, then **Control Enable**.

---

Verified against: robot software (core) v0.11.0 E-Stop and Control Manager behavior, Web UI v0.11.0 top bar,
**Unpacking** steps and status cards; [Model A](../sdk/models/generated/model_a.md) and
[Model M](../sdk/models/generated/model_m.md) (joints without brakes).
Not checkable in code, from the RB-Y1 Quick Start Guide (260720) slide 14 (E-Stop button on the right side of the backpack,
released by turning clockwise; Remote E-Stop buttons) and the RB-Y1 Hardware training deck (260720) slide 20
(Remote E-Stop button 1, E-Stop button on the side of the backpack).
Model versions from rby1-sdk v0.10.2 `models/rby1a/urdf` (v1.0 to v1.2) and `models/rby1m/urdf` (v1.0 to v1.3).
