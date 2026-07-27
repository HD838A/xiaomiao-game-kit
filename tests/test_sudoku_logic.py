import unittest

from device.games.sudoku_logic import SudokuGame


class SudokuGameTests(unittest.TestCase):
    def test_has_a_standard_nine_by_nine_grid(self):
        game = SudokuGame()
        self.assertEqual(9, len(game.grid))
        self.assertEqual(9, len(game.grid[0]))
        self.assertEqual(27, len(game.BLANKS))

    def test_given_cells_cannot_be_changed(self):
        game = SudokuGame()
        game.row, game.column = 0, 0
        self.assertTrue(game.is_given())
        self.assertEqual("given", game.cycle_current())
        self.assertEqual(5, game.grid[0][0])

    def test_wrong_number_is_reported_and_marked_invalid(self):
        game = SudokuGame()
        game.row, game.column = 0, 2
        self.assertEqual("wrong", game.cycle_current())
        self.assertFalse(game.is_valid_at(0, 2))

    def test_filling_every_blank_with_the_solution_completes_game(self):
        game = SudokuGame()
        for row, column in game.BLANKS:
            game.grid[row][column] = game.SOLUTION[row][column]
        self.assertTrue(game.is_complete())
        game.row, game.column = game.BLANKS[-1]
        game.grid[game.row][game.column] = 0
        target = game.SOLUTION[game.row][game.column]
        for _ in range(target):
            event = game.cycle_current()
        self.assertEqual("complete", event)
        self.assertTrue(game.completed)

    def test_cursor_wraps_at_grid_edges(self):
        game = SudokuGame()
        game.row, game.column = 0, 0
        game.move(-1, -1)
        self.assertEqual((8, 8), (game.row, game.column))


if __name__ == "__main__":
    unittest.main()
