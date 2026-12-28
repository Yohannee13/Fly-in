"""Reading of map files."""

import re
from collections.abc import Iterable

from errors import ParseError
from models import Connection, Network, Zone, ZoneType

ZONE_KEYWORDS = ("start_hub", "end_hub", "hub")


class MapParser:
    """Turn the text of a map into a Network."""

    def __init__(self) -> None:
        """Create a parser ready to read a map."""
        self._reset()

    def _reset(self) -> None:
        """Forget everything read from a previous map."""
        self._line = 1
        self._nb_drones: int | None = None
        self._zones: dict[str, Zone] = {}
        self._connections: list[Connection] = []
        self._pairs: set[frozenset[str]] = set()
        self._start: Zone | None = None
        self._end: Zone | None = None

    def parse_file(self, path: str) -> Network:
        """Read and parse the map stored at path.

        Raises:
            ParseError: The file cannot be read or is invalid.
        """
        try:
            with open(path, encoding="utf-8-sig") as file:
                return self.parse(file)
        except (OSError, UnicodeDecodeError) as error:
            raise ParseError(f"cannot read '{path}': {error}") from error

    def parse(self, lines: Iterable[str]) -> Network:
        """Parse a map given line by line.

        Raises:
            ParseError: The map is invalid.
        """
        self._reset()
        for number, raw in enumerate(lines, start=1):
            self._line = number
            text = raw.split("#", 1)[0].strip()
            if text:
                self._parse_line(text)
        return self._build()

    def _error(self, cause: str) -> ParseError:
        """Create an error located on the current line."""
        return ParseError(cause, self._line)

    def _parse_line(self, text: str) -> None:
        """Send one meaningful line to the matching handler."""
        keyword, colon, rest = text.partition(":")
        if not colon:
            raise self._error("expected '<keyword>: <value>'")
        rest = rest.strip()
        if self._nb_drones is None:
            if keyword != "nb_drones":
                raise self._error("the first line must be 'nb_drones: <n>'")
            self._nb_drones = self._positive(rest, "nb_drones")
        elif keyword == "nb_drones":
            raise self._error("nb_drones is defined twice")
        elif keyword in ZONE_KEYWORDS:
            self._parse_zone(keyword, rest)
        elif keyword == "connection":
            self._parse_connection(rest)
        else:
            raise self._error(f"unknown keyword '{keyword}'")

    def _integer(self, text: str, label: str) -> int:
        """Convert a plain decimal integer, possibly negative."""
        if not re.fullmatch(r"-?[0-9]+", text):
            raise self._error(f"{label} must be an integer, got '{text}'")
        try:
            return int(text)
        except ValueError as error:
            raise self._error(f"{label} is too long") from error

    def _positive(self, text: str, label: str) -> int:
        """Convert an integer that must be greater than zero."""
        value = self._integer(text, label)
        if value <= 0:
            raise self._error(f"{label} must be positive, got '{text}'")
        return value

    def _metadata(self, text: str,
                  allowed: tuple[str, ...]) -> dict[str, str]:
        """Read an optional '[key=value ...]' block."""
        if not text:
            return {}
        inner = text[1:-1]
        if (not text.startswith("[") or not text.endswith("]")
                or "[" in inner or "]" in inner):
            raise self._error(f"invalid metadata block '{text}'")
        data: dict[str, str] = {}
        for token in inner.split():
            key, _, value = token.partition("=")
            if not key or not value or "=" in value:
                raise self._error(f"expected key=value, got '{token}'")
            if key not in allowed:
                raise self._error(f"unknown metadata key '{key}'")
            if key in data:
                raise self._error(f"metadata key '{key}' is repeated")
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
        except ValueError as error:
            raise self._error(f"invalid zone type '{kind}'") from error
        capacity: int | None = None
        if keyword == "hub":
            capacity = self._positive(data.get("max_drones", "1"),
                                      "max_drones")
        zone = Zone(name, column, row, zone_type, data.get("color"), capacity)
        if keyword == "start_hub":
            if self._start is not None:
                raise self._error("start_hub is defined twice")
            self._start = zone
        elif keyword == "end_hub":
            if self._end is not None:
                raise self._error("end_hub is defined twice")
            self._end = zone
        self._zones[name] = zone

    def _parse_connection(self, rest: str) -> None:
        """Read '<zone1>-<zone2> [metadata]' and register the link."""
        parts = rest.split(maxsplit=1)
        names = parts[0].split("-") if parts else []
        if len(names) != 2 or not all(names):
            raise self._error("expected 'connection: <zone1>-<zone2>'")
        first, second = names
        for name in names:
            if name not in self._zones:
                raise self._error(f"zone '{name}' is not defined yet")
        if first == second:
            raise self._error(f"zone '{first}' is connected to itself")
        pair = frozenset(names)
        if pair in self._pairs:
            raise self._error(f"connection {first}-{second} is duplicated")
        data = self._metadata(parts[1] if len(parts) == 2 else "",
                              ("max_link_capacity",))
        capacity = self._positive(data.get("max_link_capacity", "1"),
                                  "max_link_capacity")
        self._pairs.add(pair)
        self._connections.append(Connection(first, second, capacity))

    def _build(self) -> Network:
        """Check the required lines were found and create the network."""
        if self._nb_drones is None:
            raise self._error("missing nb_drones")
        if self._start is None:
            raise self._error("missing start_hub (reached end of file)")
        if self._end is None:
            raise self._error("missing end_hub (reached end of file)")
        return Network(self._nb_drones, self._zones, self._connections,
                       self._start, self._end)
