"""Turn-by-turn execution of drone plans."""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from errors import SimulationError
from models import Network, ZoneType


@dataclass(frozen=True)
class DronePlan:
    """Where one drone is at the end of every turn.

    positions[0] is the start zone, positions[t] the zone after turn t.
    None means the drone is in flight toward a restricted zone.
    """

    drone_id: int
    positions: tuple[str | None, ...]


@dataclass(frozen=True)
class Move:
    """One movement of one drone during one turn."""

    drone_id: int
    origin: str
    destination: str
    in_flight: bool = False

    def token(self) -> str:
        """Return the movement in the output format."""
        if self.in_flight:
            return f"D{self.drone_id}-{self.origin}-{self.destination}"
        return f"D{self.drone_id}-{self.destination}"
