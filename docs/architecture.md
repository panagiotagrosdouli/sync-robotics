# SYNC Robotics — Technical Architecture

The system is split into layers so that conversational intelligence cannot directly bypass safety controls.

```text
User speech or button
        |
        v
Interaction layer
        |
        v
Intent and context layer
        |
        v
Policy and safety gate
        |
        v
Task planner
        |
        v
Hardware adapter
        |
        v
Sensors and actuators
```

## 1. Interaction layer

Responsibilities:

- speech-to-text and text input
- text-to-speech and visual/audio feedback
- large physical controls
- accessibility settings

This layer should never issue motor commands directly.

## 2. Intent and context layer

Converts a request into a structured intent, for example:

```json
{
  "intent": "retrieve_object",
  "object": "phone",
  "location": null,
  "confidence": 0.94
}
```

Context includes the current map, known objects, user preferences and recent events.

## 3. Policy and safety gate

The policy layer checks:

- whether the request is understood
- whether the action is allowed
- whether confirmation is required
- whether a human should be contacted
- whether the robot must stop
- whether perception confidence is high enough

The policy layer is deterministic and auditable. A language model may propose an action, but it does not get final authority over unsafe actions.

## 4. Task planner

Breaks an approved intent into small skills:

- navigate
- search
- approach
- grasp or deliver
- report result

The current planner finds shortest safe routes through a room graph and refuses tasks when an object is uncertain or no safe route exists.

## 5. Hardware adapter

The SYNC Core depends on a small `RobotHardware` protocol:

- `navigate(room)`
- `pick_up(object)`
- `deliver()`
- `stop()`
- `restart()`

The simulator implements this protocol through `SimulatedHardware`. A physical adapter can later map the same calls to motors, sensors and a gripper without changing the planner or safety logic.

## 6. Sensors and actuators

The initial physical prototype may use:

- wheel encoders
- depth or lidar sensing
- obstacle sensors
- microphone and speaker
- a low-force gripper or delivery tray
- a physical emergency stop

## Privacy and security

- process locally where practical
- encrypt stored events
- require explicit consent for family access
- expose a clear microphone and camera state
- keep an audit log of important actions
- provide deletion controls

## Current implementation

The repository now includes:

- command parsing in Greek and English
- deterministic planning and confirmation gates
- shortest safe room-graph routing
- obstacle and blocked-path simulation
- perception-confidence thresholds
- structured audit events
- an injectable hardware adapter boundary
- a hardware-free simulator with automated tests

Speech recognition, physical actuation and emergency integrations remain intentionally separate until the safety and product requirements are validated.
