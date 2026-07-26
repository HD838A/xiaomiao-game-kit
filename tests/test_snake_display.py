import sys
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from games.snake import CELL, LEFT, TOP
from games.snake_logic import SnakeGame


class SnakeDisplayTests(unittest.TestCase):
    def test_complete_border_fits_around_the_playfield(self):
        width = SnakeGame.WIDTH * CELL
        height = SnakeGame.HEIGHT * CELL
        self.assertGreater(LEFT, 0)
        self.assertLess(LEFT + width, 160)
        self.assertGreater(TOP - 1, 12)  # Text drawn at y=4 occupies the header.
        self.assertLess(TOP + height, 128)


if __name__ == "__main__":
    unittest.main()
