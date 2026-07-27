import unittest

from device.games.jump_quest_logic import JumpQuestGame


class JumpQuestGameTests(unittest.TestCase):
    def test_has_five_finishable_levels(self):
        game = JumpQuestGame()
        self.assertEqual(5, game.level_count)
        self.assertTrue(game.on_ground)

    def test_jump_only_starts_from_a_platform(self):
        game = JumpQuestGame()
        self.assertTrue(game.jump())
        self.assertLess(game.vy, 0)
        self.assertFalse(game.jump())

    def test_landing_on_platform_stops_fall(self):
        game = JumpQuestGame()
        game.player_x = 120
        game.player_y = 80
        game.vy = 5
        self.assertEqual("move", game.step())
        self.assertEqual(94 - game.PLAYER_H, game.player_y)
        self.assertTrue(game.on_ground)

    def test_reaching_flag_clears_level(self):
        game = JumpQuestGame()
        game.player_x = game.goal_x - game.PLAYER_W
        self.assertEqual("clear", game.step())
        self.assertTrue(game.cleared)

    def test_falling_with_last_life_ends_game(self):
        game = JumpQuestGame()
        game.lives = 1
        game.player_y = game.HEIGHT + 1
        self.assertEqual("over", game.step())
        self.assertTrue(game.over)

    def test_final_level_has_campaign_completion(self):
        game = JumpQuestGame()
        game.level_index = game.level_count - 1
        game.reset_level()
        game.cleared = True
        self.assertEqual("complete", game.next_level())


if __name__ == "__main__":
    unittest.main()
