from sync_core.hardware import SimulatedHardware
from sync_core.planner import ActionType, PlanStatus
from sync_core.simulator import SyncSimulator
from sync_core.world import HomeWorld


class RecordingHardware:
    def __init__(self, world: HomeWorld) -> None:
        self.delegate = SimulatedHardware(world)
        self.calls: list[str] = []

    @property
    def stopped(self) -> bool:
        return self.delegate.stopped

    def navigate(self, room: str) -> None:
        self.calls.append(f"navigate:{room}")
        self.delegate.navigate(room)

    def pick_up(self, name: str) -> None:
        self.calls.append(f"pick_up:{name}")
        self.delegate.pick_up(name)

    def deliver(self) -> str:
        self.calls.append("deliver")
        return self.delegate.deliver()

    def stop(self) -> None:
        self.calls.append("stop")
        self.delegate.stop()

    def restart(self) -> None:
        self.calls.append("restart")
        self.delegate.restart()


def test_simulator_retrieves_phone_from_bedroom():
    simulator = SyncSimulator()
    result = simulator.handle("φέρε μου το τηλέφωνο")

    assert result.success is True
    assert result.plan is not None
    assert result.plan.status is PlanStatus.READY
    assert [action.type for action in result.plan.actions] == [
        ActionType.NAVIGATE,
        ActionType.NAVIGATE,
        ActionType.PICK_UP,
        ActionType.NAVIGATE,
        ActionType.NAVIGATE,
        ActionType.DELIVER,
    ]
    assert [
        action.target
        for action in result.plan.actions
        if action.type is ActionType.NAVIGATE
    ] == ["hallway", "bedroom", "hallway", "living_room"]
    assert simulator.world.carrying is None
    assert simulator.world.robot_location == simulator.world.user_location


def test_simulator_uses_injected_hardware_adapter():
    world = HomeWorld()
    hardware = RecordingHardware(world)
    simulator = SyncSimulator(world=world, hardware=hardware)

    result = simulator.handle("φέρε μου νερό")

    assert result.success is True
    assert hardware.calls == [
        "navigate:hallway",
        "navigate:kitchen",
        "pick_up:water",
        "navigate:hallway",
        "navigate:living_room",
        "deliver",
    ]


def test_simulator_refuses_unknown_object():
    simulator = SyncSimulator()
    result = simulator.handle("φέρε μου τα κλειδιά")

    assert result.success is False
    assert result.plan is not None
    assert result.plan.status is PlanStatus.NEEDS_HELP


def test_simulator_refuses_low_confidence_object():
    simulator = SyncSimulator()
    simulator.world.set_object_confidence("phone", 0.4)

    result = simulator.handle("φέρε μου το τηλέφωνο")

    assert result.success is False
    assert result.plan is not None
    assert result.plan.status is PlanStatus.NEEDS_HELP
    assert "40%" in result.plan.explanation
    assert simulator.world.robot_location == "living_room"


def test_simulator_refuses_blocked_route():
    simulator = SyncSimulator()
    simulator.world.block_room("hallway")

    result = simulator.handle("φέρε μου το τηλέφωνο")

    assert result.success is False
    assert result.plan is not None
    assert result.plan.status is PlanStatus.NEEDS_HELP
    assert simulator.world.robot_location == "living_room"


def test_simulator_stop_and_restart():
    simulator = SyncSimulator()

    simulator.handle("stop")
    stopped = simulator.handle("φέρε μου νερό")
    assert stopped.success is False

    restarted = simulator.handle("restart")
    assert restarted.success is True

    result = simulator.handle("φέρε μου νερό")
    assert result.success is True
    assert simulator.world.carrying is None


def test_call_requires_confirmation_and_is_audited():
    simulator = SyncSimulator()

    pending = simulator.handle("call my daughter")
    assert pending.success is False
    assert pending.plan is not None
    assert pending.plan.status is PlanStatus.NEEDS_CONFIRMATION

    confirmed = simulator.handle("ναι")
    assert confirmed.success is True
    assert simulator.pending_confirmation is None

    kinds = [event.kind for event in simulator.audit.events]
    assert "confirmation_required" in kinds
    assert "action_confirmed" in kinds
    assert "call_prepared" in kinds


def test_stop_cancels_pending_confirmation():
    simulator = SyncSimulator()

    simulator.handle("call my son")
    simulator.handle("stop")

    assert simulator.pending_confirmation is None
    assert simulator.world.stopped is True
