import unittest

from device.games.catch_it_logic import CatchItGame


class CatchItGameTests(unittest.TestCase):
    def test_has_five_progressively_larger_goals(self):
        self.assertEqual([4, 5, 6, 7, 8], list(CatchItGame.GOALS))

    def test_catching_an_apple_increases_progress(self):
        game = CatchItGame()
        game.items = [[game.player_x, game.PLAYER_Y - 5, game.APPLE]]
        self.assertEqual("apple", game.step())
        self.assertEqual(1, game.caught)

    def test_non_apple_fruit_costs_a_life_and_third_one_ends_game(self):
        game = CatchItGame()
        for expected_lives in (2, 1):
            game.items = [[game.player_x, game.PLAYER_Y - 5, game.BANANA]]
            self.assertEqual("bad_fruit", game.step())
            self.assertEqual(expected_lives, game.lives)
        game.items = [[game.player_x, game.PLAYER_Y - 5, game.GRAPE]]
        self.assertEqual("over", game.step())
        self.assertTrue(game.over)

    def test_finishing_goal_clears_level_and_final_level_completes(self):
        game = CatchItGame(5)
        game.caught = game.goal - 1
        game.items = [[game.player_x, game.PLAYER_Y - 5, game.APPLE]]
        self.assertEqual("clear", game.step())
        self.assertTrue(game.cleared)
        self.assertEqual("complete", game.next_level())

    def test_basket_stays_on_screen(self):
        game = CatchItGame()
        game.move(-999)
        self.assertEqual(11, game.player_x)
        game.move(999)
        self.assertEqual(148, game.player_x)

    def test_falling_fruit_is_kept_for_the_next_frame(self):
        game = CatchItGame()
        game.items = [[20, 30, game.ORANGE]]
        self.assertEqual("move", game.step())
        self.assertEqual([[20, 32, game.ORANGE]], game.items)


if __name__ == "__main__":
    unittest.main()
