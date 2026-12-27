# SYNC Home Simulation

The simulator is the bridge between the product vision and physical hardware.

It validates:

- intent understanding
- task decomposition
- object retrieval
- stop and restart behavior
- unknown-object handling
- explicit confirmation for sensitive actions
- explainable audit events

## Example

The simulated home contains:

- a living room with the user
- a bedroom containing the phone
- a kitchen containing water

A request such as:

    φέρε μου το τηλέφωνο

becomes:

    navigate to bedroom
    pick up phone
    navigate to living room
    deliver phone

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

1. add obstacles and blocked paths
2. add a room graph instead of direct teleportation
3. add object uncertainty
4. connect a voice input adapter
5. connect a hardware adapter
