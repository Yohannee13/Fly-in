"""Reading map files."""

from models import Connection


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
