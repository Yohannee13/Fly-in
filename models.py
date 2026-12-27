"""Data model used in a drone network."""

from dataclasses import dataclass
from enum import Enum


class ZoneType(Enum):
    """Kind of zone, which set how a drone may enter it."""

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"

    @property
    def turn_cost(self) -> int:
        """Returns the turns needed to enter a zone (not for blocked zones)"""
        return 2 if self is ZoneType.RESTRICTED else 1


@dataclass(frozen=True)
class Zone:
    """A hub in the network.

    max_drones is None for zones with no limit (start and end).
    """

    name: str
    x: int
    y: int
    zone_type: ZoneType = ZoneType.NORMAL
    color: str | None = None
    max_drones: int | None = 1


@dataclass(frozen=True)
class Connection:
    """Bidirectional link between two zones."""

    first: str
    second: str
    capacity: int = 1

    def get_other_end(self, name: str) -> str:
        """Return the end of a link opposite to a zone called name."""
        return self.second if name == self.first else self.first
