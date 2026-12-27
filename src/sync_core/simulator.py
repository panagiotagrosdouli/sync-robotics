"""A hardware-free SYNC runtime for validating behavior before robotics."""

from dataclasses import dataclass, field

from .audit import AuditLog
from .commands import CommandType, parse_command
from .hardware import RobotHardware, SimulatedHardware
from .planner import ActionType, Plan, PlanStatus, build_plan
from .world import HomeWorld


@dataclass
class SimulationResult:
    success: bool
    messages: list[str] = field(default_factory=list)
    plan: Plan | None = None


@dataclass
class SyncSimulator:
    """Execute safe plans through an injectable robot hardware adapter."""

    world: HomeWorld = field(default_factory=HomeWorld)
    hardware: RobotHardware | None = None
    audit: AuditLog = field(default_factory=AuditLog)
    pending_confirmation: str | None = None

    def __post_init__(self) -> None:
        if self.hardware is None:
            self.hardware = SimulatedHardware(self.world)

    def handle(self, text: str) -> SimulationResult:
        command = parse_command(text)
        self.audit.record("command_received", text)

        if command.type is CommandType.RESTART:
            self.hardware.restart()
            self.world.stopped = False
            self.pending_confirmation = None
            self.audit.record("system_restarted", "SYNC is ready")
            return SimulationResult(True, ["SYNC is ready."], None)

        if command.type is CommandType.STOP:
            self.hardware.stop()
            self.world.stopped = True
            self.pending_confirmation = None
            self.audit.record("system_stopped", "User requested stop")
            return SimulationResult(
                True,
                ["SYNC stopped safely."],
                build_plan(command, self.world),
            )

        if self.pending_confirmation is not None:
            if command.type is CommandType.CONFIRM:
                contact = self.pending_confirmation
                self.pending_confirmation = None
                self.audit.record("action_confirmed", f"call:{contact}")
                self.audit.record("call_prepared", f"contact:{contact}")
                return SimulationResult(
                    True,
                    [f"Confirmed. A call to your {contact} is ready for integration."],
                )

            self.audit.record("confirmation_waiting", f"call:{self.pending_confirmation}")
            return SimulationResult(
                False,
                ["Please say 'yes' to confirm or 'stop' to cancel."],
            )

        if self.hardware.stopped:
            return SimulationResult(
                False,
                ["SYNC is stopped. Say 'restart' before starting a new action."],
            )

        plan = build_plan(command, self.world)
        self.audit.record("plan_created", plan.explanation)

        if plan.status is PlanStatus.NEEDS_CONFIRMATION:
            self.pending_confirmation = command.target
            self.audit.record("confirmation_required", f"call:{command.target}")
            return SimulationResult(
                False,
                [plan.explanation],
                plan,
            )

        if plan.status is not PlanStatus.READY:
            self.audit.record("safe_failure", plan.explanation)
            return SimulationResult(False, [plan.explanation], plan)

        messages = [plan.explanation]

        for action in plan.actions:
            if self.hardware.stopped:
                self.audit.record("action_interrupted", action.type.value)
                return SimulationResult(False, messages + ["Action interrupted safely."], plan)

            if action.type is ActionType.NAVIGATE:
                self.hardware.navigate(action.target or "")
                self.audit.record("navigate", action.target or "")
                messages.append(f"Navigated to {action.target}.")
            elif action.type is ActionType.PICK_UP:
                self.hardware.pick_up(action.target or "")
                self.audit.record("pick_up", action.target or "")
                messages.append(f"Picked up {action.target}.")
            elif action.type is ActionType.DELIVER:
                delivered = self.hardware.deliver()
                self.audit.record("deliver", delivered)
                messages.append(f"Delivered {delivered} to the user.")
            elif action.type is ActionType.CALL_CONTACT:
                self.audit.record("call_prepared", action.target or "")
                messages.append(f"Prepared a call to the user's {action.target}.")
            elif action.type is ActionType.ESCALATE_HELP:
                self.audit.record("help_escalation_ready", "human integration pending")
                messages.append("Human-help escalation is ready for integration.")
            elif action.type is ActionType.STOP:
                self.hardware.stop()
                self.world.stopped = True
                self.audit.record("system_stopped", "Plan requested stop")
                messages.append("SYNC stopped safely.")

        return SimulationResult(True, messages, plan)
