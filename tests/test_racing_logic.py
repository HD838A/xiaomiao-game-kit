import unittest

from device.games.racing_logic import LANE_COUNT, RoadRacingGame


class RoadRacingGameTests(unittest.TestCase):
    def test_has_one_endless_mode_with_faster_scroll_speed(self):
        game = RoadRacingGame()
        self.assertEqual(game.SPEED, 4)
        self.assertFalse(game.over)

    def test_every_generated_row_leaves_a_lane_open(self):
        game = RoadRacingGame()
        for row_index in range(80):
            self.assertLess(len(game.obstacle_lanes(row_index)), LANE_COUNT)

    def test_left_and_right_keep_car_on_road(self):
        game = RoadRacingGame()
        game.move_left()
        game.move_left()
        self.assertEqual(game.lane, 0)
        for _ in range(4):
            game.move_right()
        self.assertEqual(game.lane, 2)

    def test_collision_moves_car_to_an_open_lane_without_resetting_road(self):
        game = RoadRacingGame()
        game.lane = game.obstacle_lanes(0)[0]
        game.progress = game.PLAYER_Y + 70 - game.SPEED
        progress_before = game.progress
        self.assertEqual(game.step(), "hit")
        self.assertGreater(game.progress, progress_before)
        self.assertNotIn(game.lane, game.obstacle_lanes(0))
        self.assertEqual(game.hits, 1)

    def test_third_collision_ends_the_survival_run(self):
        game = RoadRacingGame()
        for row_index in range(3):
            game.lane = game.obstacle_lanes(row_index)[0]
            game.progress = game.PLAYER_Y + 70 + row_index * game.ROW_SPACING - game.SPEED
            event = game.step()
        self.assertEqual(event, "game_over")
        self.assertEqual(game.hits, 3)
        self.assertTrue(game.over)


if __name__ == "__main__":
    unittest.main()
