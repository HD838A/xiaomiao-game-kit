import unittest

from device.games.dice_duel_logic import DiceDuelGame


class DiceDuelGameTests(unittest.TestCase):
    def _finish_roll(self, game):
        event = None
        for _ in range(game.ROLL_FRAMES):
            event = game.roll_step()
        return event

    def test_two_players_start_with_five_dollars(self):
        game = DiceDuelGame()
        self.assertEqual([5, 5], game.money)

    def test_players_lock_in_their_guesses_before_starting(self):
        game = DiceDuelGame()
        self.assertEqual("p2", game.confirm_guess())
        game.toggle_guess()
        self.assertEqual("ready", game.confirm_guess())
        self.assertEqual("rolling", game.start_roll())

    def test_dice_always_roll_values_between_one_and_six(self):
        game = DiceDuelGame(seed=4)
        game.confirm_guess()
        game.confirm_guess()
        game.start_roll()
        self._finish_roll(game)
        self.assertTrue(all(1 <= die <= 6 for die in game.dice))
        self.assertEqual(sum(game.dice), game.total)

    def test_correct_player_receives_one_dollar(self):
        game = DiceDuelGame(seed=7)
        game.confirm_guess()
        game.toggle_guess()
        game.confirm_guess()
        game.start_roll()
        self._finish_roll(game)
        correct = 0 if game.guesses[0] == game.is_big else 1
        self.assertEqual(6, game.money[correct])
        self.assertEqual(4, game.money[1 - correct])

    def test_same_guess_does_not_transfer_money(self):
        game = DiceDuelGame(seed=3)
        game.confirm_guess()
        game.confirm_guess()
        game.start_roll()
        self._finish_roll(game)
        self.assertIsNone(game.winner)
        self.assertEqual([5, 5], game.money)

    def test_money_zero_ends_game(self):
        game = DiceDuelGame(seed=5)
        game.money = [1, 5]
        game.confirm_guess()
        game.toggle_guess()
        game.confirm_guess()
        game.start_roll()
        self._finish_roll(game)
        self.assertEqual(1, game.winner)
        self.assertEqual(1, game.game_winner)
        self.assertEqual([0, 6], game.money)


if __name__ == "__main__":
    unittest.main()
