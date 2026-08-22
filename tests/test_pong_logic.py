import unittest

from device.games.pong_logic import PongGame


class PongGameTests(unittest.TestCase):
    def test_game_starts_and_player_paddle_stays_in_bounds(self):
        game = PongGame()
        self.assertIsNone(game.step())
        game.move_player(-1000)
        self.assertEqual(game.PADDLE_LIMIT_TOP, game.player_y)
        game.move_player(1000)
        self.assertEqual(game.PADDLE_LIMIT_BOTTOM, game.player_y)
        self.assertEqual("start", game.start())
        self.assertEqual("move", game.step())

    def test_player_paddle_returns_ball_and_ai_can_score(self):
        game = PongGame()
        game.start()
        game.player_y = 50
        game.ball_x = 13
        game.ball_y = 55
        game.ball_dx = -2
        game.ball_dy = 0
        self.assertEqual("move", game.step())
        self.assertGreater(game.ball_dx, 0)

        game.ball_x = -PongGame.BALL_SIZE - 1
        game.ball_dx = -2
        self.assertEqual("ai_point", game.step())
        self.assertEqual(1, game.ai_score)

    def test_first_to_five_wins_and_requires_restart(self):
        game = PongGame()
        game.start()
        for _ in range(game.WIN_SCORE - 1):
            game.ball_x = game.WIDTH + 1
            self.assertEqual("player_point", game.step())
        game.ball_x = game.WIDTH + 1
        self.assertEqual("win", game.step())
        self.assertTrue(game.over)
        self.assertEqual("player", game.winner)
        self.assertIsNone(game.step())
        game.start()
        self.assertFalse(game.over)
        self.assertEqual(0, game.player_score)


if __name__ == "__main__":
    unittest.main()
