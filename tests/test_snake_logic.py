import sys
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from games.snake_logic import SnakeGame


class SnakeGameTests(unittest.TestCase):
    def test_moves_one_cell(self):
        game = SnakeGame(seed=1)
        game.food = (0, 0)
        game.step()
        self.assertEqual((11, 7), game.snake[0])
        self.assertEqual(3, len(game.snake))

    def test_cannot_reverse_directly(self):
        game = SnakeGame(seed=1)
        game.turn("left")
        game.step()
        self.assertEqual((11, 7), game.snake[0])

    def test_eating_grows_and_scores(self):
        game = SnakeGame(seed=1)
        game.food = (11, 7)
        event = game.step()
        self.assertEqual("food", event)
        self.assertEqual(4, len(game.snake))
        self.assertEqual(1, game.score)

    def test_wall_collision_ends_game(self):
        game = SnakeGame(seed=1)
        game.snake = [(19, 7), (18, 7), (17, 7)]
        game.food = (0, 0)
        self.assertEqual("dead", game.step())
        self.assertFalse(game.alive)


if __name__ == "__main__":
    unittest.main()
