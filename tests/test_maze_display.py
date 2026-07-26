import sys
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from games.maze import ARROW_PIXELS, CELL, _arrow_cell


class MazeDisplayTests(unittest.TestCase):
    def test_hint_arrows_stay_inside_the_target_corridor_cell(self):
        marker_size = CELL - 2
        for pixels in ARROW_PIXELS.values():
            self.assertTrue(pixels)
            for x, y in pixels:
                self.assertGreaterEqual(x, 0)
                self.assertLess(x, marker_size)
                self.assertGreaterEqual(y, 0)
                self.assertLess(y, marker_size)

    def test_hint_arrow_is_placed_in_the_next_corridor_cell(self):
        self.assertEqual((8, 5), _arrow_cell((7, 5), "right"))
        self.assertEqual((7, 4), _arrow_cell((7, 5), "up"))


if __name__ == "__main__":
    unittest.main()
