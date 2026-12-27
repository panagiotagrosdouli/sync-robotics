from sync_core.planner import ActionType, PlanStatus
from sync_core.simulator import SyncSimulator


def test_simulator_retrieves_phone_from_bedroom():
    simulator = SyncSimulator()
    result = simulator.handle("φέρε μου το τηλέφωνο")

    assert result.success is True
    assert result.plan is not None
    assert result.plan.status is PlanStatus.READY
    assert [action.type for action in result.plan.actions] == [
        ActionType.NAVIGATE,
        ActionType.PICK_UP,
        ActionType.NAVIGATE,
        ActionType.DELIVER,
    ]
    assert simulator.world.carrying is None
    assert simulator.world.robot_location == simulator.world.user_location


def test_simulator_refuses_unknown_object():
    simulator = SyncSimulator()
    result = simulator.handle("φέρε μου τα κλειδιά")

    assert result.success is False
    assert result.plan is not None
    assert result.plan.status is PlanStatus.NEEDS_HELP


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
