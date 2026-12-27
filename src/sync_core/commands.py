"""Small, deterministic command parser for the first SYNC prototype."""

from dataclasses import dataclass
from enum import Enum


class CommandType(str, Enum):
    RETRIEVE_OBJECT = "retrieve_object"
    CALL_CONTACT = "call_contact"
    REQUEST_HELP = "request_help"
    STOP = "stop"
    RESTART = "restart"
    CONFIRM = "confirm"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Command:
    type: CommandType
    target: str | None = None
    confidence: float = 0.0


def parse_command(text: str) -> Command:
    """Convert a simple Greek or English phrase into a safe structured intent."""
    normalized = " ".join(text.lower().strip().split())

    if not normalized:
        return Command(CommandType.UNKNOWN, confidence=0.0)

    if normalized in {"stop", "cancel", "σταμάτα", "ακύρωσε"}:
        return Command(CommandType.STOP, confidence=1.0)

    if normalized in {"restart", "start again", "ξεκίνα", "ξαναξεκίνα"}:
        return Command(CommandType.RESTART, confidence=1.0)

    if normalized in {"yes", "confirm", "ναι", "επιβεβαίωση", "εντάξει", "ok"}:
        return Command(CommandType.CONFIRM, confidence=1.0)

    if any(phrase in normalized for phrase in (
        "need help",
        "help me",
        "χρειάζομαι βοήθεια",
        "βοήθεια",
    )):
        return Command(CommandType.REQUEST_HELP, confidence=0.96)

    contacts = {
        "daughter": "daughter",
        "my daughter": "daughter",
        "κόρη μου": "daughter",
        "son": "son",
        "my son": "son",
        "γιο μου": "son",
    }
    for phrase, contact in contacts.items():
        if phrase in normalized and any(word in normalized for word in ("call", "phone", "πάρε", "τηλέφωνο")):
            return Command(CommandType.CALL_CONTACT, target=contact, confidence=0.93)

    objects = {
        "phone": "phone",
        "mobile": "phone",
        "τηλέφωνο": "phone",
        "κινητό": "phone",
        "water": "water",
        "νερό": "water",
    }
    for phrase, target in objects.items():
        if phrase in normalized and any(word in normalized for word in ("bring", "fetch", "φέρε", "δώσε")):
            return Command(CommandType.RETRIEVE_OBJECT, target=target, confidence=0.91)

    return Command(CommandType.UNKNOWN, confidence=0.15)
