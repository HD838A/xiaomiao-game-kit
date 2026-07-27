import sys
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from games.maze_logic import LEVELS, MazeGame, generate_campaign


TEST_LEVEL = (
    "#######",
    "#S G###",
    "# #####",
    "#   ###",
    "#######",
)


class MazeGameTests(unittest.TestCase):
    def test_campaign_has_five_levels(self):
        self.assertEqual(5, len(LEVELS))
        main_route_lengths = []
        decoy_lengths = []
        for level in LEVELS:
            game = MazeGame((level,))
            self.assertEqual(19, game.width)
            self.assertEqual(13, game.height)
            self.assertEqual(3, game.lives)
            self.assertGreaterEqual(len(game.main_path), 31)
            self.assertNotIn(game.start, game.wrong_path)
            self.assertNotIn(game.goal, game.wrong_path)
            main_route_lengths.append(len(game.main_path))
            decoy_lengths.append(len(game.wrong_path))
        self.assertEqual(sorted(main_route_lengths), main_route_lengths)
        self.assertEqual(sorted(decoy_lengths), decoy_lengths)

    def test_each_new_session_generates_a_different_rule_compliant_campaign(self):
        first = MazeGame()
        second = MazeGame()
        self.assertNotEqual(first.levels, second.levels)
        for campaign in (first.levels, second.levels, generate_campaign(8021)):
            self.assertEqual(5, len(campaign))
            route_lengths = []
            decoy_sizes = []
            for level in campaign:
                game = MazeGame((level,))
                route_lengths.append(len(game.main_path))
                decoy_sizes.append(len(game.wrong_path))
                goal_exits = sum(
                    (game.goal[0] + dx, game.goal[1] + dy) not in game.walls
                    for dx, dy in game.DIRECTIONS.values()
                )
                self.assertEqual(1, goal_exits)
                self.assertTrue(any(
                    point not in game.main_path
                    for point in game.wrong_path
                ))
            self.assertEqual(sorted(route_lengths), route_lengths)
            self.assertEqual(sorted(decoy_sizes), decoy_sizes)

    def test_hint_points_to_main_route_only_once_per_campaign(self):
        game = MazeGame((TEST_LEVEL, TEST_LEVEL))
        self.assertEqual("right", game.use_hint())
        self.assertFalse(game.hint_available)
        self.assertIsNone(game.use_hint())
        self.assertEqual("move", game.move("right"))
        self.assertEqual("clear", game.move("right"))
        self.assertEqual("next", game.next_level())
        self.assertIsNone(game.use_hint())

    def test_hint_only_works_at_a_junction(self):
        game = MazeGame((TEST_LEVEL,))
        self.assertEqual("move", game.move("right"))
        self.assertIsNone(game.use_hint())
        self.assertTrue(game.hint_available)

    def test_new_maze_session_resets_campaign_state(self):
        game = MazeGame((TEST_LEVEL, TEST_LEVEL))
        game.use_hint()
        game.move("down")
        fresh_game = MazeGame((TEST_LEVEL, TEST_LEVEL))
        self.assertEqual(1, fresh_game.level_number)
        self.assertEqual(3, fresh_game.lives)
        self.assertEqual(fresh_game.start, fresh_game.player)
        self.assertTrue(fresh_game.hint_available)

    def test_goal_is_the_end_of_the_main_path(self):
        for level in LEVELS:
            game = MazeGame((level,))
            goal_exits = 0
            for dx, dy in game.DIRECTIONS.values():
                if (game.goal[0] + dx, game.goal[1] + dy) not in game.walls:
                    goal_exits += 1
            self.assertEqual(1, goal_exits)

    def test_dead_end_costs_one_life_and_resets_to_start(self):
        game = MazeGame((TEST_LEVEL,))
        self.assertEqual("lost_life", game.move("down"))
        self.assertEqual(2, game.lives)
        self.assertEqual(game.start, game.player)

    def test_zero_lives_ends_game(self):
        game = MazeGame((TEST_LEVEL,))
        game.lives = 1
        self.assertEqual("game_over", game.move("down"))
        self.assertTrue(game.game_over)

    def test_clear_and_next_level_resets_lives(self):
        game = MazeGame((TEST_LEVEL, TEST_LEVEL))
        self.assertEqual("move", game.move("right"))
        self.assertEqual("clear", game.move("right"))
        game.lives = 1
        self.assertEqual("next", game.next_level())
        self.assertEqual(3, game.lives)
        self.assertEqual(2, game.level_number)


if __name__ == "__main__":
    unittest.main()
