"""Structured audit events for explainable SYNC behavior."""

from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class AuditEvent:
    kind: str
    detail: str


@dataclass
class AuditLog:
    events: list[AuditEvent] = field(default_factory=list)

    def record(self, kind: str, detail: str) -> None:
        self.events.append(AuditEvent(kind=kind, detail=detail))

    def as_dicts(self) -> list[dict[str, str]]:
        return [asdict(event) for event in self.events]
