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


class SimulationEngine:
    """Turn drone plans into movements, refusing any broken rule."""

    def __init__(self, network: Network) -> None:
        """Simulate on the given network."""
        self._network = network

    def run(self, plans: Sequence[DronePlan]) -> list[list[Move]]:
        """Execute the plans and return the movements of each turn.

        Raises:
            SimulationError: A plan is incomplete or breaks a rule.
        """
        self._check_plans(plans)
        ordered = sorted(plans, key=lambda plan: plan.drone_id)
        last = max(len(plan.positions) for plan in ordered) - 1
        return [self._play_turn(ordered, turn)
                for turn in range(1, last + 1)]

    def _check_plans(self, plans: Sequence[DronePlan]) -> None:
        """Require one plan per drone, from the start to the end."""
        ids = sorted(plan.drone_id for plan in plans)
        if ids != list(range(1, self._network.nb_drones + 1)):
            raise SimulationError("there must be exactly one plan per drone")
        start, end = self._network.start.name, self._network.end.name
        for plan in plans:
            path = plan.positions
            if not path or path[0] != start or path[-1] != end:
                raise SimulationError(
                    f"D{plan.drone_id} must go from {start} to {end}")
            if end in path[:-1]:
                raise SimulationError(
                    f"D{plan.drone_id} is tracked after being delivered")

    def _play_turn(self, plans: list[DronePlan], turn: int) -> list[Move]:
        """Build the movements of one turn and check the capacities."""
        moves: list[Move] = []
        occupancy: Counter[str] = Counter()
        traffic: Counter[frozenset[str]] = Counter()
        for plan in plans:
            if turn >= len(plan.positions):
                continue
            move = self._movement(plan, turn)
            if move is not None:
                moves.append(move)
                traffic[frozenset((move.origin, move.destination))] += 1
            here = plan.positions[turn]
            if here is not None:
                occupancy[here] += 1
        self._check_capacities(turn, occupancy, traffic)
        return moves

    def _movement(self, plan: DronePlan, turn: int) -> Move | None:
        """Return what a drone does during a turn (None if it waits)."""
        path = plan.positions
        before, after = path[turn - 1], path[turn]
        who = f"turn {turn}: D{plan.drone_id}"
        if before is None:
            origin = path[turn - 2]
            if after is None or origin is None:
                raise SimulationError(f"{who} cannot wait on a connection")
            # The departure turn already checked this flight.
            return Move(plan.drone_id, origin, after)
        if after == before:
            return None
        target = path[turn + 1] if after is None else after
        if target is None or self._network.connection(before, target) is None:
            raise SimulationError(f"{who} has no connection to follow")
        kind = self._network.zones[target].zone_type
        if kind is ZoneType.BLOCKED:
            raise SimulationError(f"{who} enters blocked zone {target}")
        if (kind is ZoneType.RESTRICTED) != (after is None):
            raise SimulationError(f"{who} takes the wrong time to {target}")
        return Move(plan.drone_id, before, target, after is None)

    def _check_capacities(self, turn: int, occupancy: Counter[str],
                          traffic: Counter[frozenset[str]]) -> None:
        """Check zones after all moves, and links used during the turn."""
        for name, count in occupancy.items():
            limit = self._network.zones[name].max_drones
            if limit is not None and count > limit:
                raise SimulationError(f"turn {turn}: zone {name} is over "
                                      f"capacity ({count}/{limit})")
        for pair, count in traffic.items():
            first, second = sorted(pair)
            link = self._network.connection(first, second)
            if link is not None and count > link.capacity:
                raise SimulationError(
                    f"turn {turn}: link {first}-{second} is over capacity "
                    f"({count}/{link.capacity})")
