# Unboxing

Check the package contents, connect the main power cable and the charger, and fit the gripper short bars before you power on the robot for the first time.
Read [E‑Stop Basics](estop-basics.md) first.

::: info Applies to
Model A and Model M. Package contents, covers and connector positions can differ by model, hardware version and order. If your robot does not match this page, contact [support](../support.md) before you open any cover.
Model UB (upper body only, no mobile base) is not covered by this page. Contact [support](../support.md) for its unboxing steps.
<!-- OWNER-CHECK(Q10): which model and hardware version the Quick Start Guide photos show, which versions (v1.0-v1.3) this page applies to, and whether Model UB needs its own unboxing steps -->
:::

## Included items

Check that the box contains the robot and the standard items below. If an item is missing or damaged, contact [support](../support.md).
<!-- OWNER-CHECK(Q10): confirm the standard package list per model and version, and that the former "2x terminal board" is the gripper short bar pair -->
<!-- OWNER-CHECK(Q10): what the backpack panel cover, cable housing and cable housing cover are for, where and when the user fits them, and which AC plug type ships per region (the photo shows a Europe-type plug) -->

1. Backpack panel cover
2. Backpack cable housing
3. Backpack cable housing cover
4. Charger (HEP-600C-48) with its DC output cable
5. AC power cable for the charger
6. Remote E-Stop (wireless remote controller)
7. Gripper short bars (two plugs, one for each arm)

<div class="media-grid" style="--cols:4">

<div>

<img :src="$withBase('/images/getting-started/unboxing/01-backpack-panel-cover.webp')" alt="Item 1, the backpack panel cover: a flat black plate with four countersunk holes." class="white-bg">

**1** Backpack panel cover

</div>

<div>

<img :src="$withBase('/images/getting-started/unboxing/02-backpack-cable-housing.webp')" alt="Item 2, the backpack cable housing: a black folded sheet-metal channel." class="white-bg">

**2** Backpack cable housing

</div>

<div>

<img :src="$withBase('/images/getting-started/unboxing/03-backpack-cable-housing-cover.webp')" alt="Item 3, the backpack cable housing cover: a black plate with three cable slots on one side." class="white-bg">

**3** Backpack cable housing cover

</div>

<div>

<img :src="$withBase('/images/getting-started/unboxing/04-charger.webp')" alt="Item 4, the HEP-600C-48 charger with its DC output cable and round DC connector." class="white-bg">

**4** Charger with DC output cable

</div>

<div>

<img :src="$withBase('/images/getting-started/unboxing/05-ac-power-cable.webp')" alt="Item 5, the black AC power cable for the charger, coiled." class="white-bg">

**5** AC power cable

</div>

<div>

<img :src="$withBase('/images/getting-started/unboxing/06-remote-estop.webp')" alt="Item 6, the Remote E-Stop: a grey wireless remote with three numbered buttons." class="white-bg">

**6** Remote E-Stop

</div>

<div>

<img :src="$withBase('/images/getting-started/unboxing/07-gripper-short-bar.webp')" alt="Item 7, the two gripper short bars: green 8-pin terminal plugs with two white jumper wires each." class="white-bg">

**7** Gripper short bars

</div>

</div>

## Packing pose

The robot ships in a compact packing pose: the body is lowered and the arms are folded inward.
This pose protects the joints during transport. It is the normal state of a new robot.

<img :src="$withBase('/images/getting-started/unboxing/08-packing-pose.webp')" alt="RB-Y1 in the packing pose, with the torso folded down over the mobile base and both arms bent at the elbows." class="center white-bg" style="width:400px">

::: info NOTICE
Do not pull or unfold the arms by hand. The robot unfolds them safely later, from the Web UI.
Most arm joints are held by brakes while the robot is off, and forcing them can damage the brakes or the gears (see [Joints Without a Brake](../precautions/operation.md#joints-without-a-brake)).

- Leave the robot in the packing pose until you run the **Unpacking** wizard in the Web UI (see [Hotspot & Web UI](hotspot-and-webui.md#unpacking-wizard)). The wizard moves the robot out of the packing pose.
:::

## Connecting the power

For shipping, the main power cable between the battery and the PDU is disconnected behind the front cover, so the battery does not discharge.
Before you operate the robot, reconnect this cable.

### Before you connect

- Press the E-Stop button.
- Check that the robot PC (RPC) and user PC (UPC) power switches are off
  (see [Electrical Part](../hardware/electrical_part.md#user-pc-upc-and-robot-pc-rpc)).
- Keep tools and metal parts away from the open connectors.

### Open front body cover

1. Remove the two M4 bolts on top of the front cover, below the head (**1** and **2** in the photo).
2. Lift the cover gently and take it off the body.

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/getting-started/unboxing/09-front-cover-bolts.webp')" alt="Front of the robot body with the two M4 front-cover bolts below the head marked 1 and 2." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/getting-started/unboxing/10-front-cover-lift.webp')" alt="The front cover tilted slightly away from the body, held by a hand at its lower edge, after the two bolts are removed." class="white-bg">

</div>

</div>

### Connect the cables

Behind the cover, the main power cable hangs loose with two yellow connector halves (**1** and **2**).

::: info NOTICE
Do not force a connector in the reverse direction. A connector forced in the wrong direction can damage the connector and the power wiring.

- If the connectors do not slide together, stop and check their shape again.
:::

::: warning CAUTION
A small spark can occur when you mate the battery connector. Push the connectors fully home in one movement.
:::

1. Check the shape of the two connector halves. They fit together in one direction only.
2. Push the connectors together firmly in one movement until they are fully engaged.

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/getting-started/unboxing/11-power-connectors-apart.webp')" alt="Open body with the main power cable pulled out and its two yellow connector halves, marked 1 and 2, not yet connected." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/getting-started/unboxing/12-power-connectors-mated.webp')" alt="The two yellow main power connectors pushed fully together behind the front cover." class="white-bg">

</div>

</div>

3. Align the front cover with the body and push it gently back into place.
4. Refit and tighten the two M4 bolts. <!-- OWNER-CHECK(Q3): tightening torque for the two M4 front-cover bolts -->

Release the E-Stop button only when you are ready to power on (see [Hotspot & Web UI](hotspot-and-webui.md)).

### Connect the charger

The robot normally runs on battery power. It can also stay powered on while the charger is connected.
Keep the charger connected during the first setup, so the battery does not run low.

::: info NOTICE
Do not force the DC plug in the reverse direction. If it does not go in easily, check the latch position and try again.
:::

Connect the charger in this order:

1. Connect the charger's DC connector to the charging port on the robot. The plug fits in one direction only: line up the latch on the plug (**1**) with the catch on the robot's socket (**2**), then push the plug in fully.
2. Connect the AC power cable to the charger and to a wall outlet.

<div class="media-grid" style="--cols:2">

<div>

<img :src="$withBase('/images/getting-started/unboxing/13-charger-dc-key.webp')" alt="Charger DC plug next to the charging port on the mobile base, with the plug latch marked 1 and the matching catch on the socket marked 2." class="white-bg">

</div>

<div>

<img :src="$withBase('/images/getting-started/unboxing/14-charger-dc-inserted.webp')" alt="Charger DC plug fully inserted in the charging port on the mobile base, with the red port cap hanging beside it." class="white-bg">

</div>

</div>

<img :src="$withBase('/images/getting-started/unboxing/15-charger-ac-plug.webp')" alt="AC power cable plugged into the AC inlet at the end of the charger." class="center white-bg" style="width:300px">

::: warning CAUTION
Disconnect the charger before you drive the mobile base. See [Power & Battery](../precautions/power_and_battery.md#disconnect-the-charger-before-driving-the-mobile-base).
:::

## Mount the gripper short bars

If your robot has the optional grippers, fit the two gripper short bars before you power on.
A short bar connects the gripper's RS485 communication lines, which run through the arm bypass, to the UPC.
The pins it joins are listed in [Gripper wiring](../options/gripper.md#wiring) (UPC DP to BP0, UPC DN to BP1).

1. Find the **L-ARM BYPASS** (**1**) and **R-ARM BYPASS** (**2**) terminal blocks on the top panel of the backpack.
   For the panel drawing with all pin labels, see [Backpack](../hardware/electrical_part.md#backpack).
2. Plug one short bar into each block as shown in the photo, and push it fully home.

<img :src="$withBase('/images/getting-started/unboxing/16-short-bars-mounted.webp')" alt="Top panel of the backpack seen from behind the robot, with a gripper short bar plugged into the L-ARM BYPASS block, marked 1, and one into the R-ARM BYPASS block, marked 2." class="center white-bg" style="width:600px">

The SDK opens the gripper at `/dev/rby1_gripper`.
That link comes from a udev rule on the UPC that you set up once (see the udev steps in the [FAQ](../sdk/troubleshooting/faq.md)).
For the gripper itself, see [Gripper](../options/gripper.md).

## Next

[Hotspot & Web UI](hotspot-and-webui.md): power on the robot and run the setup wizard.
For battery handling and long-term storage, see [Power & Battery](../precautions/power_and_battery.md).

Verified against: robot core dev 670f086 `rby1-web/rby1-frontend/src/components/UnpackingStepper.vue` (Step 0 asks for the charger; Step 4 moves to the zero pose); rby1-sdk v0.10.2 `include/rby1-sdk/upc/device.h` (only the device name `/dev/rby1_gripper` the SDK opens; the link itself comes from the UPC udev rule). Hardware facts (package items, packing pose, front-cover bolts, connector shapes, charging order, short-bar position) come from the Quick Start Guide deck (260720), slides 7-12, the brake behaviour from the Hardware deck (260720), slide 11 (wrist Yaw2 has no brake), and the backpack panel photo from the Hardware deck (260720), slide 27; they are not checked against code.
