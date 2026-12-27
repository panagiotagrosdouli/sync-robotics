# SYNC Home Simulation

The simulator is the bridge between the product vision and physical hardware.

It gives the team a safe place to validate:

- intent understanding
- task decomposition
- navigation assumptions
- object retrieval
- stop and restart behavior
- unknown-object handling
- explainable action logs

## Example

The simulated home contains:

- a living room with the user
- a bedroom containing the phone
- a kitchen containing water

A request such as:

```text
φέρε μου το τηλέφωνο
```

becomes:

```text
navigate to bedroom
pick up phone
navigate to living room
deliver phone
```

The simulator does not claim that a real robot can perform these actions yet. It proves that the product logic can be tested independently of motors and sensors.

## Safety boundary

The planner creates a proposal. The runtime checks the stop state before every action. Unknown objects and unsupported requests become a safe failure rather than a guess.

## Next simulation milestones

1. add obstacles and blocked paths
2. add a room graph instead of direct teleportation
3. add object uncertainty
4. add a user confirmation step
5. add event logs
6. connect a voice input adapter
