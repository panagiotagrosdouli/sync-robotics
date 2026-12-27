"""Explainable task planning for the SYNC simulator."""

from dataclasses import dataclass, field
from enum import Enum

from .commands import Command, CommandType
from .world import HomeWorld


MIN_OBJECT_CONFIDENCE = 0.75


class PlanStatus(str, Enum):
    READY = "ready"
    NEEDS_CONFIRMATION = "needs_confirmation"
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


def _navigation_actions(
    world: HomeWorld, start: str, goal: str
) -> list[Action] | None:
    route = world.route(start, goal)
    if route is None:
        return None
    return [Action(ActionType.NAVIGATE, target=room) for room in route]


def build_plan(command: Command, world: HomeWorld) -> Plan:
    """Build a plan without performing any action."""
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

        confidence = world.confidence_for(command.target)
        if confidence < MIN_OBJECT_CONFIDENCE:
            return Plan(
                status=PlanStatus.NEEDS_HELP,
                explanation=(
                    f"I am only {confidence:.0%} sure where {command.target} is; "
                    "I need a human check before moving."
                ),
            )

        object_room = world.object_location(command.target)
        planned_location = world.robot_location
        actions: list[Action] = []

        route_to_object = _navigation_actions(world, planned_location, object_room)
        if route_to_object is None:
            return Plan(
                status=PlanStatus.NEEDS_HELP,
                explanation=f"I cannot find a safe route to {object_room}.",
            )
        actions.extend(route_to_object)
        if route_to_object:
            planned_location = route_to_object[-1].target or planned_location

        actions.append(Action(ActionType.PICK_UP, target=command.target))

        route_to_user = _navigation_actions(world, planned_location, world.user_location)
        if route_to_user is None:
            return Plan(
                status=PlanStatus.NEEDS_HELP,
                explanation=(
                    f"I cannot find a safe route to the user in {world.user_location}."
                ),
            )
        actions.extend(route_to_user)
        actions.append(Action(ActionType.DELIVER, target=command.target))
        return Plan(
            status=PlanStatus.READY,
            explanation=f"Retrieve {command.target} and deliver it to the user.",
            actions=actions,
        )

    if command.type is CommandType.CALL_CONTACT and command.target:
        return Plan(
            status=PlanStatus.NEEDS_CONFIRMATION,
            explanation=f"I can call the user's {command.target}. Please confirm first.",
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
