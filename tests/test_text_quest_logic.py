import unittest

from device.games.text_quest_logic import TextQuestGame


class TextQuestGameTests(unittest.TestCase):
    def test_safe_route_reaches_the_shrine_and_can_clear(self):
        game = TextQuestGame()
        self.assertEqual("next", game.choose())
        self.assertEqual("OLD BRIDGE", game.title)
        self.assertEqual("next", game.choose())
        self.assertEqual("STAR SHRINE", game.title)
        self.assertEqual("clear", game.choose())
        self.assertTrue(game.cleared)

    def test_cave_route_ends_the_one_life_adventure(self):
        game = TextQuestGame()
        game.move_selection(1)
        self.assertEqual("over", game.choose())
        self.assertEqual(0, game.hp)
        self.assertTrue(game.over)

    def test_rest_keeps_the_single_life_without_leaving_the_shrine(self):
        game = TextQuestGame()
        game.scene = 3
        game.move_selection(1)
        self.assertEqual("next", game.choose())
        self.assertEqual(1, game.hp)
        self.assertEqual("STAR SHRINE", game.title)

    def test_selection_wraps_and_zero_hp_ends_the_game(self):
        game = TextQuestGame()
        game.move_selection(-1)
        self.assertEqual(1, game.selection)
        self.assertEqual("over", game.choose())
        self.assertTrue(game.over)


if __name__ == "__main__":
    unittest.main()
