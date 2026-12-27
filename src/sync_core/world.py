"""A small, deterministic home world for simulation and testing."""

from dataclasses import dataclass, field


@dataclass
class HomeWorld:
    """State of the simulated home.

    The simulator intentionally models only what it can prove. Unknown objects
    and unknown rooms are treated as planning failures instead of guesses.
    """

    rooms: set[str] = field(
        default_factory=lambda: {"living_room", "kitchen", "bedroom", "hallway"}
    )
    robot_location: str = "living_room"
    user_location: str = "living_room"
    objects: dict[str, str] = field(
        default_factory=lambda: {
            "phone": "bedroom",
            "water": "kitchen",
        }
    )
    carrying: str | None = None
    stopped: bool = False

    def knows_object(self, name: str) -> bool:
        return name in self.objects

    def object_location(self, name: str) -> str:
        if not self.knows_object(name):
            raise ValueError(f"Unknown object: {name}")
        return self.objects[name]

    def navigate(self, room: str) -> None:
        if room not in self.rooms:
            raise ValueError(f"Unknown room: {room}")
        self.robot_location = room

    def pick_up(self, name: str) -> None:
        if self.carrying is not None:
            raise ValueError("Robot is already carrying an object")
        if self.object_location(name) != self.robot_location:
            raise ValueError(f"Object is not at robot location: {name}")
        self.carrying = name

    def deliver(self) -> str:
        if self.carrying is None:
            raise ValueError("Robot is not carrying an object")
        if self.robot_location != self.user_location:
            raise ValueError("Robot is not with the user")
        delivered = self.carrying
        self.carrying = None
        return delivered
