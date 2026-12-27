"""Reading map files."""

import re

from errors import ParseError
from models import Connection, Zone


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
