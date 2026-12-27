"""Explainable task planning for the SYNC simulator."""

from dataclasses import dataclass, field
from enum import Enum

from .commands import Command, CommandType
from .world import HomeWorld


class PlanStatus(str, Enum):
    READY = "ready"
    NEEDS_HELP = "needs_help"
    STOPPED = "stopped"


class ActionType(str, Enum):
    NAVIGATE = "navigate"
    PICK_UP = "pick_up"
    DELIVER = "deliver"
    CALL_CONTACT = "call_contact"
    ESCALATE_HELP = "escalate_help"
    STOP = "stop"


@dataclass(frozen=True)
class Action:
    type: ActionType
    target: str | None = None


@dataclass
class Plan:
    status: PlanStatus
    explanation: str
    actions: list[Action] = field(default_factory=list)


def build_plan(command: Command, world: HomeWorld) -> Plan:
    """Build a plan without performing any action.

    A planner may propose actions, but the runtime remains responsible for
    checking the stop state before every action.
    """
    if command.type is CommandType.STOP:
        return Plan(
            status=PlanStatus.STOPPED,
            explanation="The user asked the robot to stop.",
            actions=[Action(ActionType.STOP)],
        )

    if command.type is CommandType.RESTART:
        return Plan(
            status=PlanStatus.READY,
            explanation="The user asked the robot to restart.",
        )

    if command.type is CommandType.RETRIEVE_OBJECT and command.target:
        if not world.knows_object(command.target):
            return Plan(
                status=PlanStatus.NEEDS_HELP,
                explanation=f"I do not know where {command.target} is.",
            )

        object_room = world.object_location(command.target)
        planned_location = world.robot_location
        actions: list[Action] = []

        if planned_location != object_room:
            actions.append(Action(ActionType.NAVIGATE, target=object_room))
            planned_location = object_room

        actions.append(Action(ActionType.PICK_UP, target=command.target))

        if planned_location != world.user_location:
            actions.append(Action(ActionType.NAVIGATE, target=world.user_location))

        actions.append(Action(ActionType.DELIVER, target=command.target))
        return Plan(
            status=PlanStatus.READY,
            explanation=f"Retrieve {command.target} and deliver it to the user.",
            actions=actions,
        )

    if command.type is CommandType.CALL_CONTACT and command.target:
        return Plan(
            status=PlanStatus.READY,
            explanation=f"Prepare a call to the user's {command.target}.",
            actions=[Action(ActionType.CALL_CONTACT, target=command.target)],
        )

    if command.type is CommandType.REQUEST_HELP:
        return Plan(
            status=PlanStatus.READY,
            explanation="Follow the configured human-help escalation path.",
            actions=[Action(ActionType.ESCALATE_HELP)],
        )

    return Plan(
        status=PlanStatus.NEEDS_HELP,
        explanation="The request is not understood well enough to plan safely.",
    )
