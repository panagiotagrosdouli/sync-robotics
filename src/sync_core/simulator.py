"""A hardware-free SYNC runtime for validating behavior before robotics."""

from dataclasses import dataclass, field

from .commands import CommandType, parse_command
from .planner import ActionType, Plan, PlanStatus, build_plan
from .world import HomeWorld


@dataclass
class SimulationResult:
    success: bool
    messages: list[str] = field(default_factory=list)
    plan: Plan | None = None


@dataclass
class SyncSimulator:
    """Execute safe plans in a deterministic simulated home."""

    world: HomeWorld = field(default_factory=HomeWorld)

    def handle(self, text: str) -> SimulationResult:
        command = parse_command(text)
        plan = build_plan(command, self.world)

        if command.type is CommandType.RESTART:
            self.world.stopped = False
            return SimulationResult(True, ["SYNC is ready."], plan)

        if command.type is CommandType.STOP:
            self.world.stopped = True
            return SimulationResult(True, ["SYNC stopped safely."], plan)

        if self.world.stopped:
            return SimulationResult(
                False,
                ["SYNC is stopped. Say 'restart' before starting a new action."],
                plan,
            )

        if plan.status is not PlanStatus.READY:
            return SimulationResult(False, [plan.explanation], plan)

        messages = [plan.explanation]

        for action in plan.actions:
            if self.world.stopped:
                return SimulationResult(False, messages + ["Action interrupted safely."], plan)

            if action.type is ActionType.NAVIGATE:
                self.world.navigate(action.target or "")
                messages.append(f"Navigated to {action.target}.")
            elif action.type is ActionType.PICK_UP:
                self.world.pick_up(action.target or "")
                messages.append(f"Picked up {action.target}.")
            elif action.type is ActionType.DELIVER:
                delivered = self.world.deliver()
                messages.append(f"Delivered {delivered} to the user.")
            elif action.type is ActionType.CALL_CONTACT:
                messages.append(f"Prepared a call to the user's {action.target}.")
            elif action.type is ActionType.ESCALATE_HELP:
                messages.append("Human-help escalation is ready for integration.")
            elif action.type is ActionType.STOP:
                self.world.stopped = True
                messages.append("SYNC stopped safely.")

        return SimulationResult(True, messages, plan)
