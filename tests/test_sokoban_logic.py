import sys
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from games.sokoban_logic import LEVELS, SokobanGame


TEST_LEVEL = (
    "#######",
    "#     #",
    "#  .  #",
    "#  $  #",
    "#  @  #",
    "#     #",
    "#######",
)


class SokobanGameTests(unittest.TestCase):
    def setUp(self):
        self.game = SokobanGame((TEST_LEVEL,))

    def test_player_can_walk_on_empty_floor(self):
        self.assertEqual("move", self.game.move("left"))
        self.assertEqual((2, 4), self.game.player)
        self.assertEqual(1, self.game.moves)

    def test_wall_blocks_player(self):
        self.game.player = (1, 1)
        self.assertEqual("blocked", self.game.move("left"))
        self.assertEqual((1, 1), self.game.player)
        self.assertEqual(0, self.game.moves)

    def test_box_cannot_be_pushed_into_wall(self):
        self.game.boxes = {(3, 1)}
        self.game.player = (3, 2)
        self.assertEqual("blocked", self.game.move("up"))
        self.assertEqual({(3, 1)}, self.game.boxes)

    def test_pushing_box_onto_target_completes_level(self):
        self.assertEqual("complete", self.game.move("up"))
        self.assertEqual({(3, 2)}, self.game.boxes)
        self.assertTrue(self.game.completed)
        self.assertEqual(1, self.game.moves)

    def test_completed_level_restarts_after_final_level(self):
        self.game.move("up")
        self.assertEqual("restart", self.game.next_level())
        self.assertEqual(0, self.game.level_index)
        self.assertFalse(self.game.completed)
        self.assertEqual((3, 4), self.game.player)

    def test_progress_round_trip_restores_position_boxes_and_moves(self):
        self.game.move("left")
        saved = self.game.serialize_progress()
        restored = SokobanGame((TEST_LEVEL,))
        self.assertTrue(restored.restore_progress(saved))
        self.assertEqual(self.game.player, restored.player)
        self.assertEqual(self.game.boxes, restored.boxes)
        self.assertEqual(self.game.moves, restored.moves)

    def test_invalid_progress_is_rejected(self):
        self.assertFalse(self.game.restore_progress("not a saved game"))

    def test_campaign_has_ten_progressively_larger_levels(self):
        self.assertEqual(10, len(LEVELS))
        box_counts = []
        for level in LEVELS:
            game = SokobanGame((level,))
            self.assertEqual(18, game.width)
            self.assertEqual(11, game.height)
            self.assertEqual(len(game.boxes), len(game.targets))
            self.assertFalse(game.completed)
            box_counts.append(len(game.boxes))
        self.assertEqual([1, 2, 2, 3, 3, 3, 4, 4, 4, 5], box_counts)


if __name__ == "__main__":
    unittest.main()
