import unittest

from device.games.game2048_logic import Game2048


class Game2048Tests(unittest.TestCase):
    def _empty_game(self):
        game = Game2048(1)
        game.board = [[0] * 4 for _ in range(4)]
        game._spawn = lambda: False
        return game

    def test_starts_with_two_tiles(self):
        game = Game2048(7)
        self.assertEqual(2, sum(value != 0 for row in game.board for value in row))

    def test_merges_only_one_pair_per_tile(self):
        game = self._empty_game()
        game.board[0] = [2, 2, 2, 0]
        self.assertEqual("move", game.move("left"))
        self.assertEqual([4, 2, 0, 0], game.board[0])
        self.assertEqual(4, game.score)

    def test_move_right_merges_toward_right_edge(self):
        game = self._empty_game()
        game.board[2] = [2, 0, 2, 2]
        self.assertEqual("move", game.move("right"))
        self.assertEqual([0, 0, 2, 4], game.board[2])

    def test_reaching_2048_wins(self):
        game = self._empty_game()
        game.board[0] = [1024, 1024, 0, 0]
        self.assertEqual("win", game.move("left"))
        self.assertTrue(game.won)

    def test_full_board_without_merges_is_game_over(self):
        game = self._empty_game()
        game.board = [
            [2, 4, 2, 4], [4, 2, 4, 2],
            [2, 4, 2, 4], [4, 2, 4, 2],
        ]
        self.assertEqual("over", game.move("left"))
        self.assertTrue(game.over)


if __name__ == "__main__":
    unittest.main()
