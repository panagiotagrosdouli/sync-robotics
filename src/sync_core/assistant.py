"""Safety-first assistant orchestration for the SYNC software prototype."""

from dataclasses import dataclass, field

from .commands import Command, CommandType, parse_command


@dataclass
class SyncAssistant:
    """Translate a user request into a safe, explainable response.

    The prototype does not move a robot or contact anyone. It only demonstrates
    the boundary between understanding a command and approving an action.
    """

    active: bool = True
    history: list[Command] = field(default_factory=list)

    def handle(self, text: str) -> str:
        command = parse_command(text)
        self.history.append(command)

        if command.type is CommandType.RESTART:
            self.active = True
            return "Ready. Tell me what you need."

        if command.type is CommandType.STOP:
            self.active = False
            return "Stopped. I will not start another action until you restart me."

        if not self.active:
            return "I am stopped. Say 'restart' or press the physical restart control."

        if command.type is CommandType.RETRIEVE_OBJECT:
            return f"I understood: retrieve {command.target}. In the next version I will check the map and ask for confirmation if needed."

        if command.type is CommandType.CALL_CONTACT:
            return f"I understood: call your {command.target}. In the next version I will confirm the contact before calling."

        if command.type is CommandType.REQUEST_HELP:
            return "I understood that you need help. In the next version I will follow the configured escalation plan."

        return "I did not understand safely. Please say it another way or press the help button."
