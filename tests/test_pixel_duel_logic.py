import unittest

from device.games.pixel_duel_logic import PixelDuelGame


class PixelDuelGameTests(unittest.TestCase):
    def test_has_three_battles_and_the_final_one_can_be_completed(self):
        game = PixelDuelGame()
        self.assertEqual(3, len(game.ENEMIES))
        for battle in range(1, 4):
            game.enemy_hp = 1
            event = game.take_turn("ATTACK")
            if battle < 3:
                self.assertEqual("victory", event)
                self.assertEqual("next", game.next_battle())
            else:
                self.assertEqual("complete", event)
        self.assertTrue(game.cleared)

    def test_magic_uses_mp_and_healing_cannot_exceed_maximum_hp(self):
        game = PixelDuelGame()
        game.player_hp = 27
        self.assertEqual("heal", game.take_turn("HEAL"))
        # 治疗先补到上限，随后本回合敌人反击造成 4 点伤害。
        self.assertEqual(26, game.player_hp)
        self.assertEqual(5, game.player_mp)
        self.assertEqual("magic", game.take_turn("MAGIC"))
        self.assertEqual(3, game.player_mp)

    def test_enemy_can_defeat_the_hero(self):
        game = PixelDuelGame()
        game.player_hp = 1
        self.assertEqual("defeat", game.take_turn("ATTACK"))
        self.assertTrue(game.over)

    def test_selection_wraps_between_actions(self):
        game = PixelDuelGame()
        game.move_selection(-1)
        self.assertEqual(2, game.selection)
        game.move_selection(1)
        self.assertEqual(0, game.selection)

    def test_magic_focused_strategy_can_clear_the_whole_campaign(self):
        game = PixelDuelGame()
        while not game.cleared:
            event = game.take_turn("MAGIC")
            if event == "victory":
                self.assertEqual("next", game.next_battle())
            self.assertFalse(game.over)
        self.assertTrue(game.cleared)


if __name__ == "__main__":
    unittest.main()
