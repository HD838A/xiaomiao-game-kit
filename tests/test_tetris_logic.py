import sys
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from games.tetris_logic import TetrisGame


class TetrisGameTests(unittest.TestCase):
    def test_piece_can_move_and_rotate_on_empty_board(self):
        game = TetrisGame(1)
        start_x = game.piece_x
        self.assertTrue(game.move(-1, 0))
        self.assertEqual(start_x - 1, game.piece_x)
        self.assertTrue(game.rotate())

    def test_completed_line_awards_ten_points(self):
        game = TetrisGame(1)
        game.board[-1] = [1] * game.WIDTH
        self.assertEqual(1, game.clear_completed_lines())
        self.assertEqual(10, game.score)
        self.assertEqual(1, game.lines)

    def test_hundred_points_wins(self):
        game = TetrisGame(1)
        for row in range(game.HEIGHT - 10, game.HEIGHT):
            game.board[row] = [1] * game.WIDTH
        self.assertEqual(10, game.clear_completed_lines())
        self.assertEqual(100, game.score)
        self.assertTrue(game.won)

    def test_hard_drop_locks_and_spawns_next_piece(self):
        game = TetrisGame(1)
        self.assertIn(game.hard_drop(), ("lock", "clear", "win", "game_over"))
        self.assertTrue(any(any(row) for row in game.board))
