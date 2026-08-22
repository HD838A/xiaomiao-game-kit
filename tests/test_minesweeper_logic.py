import unittest

from device.games.minesweeper_logic import MinesweeperGame


class MinesweeperGameTests(unittest.TestCase):
    def test_board_has_six_rows_and_ten_mines(self):
        game = MinesweeperGame(1)
        self.assertEqual(48, game.CELL_COUNT)
        self.assertEqual(10, game.MINE_COUNT)
        self.assertFalse(game.mines_ready)

    def test_first_reveal_is_safe_and_protects_neighbors(self):
        game = MinesweeperGame(2)
        self.assertIn(game.reveal(0), ("reveal", "win"))
        self.assertNotIn(0, game.mines)
        self.assertTrue(game.mines_ready)
        self.assertTrue(all(neighbor not in game.mines for neighbor in game._neighbors(0)))

    def test_flagging_is_toggleable_and_capped_at_mine_count(self):
        game = MinesweeperGame(3)
        for index in range(game.MINE_COUNT):
            self.assertEqual("flag", game.toggle_flag(index))
        self.assertIsNone(game.toggle_flag(game.MINE_COUNT))
        self.assertEqual(0, game.remaining_mines)
        self.assertEqual("unflag", game.toggle_flag(0))
        self.assertEqual(1, game.remaining_mines)

    def test_revealing_a_mine_ends_the_game(self):
        game = MinesweeperGame(4)
        game.reveal(0)
        mine = next(iter(game.mines))
        self.assertEqual("mine", game.reveal(mine))
        self.assertFalse(game.alive)
        self.assertTrue(game.mines.issubset(game.revealed))

    def test_revealing_all_safe_cells_wins(self):
        game = MinesweeperGame(5)
        game.reveal(0)
        for index in range(game.CELL_COUNT):
            if index not in game.mines:
                game.reveal(index)
        self.assertTrue(game.won)
        self.assertTrue(game.cleared)

    def test_cursor_wraps_around_grid(self):
        game = MinesweeperGame(6)
        game.move("left")
        self.assertEqual(7, game.cursor)
        game.move("up")
        self.assertEqual(47, game.cursor)


if __name__ == "__main__":
    unittest.main()
