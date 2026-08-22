import unittest

from device.games.block_world_logic import BlockWorldGame


class BlockWorldGameTests(unittest.TestCase):
    def test_starts_in_an_empty_cell_and_has_borders(self):
        game = BlockWorldGame()
        self.assertEqual(game.block_at(game.player_x, game.player_y), game.AIR)
        self.assertEqual(game.block_at(0, 0), game.STONE)
        self.assertEqual(game.block_at(game.WIDTH - 1, 5), game.STONE)

    def test_move_changes_facing_and_blocks_solid_cells(self):
        game = BlockWorldGame()
        self.assertTrue(game.move("up"))
        self.assertEqual((game.player_x, game.player_y), (3, 3))
        self.assertTrue(game.move("down"))
        self.assertEqual(game.facing, "down")

    def test_mining_adds_resource_and_clears_target(self):
        game = BlockWorldGame()
        game.player_x, game.player_y = 3, 4
        self.assertEqual(game.action(), "mine")
        self.assertEqual(game.block_at(4, 4), game.AIR)
        self.assertEqual(game.inventory[game.DIRT], 1)
        self.assertEqual(game.mined, 1)

    def test_mining_grass_is_kept_as_a_separate_inventory_category(self):
        game = BlockWorldGame()
        game.player_x, game.player_y = 2, 4
        game.facing = "up"
        self.assertEqual(game.action(), "mine")
        self.assertEqual(game.inventory[game.GRASS], 1)
        self.assertEqual(game.inventory[game.DIRT], 0)

    def test_action_places_dirt_in_an_empty_target(self):
        game = BlockWorldGame()
        game.player_x, game.player_y = 3, 4
        game.action()
        self.assertEqual(game.action(), "place")
        self.assertEqual(game.block_at(4, 4), game.DIRT)
        self.assertEqual(game.inventory[game.DIRT], 0)
        self.assertEqual(game.placed, 1)

    def test_mining_has_no_goal_or_end_state(self):
        game = BlockWorldGame()
        targets = [(4, 4), (7, 4), (10, 4), (14, 4), (17, 4),
                   (3, 7), (6, 7), (9, 7), (13, 7), (16, 7)]
        for x, y in targets:
            game.player_x, game.player_y = x - 1, y
            game.facing = "right"
            event = game.action()
        self.assertEqual(event, "mine")
        self.assertFalse(hasattr(game, "won"))
        self.assertEqual(game.move("left"), True)


if __name__ == "__main__":
    unittest.main()
