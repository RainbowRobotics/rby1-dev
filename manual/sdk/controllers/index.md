# Controllers

How commands are built, which controller each part of the robot accepts, how long a command stays active, and the robot parameters that tune it.

- [Command and Control Architecture](./generated/command_and_control_architecture.md): command types, controllers per component, optimal control, an example.
- [Choosing a Controller](./choosing-a-controller.md): which command builder each part of the robot accepts, its main settings and when it ends.
- [Execution Modes](./execution-modes.md): send a command once, stream new targets, or run your own real-time controller.
- [Motion Timing and Filtering](./generated/control_hold_time_and_minimum_time.md): minimum time, hold time, target filter, canceling time and command status.
- [Parameter Reference](./generated/parameter.md): how to read and set parameters, and all parameters.

Related pages:

- [Robot Main Program](../../software/robot_main_program.md): the Control Manager, priorities and states.
- [Units and Frames](../../software/units-and-frames.md): units, joint order and link names used in commands.
- [Fault Diagnosis](../troubleshooting/fault-diagnosis.md): finish codes and recovery.
