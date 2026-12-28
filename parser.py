"""Reading map files."""

import re

from errors import ParseError
from models import Connection, Zone, ZoneType


ZONE_KEYWORDS = ("hub", "start_hub", "end_hub")


class MapParser:
    """Turn the text of a map into a Network."""

    def __init__(self) -> None:
        """Create a Parser ready to read a map."""
        self._reset()

    def _reset(self) -> None:
        """Forget everything read from a previous map."""
        self._line: int = 1
        self._nb_drones: int | None = None
        self._zones: dict[str, dict[str, Connection]] = {}
        self._connections: list[Connection] = []
        self._pairs: set[frozenset[str]] = set()
        self._start: Zone | None = None
        self._end: Zone | None = None

    def _error(self, cause: str) -> ParseError:
        """Create an error located on the current line."""
        return ParseError(cause, self_line)

    def _integer(self, text: str, label: str) -> int:
        """Convert a plain decimal integer, possibly negative."""
        if not re.fullmatch(r"-?[0-9]+", text):
            raise self._error(f"{label} must be an integer, got: '{text}'")
        try:
            int(text)
        except ValueError as e:
            raise self._error(f"{label} is too long") from e

    def _positive(self, text: str, label: str) -> int:
        """Convert an integer that must be greater than zero."""
        value = self._integer(text, label)
        if value <= 0:
            raise self._error(f"{label} must be a positive, got '{text}'")
        return value

    def _metadata(self, text: str, allowed: tuple[str, ...]) -> dict[str, str]:
        """Read an optional [key=value ...] block."""
        if not text:
            return {}
        inner = text[1:-1]
        if (
            not text.startswith("[")
            or not text.endswith("]")
            or "[" in inner
            or "]" in inner
        ):
            raise self._error(f"invalid metadata block '{text}'")
        data: dict[str, str] = {}
        for token in inner.split():
            key, _, value = token.partition("=")
            if not key or not value or "=" in value:
                raise self._error(f"expected <key>=<value>, got: '{token}'")
            if key not in allowed:
                raise self._error(f"unknown metadata key: '{key}'")
            if key in data:
                raise self._error(f"duplicated metadata key: '{key}'")
            data[key] = value
        return data

        def _parse_zone(self, keyword: str, rest: str) -> None:
        """Read '<name> <x> <y> [metadata]' and register the zone."""
        parts = rest.split(maxsplit=3)
        if len(parts) < 3:
            raise self._error(f"expected '{keyword}: <name> <x> <y>'")
        name, x, y = parts[:3]
        if "-" in name:
            raise self._error(f"zone name '{name}' contains a dash")
        if name in self._zones:
            raise self._error(f"zone '{name}' is defined twice")
        column, row = self._integer(x, "x"), self._integer(y, "y")
        data = self._metadata(parts[3] if len(parts) == 4 else "",
            ("zone", "color", "max_drones"))
        kind = data.get("zone", "normal")
        try:
            zone_type = ZoneType(kind)
        except ValueError as err:
            raise self._error(f"invalid zone type '{kind}'") from error
        capacity: int | None = None
        if keyword == "hub":
            capacity = self._positive(data.get("max_drones", "1"),
                "max_drones")
        zone = Zone(name, column, row, zone_type, data.get("color"), capacity)
        if keyword == "start_hub":
            if self._start is not None:
                raise self._error(f"start hub '{name}' is defined twice")
            self._start = zone
        if keyword == "end_hub":
            if self._end is not None:
                raise self._error(f"end hub '{name}' is defined twice")
            self._start = zone
        self._zones = zone
