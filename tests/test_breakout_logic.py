import sys
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from games.breakout_logic import BreakoutGame


class BreakoutGameTests(unittest.TestCase):
    def test_ball_waits_for_launch(self):
        game = BreakoutGame()
        position = (game.ball_x, game.ball_y)
        self.assertEqual("idle", game.step())
        self.assertEqual(position, (game.ball_x, game.ball_y))

    def test_paddle_is_clamped(self):
        game = BreakoutGame()
        game.move_paddle(-999)
        self.assertEqual(0, game.paddle_x)
        game.move_paddle(999)
        self.assertEqual(game.WIDTH - game.PADDLE_W, game.paddle_x)

    def test_brick_hit_scores(self):
        game = BreakoutGame()
        game.launched = True
        game.ball_x = 1
        game.ball_y = game.BRICK_TOP + game.BRICK_H
        game.ball_dx = 0
        game.ball_dy = -2
        before = len(game.bricks)
        self.assertEqual("brick", game.step())
        self.assertEqual(before - 1, len(game.bricks))
        self.assertEqual(10, game.score)

    def test_brick_hit_from_left_reverses_horizontal_direction(self):
        game = BreakoutGame()
        game.launched = True
        game.bricks = {(1, 0), (7, 3)}
        game.ball_x = 15
        game.ball_y = game.BRICK_TOP + 1
        game.ball_dx = 2
        game.ball_dy = 0

        self.assertEqual("brick", game.step())
        self.assertEqual(-2, game.ball_dx)
        self.assertEqual(0, game.ball_dy)

    def test_brick_hit_from_right_reverses_horizontal_direction(self):
        game = BreakoutGame()
        game.launched = True
        game.bricks = {(1, 0), (7, 3)}
        game.ball_x = 39
        game.ball_y = game.BRICK_TOP + 1
        game.ball_dx = -2
        game.ball_dy = 0

        self.assertEqual("brick", game.step())
        self.assertEqual(2, game.ball_dx)
        self.assertEqual(0, game.ball_dy)

    def test_missing_ball_ends_game(self):
        game = BreakoutGame()
        game.launched = True
        game.ball_y = game.HEIGHT + 1
        game.ball_dy = 2
        self.assertEqual("dead", game.step())
        self.assertFalse(game.alive)


if __name__ == "__main__":
    unittest.main()
