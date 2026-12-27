"""A small, deterministic home world for simulation and testing."""

from collections import deque
from dataclasses import dataclass, field


@dataclass
class HomeWorld:
    """State of the simulated home.

    The simulator intentionally models only what it can prove. Unknown objects,
    unknown rooms, blocked rooms, blocked connections, and low-confidence object
    observations are treated as safe planning failures instead of guesses.
    """

    rooms: set[str] = field(
        default_factory=lambda: {"living_room", "kitchen", "bedroom", "hallway"}
    )
    connections: set[frozenset[str]] = field(
        default_factory=lambda: {
            frozenset(("living_room", "hallway")),
            frozenset(("hallway", "bedroom")),
            frozenset(("hallway", "kitchen")),
        }
    )
    blocked_rooms: set[str] = field(default_factory=set)
    blocked_connections: set[frozenset[str]] = field(default_factory=set)
    robot_location: str = "living_room"
    user_location: str = "living_room"
    objects: dict[str, str] = field(
        default_factory=lambda: {
            "phone": "bedroom",
            "water": "kitchen",
        }
    )
    object_confidence: dict[str, float] = field(
        default_factory=lambda: {"phone": 1.0, "water": 1.0}
    )
    carrying: str | None = None
    stopped: bool = False

    def knows_object(self, name: str) -> bool:
        return name in self.objects

    def object_location(self, name: str) -> str:
        if not self.knows_object(name):
            raise ValueError(f"Unknown object: {name}")
        return self.objects[name]

    def confidence_for(self, name: str) -> float:
        if not self.knows_object(name):
            raise ValueError(f"Unknown object: {name}")
        return self.object_confidence.get(name, 0.0)

    def set_object_confidence(self, name: str, confidence: float) -> None:
        if not self.knows_object(name):
            raise ValueError(f"Unknown object: {name}")
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("Object confidence must be between 0 and 1")
        self.object_confidence[name] = confidence

    def neighbors(self, room: str) -> list[str]:
        """Return safe, currently reachable adjacent rooms."""
        self._validate_room(room)
        result: set[str] = set()
        for connection in self.connections:
            if room not in connection or len(connection) != 2:
                continue
            if connection in self.blocked_connections:
                continue
            other = next(member for member in connection if member != room)
            if other not in self.rooms or other in self.blocked_rooms:
                continue
            result.add(other)
        return sorted(result)

    def route(self, start: str, goal: str) -> list[str] | None:
        """Find a shortest safe route and return rooms after start."""
        self._validate_room(start)
        self._validate_room(goal)
        if start in self.blocked_rooms or goal in self.blocked_rooms:
            return None
        if start == goal:
            return []

        queue: deque[str] = deque([start])
        previous: dict[str, str | None] = {start: None}

        while queue:
            current = queue.popleft()
            for neighbor in self.neighbors(current):
                if neighbor in previous:
                    continue
                previous[neighbor] = current
                if neighbor == goal:
                    route: list[str] = []
                    cursor: str | None = goal
                    while cursor is not None and cursor != start:
                        route.append(cursor)
                        cursor = previous[cursor]
                    route.reverse()
                    return route
                queue.append(neighbor)
        return None

    def navigate(self, room: str) -> None:
        self._validate_room(room)
        if room in self.blocked_rooms:
            raise ValueError(f"Room is blocked: {room}")
        if room == self.robot_location:
            return
        connection = frozenset((self.robot_location, room))
        if connection not in self.connections or connection in self.blocked_connections:
            raise ValueError(
                f"No safe connection from {self.robot_location} to {room}"
            )
        self.robot_location = room

    def block_room(self, room: str) -> None:
        self._validate_room(room)
        self.blocked_rooms.add(room)

    def block_connection(self, first: str, second: str) -> None:
        self._validate_room(first)
        self._validate_room(second)
        if first == second:
            raise ValueError("A room cannot be connected to itself")
        connection = frozenset((first, second))
        if connection not in self.connections:
            raise ValueError(f"Unknown connection: {first} <-> {second}")
        self.blocked_connections.add(connection)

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

    def _validate_room(self, room: str) -> None:
        if room not in self.rooms:
            raise ValueError(f"Unknown room: {room}")
