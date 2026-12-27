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
Robot skills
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

The policy layer is deterministic and auditable. A language model may propose an action, but it does not get final authority over unsafe actions.

## 4. Task planner

Breaks an approved intent into small skills:

- navigate
- search
- approach
- grasp or deliver
- report result

Each skill has preconditions, timeouts and a safe stop state.

## 5. Robot skills

Skills are hardware-independent interfaces such as:

- `navigate_to(location)`
- `find_object(name)`
- `deliver(object, person)`
- `call_contact(contact)`
- `stop()`

Hardware adapters implement these interfaces for a particular robot.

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

The repository currently implements only a small command parser and assistant state model. Hardware, speech recognition and emergency integrations are intentionally excluded until the safety and product requirements are validated.
