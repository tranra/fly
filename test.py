"""Check that playable maps finish and that invalid maps are rejected."""

import re
import unittest
from pathlib import Path

from config import Drone, Map
from path_finding import Algos
from utils import Tools


ROOT = Path(__file__).resolve().parent
MAPS = ROOT / "maps"
MOVE = re.compile(r"^D\d+-\S+$")


def load(path: Path) -> Map:
    """Parse a map file and return the configured map."""
    tool = Tools()
    raw = tool.get_data(path)
    return Map.config(
        raw,
        tool.get_hub_data(raw),
        tool.get_connection_data(raw),
    )


def playable_maps() -> list[Path]:
    """Return the maps that the program is expected to solve."""
    folders = ["easy", "medium", "hard", "challenger"]
    found: list[Path] = []
    for folder in folders:
        found.extend(sorted((MAPS / folder).glob("*.txt")))
    return found


class TestEveryMap(unittest.TestCase):
    """Run the same checks on every provided map."""

    def test_playable_maps_deliver_every_drone(self) -> None:
        """Each playable map finishes with a valid movement list."""
        for path in playable_maps():
            with self.subTest(map=str(path.relative_to(ROOT))):
                game = load(path)
                neighbors = game.find_neighbors(game.connections, game.hubs)
                way = Algos.use_dijkstra(game, neighbors, game.start)
                self.assertTrue(way)
                drones = [
                    Drone.config_drone(i, list(way))
                    for i in range(game.nb_drones)
                ]

                turns = 0
                while not all(drone.delivered for drone in drones):
                    moves = Algos.play_turn(drones, game, neighbors)
                    for move in moves:
                        self.assertRegex(move, MOVE)
                    turns += 1
                    self.assertLess(turns, 200)

                self.assertEqual(len(drones), game.nb_drones)
                self.assertTrue(all(drone.delivered for drone in drones))

    def test_error_maps_are_rejected(self) -> None:
        """Each err_ map must raise during parsing."""
        for path in sorted((MAPS / "test_maps").glob("err_*.txt")):
            with self.subTest(map=path.name):
                with self.assertRaises((ValueError, Exception)):
                    load(path)


if __name__ == "__main__":
    unittest.main()
