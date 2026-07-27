import unittest

from device.games.pinball_logic import PinballGame


class PinballGameTests(unittest.TestCase):
    def test_launch_starts_the_ball(self):
        game = PinballGame()
        self.assertTrue(game.held)
        self.assertTrue(game.launch())
        self.assertFalse(game.held)
        self.assertEqual(-8, game.vy)
        self.assertEqual("move", game.step())

    def test_launch_lane_has_no_bumper_before_the_top(self):
        game = PinballGame()
        game.launch()
        events = []
        while game.ball_y > game.TOP + 3:
            events.append(game.step())
        self.assertNotIn("hit", events)

    def test_right_flipper_catches_the_launch_lane_return(self):
        game = PinballGame()
        game.launch()
        game.ball_x, game.ball_y = 146, 101
        game.vx, game.vy = 1, 5
        self.assertEqual("hit", game.step())
        self.assertLess(game.vy, 0)

    def test_bumper_only_scores_once_until_the_ball_leaves_it(self):
        game = PinballGame()
        game.launch()
        game.ball_x, game.ball_y = game.BUMPERS[0]
        game.vx, game.vy = 0, 0
        self.assertEqual("hit", game.step())
        game.ball_x, game.ball_y = game.BUMPERS[0]
        game.vx, game.vy = 0, 0
        self.assertEqual("move", game.step())
        self.assertEqual(10, game.score)

    def test_bumper_scores_ten_points(self):
        game = PinballGame()
        game.launch()
        game.ball_x, game.ball_y = game.BUMPERS[0]
        game.vx, game.vy = 1, 0
        self.assertEqual("hit", game.step())
        self.assertEqual(10, game.score)
        self.assertLess(game.vy, 0)

    def test_active_left_flipper_returns_descending_ball(self):
        game = PinballGame()
        game.launch()
        game.set_flippers(True, False)
        game.ball_x, game.ball_y = 45, 94
        game.vx, game.vy = 0, 2
        self.assertEqual("hit", game.step())
        self.assertLess(game.vy, 0)

    def test_third_lost_ball_ends_game(self):
        game = PinballGame()
        for expected in ("lost_ball", "lost_ball", "game_over"):
            game.launch()
            game.ball_y = game.BOTTOM + 5
            game.vy = 5
            self.assertEqual(expected, game.step())
        self.assertTrue(game.game_over)

    def test_reaching_150_points_wins(self):
        game = PinballGame()
        game.launch()
        game.score = 140
        bumper_x, bumper_y = game.BUMPERS[0]
        game.ball_x, game.ball_y = bumper_x, bumper_y
        game.vx, game.vy = 1, 0
        self.assertEqual("win", game.step())
        self.assertTrue(game.won)


if __name__ == "__main__":
    unittest.main()
