from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from connection import Connection
    from zone import Zone


class DroneState(Enum):
    """Represent the physical state of a drone."""

    AT_ZONE = auto()
    IN_TRANSIT = auto()
    ARRIVED = auto()


@dataclass
class Drone:
    """Represent a drone and its current simulation state."""

    id: int
    current_zone: Zone | None

    state: DroneState = DroneState.AT_ZONE
    current_connection: Connection | None = None
    destination_zone: Zone | None = None
    transit_remaining: int = 0
    waiting_turns: int = 0

    candidate_paths: tuple[tuple[str, ...], ...] = ()
    current_path: tuple[str, ...] | None = None
    path_index: int = 0

    def __post_init__(self) -> None:
        """Validate the drone's initial attributes."""
        if self.id <= 0:
            raise ValueError("Drone ID must be positive.")

        if self.transit_remaining < 0:
            raise ValueError("Transit remaining cannot be negative.")

        if self.waiting_turns < 0:
            raise ValueError("Waiting turns cannot be negative.")

        if self.path_index < 0:
            raise ValueError("Path index cannot be negative.")

        if self.state == DroneState.AT_ZONE:
            if self.current_zone is None:
                raise ValueError(
                    "A drone at a zone must have a current zone.")

            if self.current_connection is not None:
                raise ValueError(
                    "A drone at a zone cannot have a connection.")

            if self.destination_zone is not None:
                raise ValueError(
                    "A drone at a zone cannot have a destination.")

            if self.transit_remaining != 0:
                raise ValueError(
                    "A drone at a zone cannot have transit remaining.")

        elif self.state == DroneState.IN_TRANSIT:
            if self.current_zone is not None:
                raise ValueError(
                    "A drone in transit cannot occupy a zone.")

            if (
                self.current_connection is None
                or self.destination_zone is None
            ):
                raise ValueError(
                    "A drone in transit needs a connection and destination."
                )

            if self.transit_remaining <= 0:
                raise ValueError(
                    "A drone in transit needs remaining transit turns.")

        elif self.state == DroneState.ARRIVED:
            if self.current_zone is None:
                raise ValueError(
                    "An arrived drone must retain its destination zone.")

            if (
                self.current_connection is not None
                or self.destination_zone is not None
            ):
                raise ValueError(
                    "An arrived drone cannot have an "
                    "active connection or destination."
                )

            if self.transit_remaining != 0:
                raise ValueError(
                    "An arrived drone cannot have transit remaining.")

        if (
            self.current_path is not None 
            and self.path_index >= len(self.current_path)
        ):
            raise ValueError("Path index is outside the current path.")
