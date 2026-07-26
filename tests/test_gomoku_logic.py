import sys
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from games.gomoku_logic import GomokuGame


class GomokuGameTests(unittest.TestCase):
    def test_place_switches_turn_and_rejects_occupied_point(self):
        game = GomokuGame(GomokuGame.MODE_TWO_PLAYER)
        self.assertEqual("move", game.place(7, 7))
        self.assertEqual(GomokuGame.WHITE, game.current)
        self.assertEqual("invalid", game.place(7, 7))
        self.assertEqual(1, game.moves)

    def test_five_in_a_row_wins(self):
        game = GomokuGame(GomokuGame.MODE_TWO_PLAYER)
        for x in range(4):
            game.board[6][x] = GomokuGame.BLACK
        game.current = GomokuGame.BLACK
        game.moves = 4
        self.assertEqual("win", game.place(4, 6))
        self.assertEqual(GomokuGame.BLACK, game.winner)
        self.assertEqual("invalid", game.place(5, 6))

    def test_ai_takes_immediate_winning_move(self):
        game = GomokuGame()
        for x in range(3, 7):
            game.board[7][x] = GomokuGame.WHITE
        game.current = GomokuGame.WHITE
        move = game.choose_ai_move()
        self.assertIn(move[:2], ((2, 7), (7, 7)))
        self.assertEqual("win", move[2])
        self.assertEqual(GomokuGame.WHITE, game.winner)

    def test_ai_blocks_immediate_black_win(self):
        game = GomokuGame()
        for x in range(4, 8):
            game.board[7][x] = GomokuGame.BLACK
        game.current = GomokuGame.WHITE
        move = game.choose_ai_move()
        self.assertIn(move[:2], ((3, 7), (8, 7)))
        self.assertEqual(GomokuGame.WHITE, game.board[move[1]][move[0]])
        self.assertEqual(GomokuGame.BLACK, game.current)

    def test_ai_prefers_center_on_empty_board(self):
        game = GomokuGame()
        game.current = GomokuGame.WHITE
        move = game.choose_ai_move()
        self.assertEqual((7, 7), move[:2])

    def test_ai_difficulty_is_configurable(self):
        for difficulty in GomokuGame.DIFFICULTIES:
            game = GomokuGame(difficulty=difficulty)
            self.assertEqual(difficulty, game.difficulty)
        with self.assertRaises(ValueError):
            GomokuGame(difficulty="impossible")


if __name__ == "__main__":
    unittest.main()
