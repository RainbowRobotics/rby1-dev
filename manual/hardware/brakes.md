# Brakes and Manual Brake Release

Most RB-Y1 joints have a brake that holds the joint when its motor has no power.
This page shows which joints have a brake, how the brake works, and how to release it with a button on the robot, in the Web UI or with the SDK.

::: info Applies to
Model A (v1.0 – v1.2), Model M (v1.0 – v1.3) and Model UB. The software release applies to robot software 0.11.x (Web UI) and rby1-sdk 0.10.2.
The brake mechanism and the release buttons are shown for Model A and Model M.
To check the model and version of your robot, see [Hardware Versions](../sdk/models/hardware-versions.md).
:::

::: danger WARNING
A released joint is not held. The links above it can fall under gravity at once, and a released torso joint can make the robot tip over. This can cause serious injury.

- Support the links above the joint before you release its brake. Use two people for the torso joints and for `right_arm_0` – `right_arm_2` and `left_arm_0` – `left_arm_2`.
- Release only the joint you need to move, and keep your body out of the path of the links.
- Engage the brake again before you let go of the links, and before you turn the servo on.
:::

## Joints with a Brake

| Joint | Model A | Model M | Model UB |
| --- | --- | --- | --- |
| Wheel joints | No | No | No wheel joints |
| `torso_0` – `torso_4` | Yes | Yes | Not on this model |
| `torso_hp` | Not on this model | Not on this model | Yes |
| `torso_5` | Yes | Yes | Yes |
| `right_arm_0` – `right_arm_5`, `left_arm_0` – `left_arm_5` | Yes | Yes | Yes |
| `right_arm_6`, `left_arm_6` | No | No | No |
| `head_0`, `head_1` | v1.0, v1.1: No<br>v1.2: Yes | v1.0, v1.1: No<br>v1.2, v1.3: Yes | No |

Joints without a brake are not held after an E-Stop, a power off or a servo off. See [Joints Without a Brake](../precautions/operation.md#joints-without-a-brake).

Your program can read the same list from the robot. `has_brake` is set per model and hardware version in the robot software; it is not read from the joints. In the simulator, `has_brake` is `False` for every joint.

```python
import rby1_sdk as rby

robot = rby.create_robot("192.168.30.1:50051", "a")  # your address and model
robot.connect()
for joint in robot.get_robot_info().joint_infos:
    print(joint.name, joint.has_brake)
```

The SDK example [`08_check_firmware_version.py`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/08_check_firmware_version.py) prints the same flags.

## How the Brake Works

The brake sits inside the joint actuator, together with the motor, the gear and the encoders (see [Motor Driver](motor_driver.md#actuator-system-overview)).
It is a mechanical latch: a pawl locks a ratchet on the rotating part of the joint, and electromagnetic solenoids move the pawl.

- **Without power, the brake is on.** The pawl stays in the ratchet and the joint cannot turn.
- **With power, the joint drive can release the brake:** the solenoids move the pawl out of the ratchet.
- **The brake button releases it by hand.** It moves the pawl out of the ratchet without power.

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/hardware/brakes/01-brake-engaged.png')" alt="Front view of a dual-latch brake with the brake on, with markers on a solenoid, a pawl, the ratchet and the brake button." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/hardware/brakes/02-brake-released.png')" alt="Front view of the same dual-latch brake with the brake off and the pawls moved out of the ratchet." class="white-bg">

</div>

</div>

Left: brake on. Right: brake off.

1. Solenoid (one of two)
2. Pawl (one of two)
3. Ratchet
4. Brake button

There are two kinds of brake. The drawings above show a dual-latch brake.
The table shows the torso and arm actuators of v1.0 – v1.2 robots.

| Brake | Joints |
| --- | --- |
| Dual latch (two solenoids) | `torso_0` – `torso_5`, `right_arm_0` – `right_arm_3`, `left_arm_0` – `left_arm_3` |
| Single latch | `right_arm_4`, `right_arm_5`, `left_arm_4`, `left_arm_5` |
| No brake | `right_arm_6`, `left_arm_6` |

The latch type of `head_0`, `head_1`, `torso_hp` (Model UB) and the v1.3 wrist is not given here. <!-- OWNER-CHECK(Q11): latch type of head_0/head_1, Model UB torso_hp and the Model M v1.3 wrist (yaw-pitch-roll) -->

## When the Brakes Engage

- **Power off or power loss.** When the 48 V power to the joints goes off, for example with the E-Stop button, the brakes engage because they need power to stay released.
  On robots with a [Safety Control Board (SCB)](electrical_part.md#power-system-scb-installed), the robot software also commands the brakes of the torso, arm and (from v1.2) head joints to engage when the E-Stop is pressed.
- **Servo off.** When you turn a servo off, the robot software engages the brake of that joint.
- **Soft stop.** If the parameter [`soft_stop_enabled`](../sdk/controllers/generated/parameter.md#soft_stop_enabled) is `1`, a software request to turn off the 48 V power first engages the brakes, then turns the power off.

## Brake Release Buttons

Some joints have a brake release button for emergencies and maintenance.
The button releases the brake mechanically, so it works with the power off.
Use it only while the servo of that joint is off, for example to move a joint back into its range when the Control Manager cannot be enabled (see the [FAQ](../sdk/troubleshooting/faq.md)).

The photos show the button locations on a Model A or Model M robot. <!-- OWNER-CHECK(Q11): confirm the brake release button locations by real joint name, on the left and the right arm (deck QSG s27-29 labels "torso 1", "torso 2", "arm 0", "arm 1", "arm 2", "arm 3", "head 1" were read as torso_1, torso_2, *_arm_0 ... *_arm_3, head_1), whether both arms have the same buttons, and that no other joint has one. -->

| Marker | Joint | Where |
| --- | --- | --- |
| 1 | `torso_1` | Low on the torso, on the lower edge of the link just above the joint |
| 2 | `torso_2` | Front of the torso, at the bottom of the joint housing |
| — | `right_arm_0`, `left_arm_0` | Inside the chest, behind the chest cover |
| 3 | `right_arm_1`, `left_arm_1` | Top of the shoulder |
| — | `right_arm_2`, `left_arm_2` | Upper arm, just below the shoulder |
| 4 | `right_arm_3`, `left_arm_3` | Side of the elbow |
| 5 | `head_1` | Side of the head, behind an opening in the cover (v1.2 and later) |

If a joint with a brake is not in this table, release its brake in software. Do not remove covers to reach a button; if you need to move `right_arm_0` or `left_arm_0` by hand, contact the support team.

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/hardware/brakes/03-button-torso-1.webp')" alt="Lower torso joint seen from floor level, with marker 1 next to the brake release button." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/hardware/brakes/04-button-torso-2.webp')" alt="Front of the torso, with marker 2 next to the brake release button at the bottom of the joint housing." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/hardware/brakes/05-button-shoulder.webp')" alt="Shoulder of one arm, with marker 3 next to the brake release button on top of the shoulder." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/hardware/brakes/06-button-elbow.webp')" alt="Elbow of one arm, with marker 4 next to the slot of the brake release button on its side." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/hardware/brakes/07-button-head.webp')" alt="Head of a v1.2 robot, with marker 5 next to the opening in the side cover that gives access to the brake release button." class="white-bg">

</div>

</div>

### Release a Brake with the Button

1. Make sure that the servo of the joint is off, or that the power is off.
2. Hold the links above the joint firmly, with a second person for `torso_0` – `torso_5`, `right_arm_0` – `right_arm_2` and `left_arm_0` – `left_arm_2`.
3. Press and hold the brake release button.
4. Move the joint slowly by hand while you keep holding the button.
5. Let go of the button, and check that the joint is held before you let go of the links.

::: danger WARNING
A button that stays pressed keeps the brake released, so the joint is not held when the power goes off.

- Make sure that nothing presses on a brake release button: no cable ties, Velcro straps, covers, tape or cables.
- Check this after you mount anything on the robot.
:::

## Release a Brake in Software

Release a brake in software only with the power on and the servo of the joint off. The joint drive needs power to move the pawl, and only the Web UI checks the servo state.

### Web UI

1. In the **Control Panel**, turn on the power in the **Powers** card. Keep the servos of the joints you want to release off.
2. Support the links above the joints.
3. In the **Brake** card, select the joints and press **RELEASE**.
4. The **Release brakes?** dialog lists the joints. Press **RELEASE** to confirm.
5. Move the joints by hand, then select them again and press **ENGAGE**.
6. Check that each joint is held before you let go of the links. The Web UI does not report a refused command, so if a joint still moves, press **ENGAGE** again for that joint.

The **Brake** card refuses both **RELEASE** and **ENGAGE** if the servo of any selected joint is on. It then shows `Servo is on for: ...`.
The joint list also contains joints that have no brake to release (see the [table](#joints-with-a-brake)). See also [Web UI](../software/web-ui.md#control-panel).

::: info Differences in robot software 0.10.x
The 0.10.x Web UI has no confirmation dialog and no servo check: **RELEASE** sends the command at once.
:::

### SDK

`robot.brake_release(name)` and `robot.brake_engage(name)` take a regular expression that must match the whole joint name.
The robot software runs these commands without any check: read the warning in [Releasing the Torso Brakes](../precautions/operation.md#releasing-the-torso-brakes) before you use them.

```python
import time

import rby1_sdk as rby

robot = rby.create_robot("192.168.30.1:50051", "a")  # your address and model
if not robot.connect():
    raise SystemExit("Cannot connect to the robot")

joint = "right_arm_5"
info = robot.get_robot_info()
if not any(j.name == joint and j.has_brake for j in info.joint_infos):
    raise SystemExit(f"{joint} has no brake")
if not robot.is_power_on("48v"):
    raise SystemExit("Turn the 48 V power on first")
if robot.is_servo_on(joint):
    raise SystemExit(f"Turn the servo of {joint} off first")

# Nothing in the robot software checks that the link is supported.
if not robot.brake_release(joint):
    raise SystemExit("The robot refused the command; another joint command may still be running")
input("Move the joint by hand, then press Enter to engage the brake. ")
# Engage can be refused while another joint command runs; keep holding the link until it succeeds.
while not robot.brake_engage(joint):
    print("Engage failed; keep supporting the link")
    time.sleep(0.5)
print(f"Brake of {joint} engaged")
```

Only one joint command (servo on, servo off, brake release or engage) runs at a time. A call made while another one is still running returns `False`.
The SDK example [`36_brake_test.py`](https://github.com/RainbowRobotics/rby1-sdk/blob/v0.10.2/examples/python/36_brake_test.py) releases the brake of one joint and engages it again after a short wait.

Verified against: rby1 core dev 670f086 and v0.11.0 `core/robots/rby1a/robot_hardware.cpp`, `core/robots/rby1m/robot_hardware.cpp`, `core/robots/rby1ub/robot_hardware.cpp` (`GetJointInfo` brake flags per model and version, `ExecuteJointCommand`, `ServoOff`, soft stop sequence, E-Stop handling with an SCB), `core/robots/robot_simulation_base.h`, `core/service/service.cpp` (`JointCommand`, `GetRobotInfo`), `core/hardware/driver/rbmotor.cpp` (`ControlBrake`), `rby1-web/rby1-frontend/src/components/ControlComponents/Break.vue`, `rby1-web/rby1-frontend/src/pages/control-pannel.vue` (and v0.10.7 `Break.vue`); rby1-sdk v0.10.2 `include/rby1-sdk/model.h`, `include/rby1-sdk/robot_info.h`, `src/robot.cpp` (`BrakeRelease`, `BrakeEngage`, `IsServoOn`, `IsPowerOn`), `python/robot.cpp`, `python/robot_info.cpp`, `examples/python/36_brake_test.py`. Brake mechanism, latch types of the v1.0 – v1.2 torso and arm actuators and that the button works without power: RBY1_Hardware.pptx (260720) slides 10 – 11. Button locations and the button procedure: RBY1_Quick_Start_Guide.pptx (260720) slides 27 – 29; these were not checked against code.
