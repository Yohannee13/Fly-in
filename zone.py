from dataclasses import dataclass, field
from enum import Enum, auto


class ZoneType(Enum):
    """Represent the different types of zones."""

    NORMAL = auto()
    BLOCKED = auto()
    RESTRICTED = auto()
    PRIORITY = auto()


@dataclass
class Zone:
    """Represent a hub and manage its drone occupancy."""

    name: str
    x: int
    y: int
    zone_type: ZoneType = ZoneType.NORMAL
    max_drones: int | None = None

    occupants: set[int] = field(default_factory=set)
    incoming_reservations: set[int] = field(default_factory=set)

    def __post_init__(self) -> None:
        """Validate the zone's initial attributes."""
        if not self.name:
            raise ValueError("Zone name cannot be empty.")

        if self.max_drones is not None and self.max_drones <= 0:
            raise ValueError("Zone capacity must be positive or None.")

        if self.occupants & self.incoming_reservations:
            raise ValueError("A drone cannot occupy and reserve the same zone.")

        if self.max_drones is not None:
            if (
                len(self.occupants) + len(self.incoming_reservations)
                > self.max_drones
            ):
                raise ValueError("Initial zone occupancy exceeds its capacity.")

    def can_accept(self, drone_id: int, scheduled_departures: int = 0) -> bool:
        """Check whether a drone can enter or reserve this zone."""
        if (
            drone_id in self.occupants
            or drone_id in self.incoming_reservations
        ):
            return False

        if (
            scheduled_departures < 0
            or scheduled_departures > len(self.occupants)
        ):
            raise ValueError("Invalid number of scheduled departures.")

        if self.max_drones is None:
            return True

        effective_occupancy = (
            len(self.occupants) 
            + len(self.incoming_reservations)
            - scheduled_departures
        )

        return effective_occupancy < self.max_drones

    def add_drone(self, drone_id: int) -> None:
        """Add a drone to this zone."""
        if drone_id <= 0:
            raise ValueError("Drone ID must be positive.")

        if not self.can_accept(drone_id):
            raise ValueError(f"Zone '{self.name}' cannot accept drone {drone_id}.")

        self.occupants.add(drone_id)

    def remove_drone(self, drone_id: int) -> None:
        """Remove a drone from this zone."""
        if drone_id not in self.occupants:
            raise ValueError(f"Drone {drone_id} is not in zone '{self.name}'.")

        self.occupants.remove(drone_id)

    def reserve_incoming(self, drone_id: int) -> None:
        """Reserve a place for a drone arriving from restricted transit."""
        if drone_id <= 0:
            raise ValueError("Drone ID must be positive.")

        if not self.can_accept(drone_id):
            raise ValueError(
                f"Zone '{self.name}' cannot reserve space for drone {drone_id}."
            )

        self.incoming_reservations.add(drone_id)

    def release_reservation(self, drone_id: int) -> None:
        """Release an incoming reservation."""
        if drone_id not in self.incoming_reservations:
            raise ValueError(
                f"Drone {drone_id} has no reservation in zone '{self.name}'."
            )

        self.incoming_reservations.remove(drone_id)

    def complete_arrival(self, drone_id: int) -> None:
        """Convert an incoming reservation into actual occupancy."""
        if drone_id not in self.incoming_reservations:
            raise ValueError(
                f"Drone {drone_id} has no reservation in zone '{self.name}'."
            )

        self.incoming_reservations.remove(drone_id)
        self.occupants.add(drone_id)
