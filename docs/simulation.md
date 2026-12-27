# SYNC Home Simulation

The simulator is the bridge between the product vision and physical hardware.

It validates:

- intent understanding
- task decomposition
- shortest safe routes through a room graph
- confidence-aware object retrieval
- stop and restart behavior
- unknown-object handling
- blocked rooms and blocked connections
- explicit confirmation for sensitive actions
- explainable audit events

## Example

The simulated home contains:

- a living room with the user
- a hallway connecting the living room to the bedroom and kitchen
- a bedroom containing the phone
- a kitchen containing water

A request such as:

    φέρε μου το τηλέφωνο

becomes:

    navigate to hallway
    navigate to bedroom
    pick up phone
    navigate to hallway
    navigate to living room
    deliver phone

Routes are calculated with breadth-first search. The simulator never jumps directly
between non-adjacent rooms, and it refuses the task when every safe route is blocked.

## Perception confidence

Every known object has a confidence score between 0 and 1. Retrieval requires at
least 0.75 confidence. If the score is lower, SYNC explains that it needs a human
check and does not move. This is the first safety boundary for a future camera or
voice-perception adapter.

## Confirmation boundary

A request such as “call my daughter” does not immediately perform the action.

SYNC responds:

    I can call the user's daughter. Please confirm first.

Only “yes” or “ναι” proceeds. “stop” cancels the pending action.

## Audit log

Every important event is recorded as a structured event:

- command received
- plan created
- confirmation required
- action confirmed
- navigation
- object pickup
- delivery
- safe failure
- system stopped

The simulator does not claim that a real robot can perform these actions yet. It proves that the product logic can be tested independently of motors and sensors.

## Next milestones

1. add a voice input adapter
2. add a hardware adapter
3. add a live room map from sensors
4. add a caregiver dashboard and remote help flow
