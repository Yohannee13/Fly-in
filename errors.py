"""Personalized exceptions raised."""


class FlyInError(Exception):
    """Base class for all the errors shown to the user."""


class ParseError(FlyInError):
    """Error for when a map isn't readable or doesn't follow the format."""

    def __init__(self, cause: str, line: int | None = None):
        """Store the cause and the line number, if a line is at fault.

        Args:
            cause: What went wrong.
            line: 1-based line number, or None if the file is unreadable.
        """
        self.cause = cause
        self.line = line
        where = "" if line is None else f"line {line}: "
        super().__init__(where + cause)


class SimulationError(FlyInError):
    """Drone plans that the engine cannot execute within the rules."""


class ValidationError(FlyInError):
    """An output that breaks a rule of the simulation."""
