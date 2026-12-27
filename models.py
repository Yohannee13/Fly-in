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
