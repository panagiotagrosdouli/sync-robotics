"""Hardware boundaries for SYNC's planning core."""

from dataclasses import dataclass
from typing import Protocol

from .world import HomeWorld


class RobotHardware(Protocol):
    """Minimum actuator surface required by the SYNC core."""

    @property
    def stopped(self) -> bool:
        ...

    def navigate(self, room: str) -> None:
        ...

    def pick_up(self, name: str) -> None:
        ...

    def deliver(self) -> str:
        ...

    def stop(self) -> None:
        ...

    def restart(self) -> None:
        ...


@dataclass
class SimulatedHardware:
    """Reference adapter that maps actuator calls to the deterministic world."""

    world: HomeWorld

    @property
    def stopped(self) -> bool:
        return self.world.stopped

    def navigate(self, room: str) -> None:
        self.world.navigate(room)

    def pick_up(self, name: str) -> None:
        self.world.pick_up(name)

    def deliver(self) -> str:
        return self.world.deliver()

    def stop(self) -> None:
        self.world.stopped = True

    def restart(self) -> None:
        self.world.stopped = False
