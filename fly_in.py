"""Entry point of Fly-in."""

import argparse
import sys

from errors import FlyInError
from parser import MapParser


class Application:
    """Connect the command line to the rest of the program."""

    def run(self, arguments: list[str]) -> int:
        """Load the requested map and return the exit status."""
        options = argparse.ArgumentParser(description="Route drones.")
        options.add_argument("--map", help="path of the map file")
        path: str = options.parse_args(arguments).map
        try:
            network = MapParser().parse_file(path)
        except FlyInError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
        except KeyboardInterrupt:
            return 130
        print(f"{network.nb_drones} drones, {len(network.zones)} zones, "
              f"{len(network.connections)} connections")
        return 0


if __name__ == "__main__":
    sys.exit(Application().run(sys.argv[1:]))
