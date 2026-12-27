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


class Network:
    """Zones, connections and number of drones in a map."""

    def __init__(
        self,
        nb_drones: int,
        zones: dict[str, Zone],
        connections: list[Connection],
        start: Zone,
        end: Zone,
    ) -> None:
        """Build the adjacency lists from already validated data.

        Args:
            nb_drones: Number of drones to route.
            zones: Every zone, indexed by name.
            connections: Every link, between known zones.
            start: Where all drones begin.
            end: Where all drones must reach.
        """
        self.nb_drones = nb_drones
        self.zones = zones
        self.connections = connections
        self.start = start
        self.end = end
        self._links: dict[str, dict[str, Connection]] = {name: {} for name in zones}

        for link in connections:
            self._links[link.first][link.second] = link
            self._links[link.second][link.first] = link

    def get_neighbors(self, name: str) -> list[tuple[Zone, Connection]]:
        """Return the zones next to name with the link leading to each."""
        return [
            (self.zones[other_end], link)
            for other_end, link in self._links[name].items()
        ]

    def get_connection(self, first: str, second: str) -> Connection | None:
        """Return the connection between two zones, or None if there isn't."""
        return self._links.get(first, {}).get(second)
