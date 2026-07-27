import unittest

from device.games.star_run_logic import StarRunGame


class StarRunGameTests(unittest.TestCase):
    def test_has_five_clearable_levels(self):
        self.assertEqual(5, len(StarRunGame.GOALS))
        self.assertEqual([4, 5, 6, 7, 8], list(StarRunGame.GOALS))

    def test_collecting_enough_stars_clears_a_level(self):
        game = StarRunGame()
        game.stars = game.goal - 1
        game.items = [[game.player_x, game.PLAYER_Y - 6, False]]
        self.assertEqual("clear", game.step())
        self.assertTrue(game.cleared)

    def test_bomb_ends_the_one_life_game(self):
        game = StarRunGame()
        game.items = [[game.player_x, game.PLAYER_Y - 6, True]]
        self.assertEqual("over", game.step())
        self.assertTrue(game.over)

    def test_final_level_reports_completed_campaign(self):
        game = StarRunGame(5)
        game.cleared = True
        self.assertEqual("complete", game.next_level())

    def test_each_level_has_a_timer_and_timeout_ends_the_level(self):
        game = StarRunGame(1)
        self.assertEqual(18, game.seconds_left)
        self.assertEqual("timeout", game.step(18000))
        self.assertTrue(game.over)
        self.assertTrue(game.timed_out)

    def test_next_level_resets_to_its_own_time_limit(self):
        game = StarRunGame(1)
        game.cleared = True
        self.assertEqual("next", game.next_level())
        self.assertEqual(20, game.seconds_left)

    def test_player_stays_inside_screen(self):
        game = StarRunGame()
        game.move(-999)
        self.assertEqual(8, game.player_x)
        game.move(999)
        self.assertEqual(151, game.player_x)


if __name__ == "__main__":
    unittest.main()
