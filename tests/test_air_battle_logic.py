import sys
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from games.air_battle_logic import AirBattleGame


class AirBattleGameTests(unittest.TestCase):
    def test_shoot_creates_a_bullet(self):
        game = AirBattleGame(1)
        self.assertTrue(game.shoot())
        self.assertEqual(1, len(game.bullets))

    def test_destroying_enemy_awards_one_point(self):
        game = AirBattleGame(1)
        game.bullets = [(60, 52)]
        game.enemies = [(60, 47, 1)]
        self.assertEqual("hit", game.step())
        self.assertEqual(1, game.score)
        self.assertEqual([], game.enemies)

    def test_fifty_destroyed_enemies_wins(self):
        game = AirBattleGame(1)
        game.score = 49
        game.bullets = [(60, 52)]
        game.enemies = [(60, 47, 1)]
        self.assertEqual("win", game.step())
        self.assertEqual(50, game.score)
        self.assertTrue(game.won)

    def test_enemy_moves_toward_player(self):
        game = AirBattleGame(1)
        game.enemies = [(game.player_x - 10, 30, 1)]
        game.step()
        self.assertEqual(game.player_x - 9, game.enemies[0][0])

    def test_enemy_fire_creates_a_bullet(self):
        game = AirBattleGame(1)
        game.enemies = [(60, 30, 1)]
        self.assertTrue(game.fire_enemy_bullet())
        self.assertEqual([(60, 35)], game.enemy_bullets)

    def test_enemy_collision_costs_one_life(self):
        game = AirBattleGame(1)
        game.enemies = [(game.player_x, game.PLAYER_Y - 8, 1)]
        self.assertEqual("hurt", game.step())
        self.assertEqual(9, game.lives)
        self.assertFalse(game.over)

    def test_enemy_bullet_costs_one_life(self):
        game = AirBattleGame(1)
        game.enemy_bullets = [(game.player_x, game.PLAYER_Y - 8)]
        self.assertEqual("hurt", game.step())
        self.assertEqual(9, game.lives)

    def test_tenth_hit_ends_game(self):
        game = AirBattleGame(1)
        for hit in range(1, 11):
            game.enemies = [(game.player_x, game.PLAYER_Y - 8, 1)]
            event = game.step()
            if hit < 10:
                self.assertEqual("hurt", event)
            else:
                self.assertEqual("game_over", event)
        self.assertEqual(0, game.lives)
        self.assertTrue(game.over)

    def test_powerup_package_falls_and_activates_for_ten_seconds(self):
        game = AirBattleGame(1)
        game.powerups = [(game.player_x, game.PLAYER_Y - 8, "rapid")]
        self.assertEqual("powerup", game.step())
        self.assertEqual("rapid", game.powerup_type)
        self.assertEqual(10000, game.powerup_remaining_ms)
        self.assertEqual(game.RAPID_SHOT_MS, game.shot_interval_ms)

    def test_powerup_expires_after_ten_seconds(self):
        game = AirBattleGame(1)
        game.activate_powerup("aoe")
        game.step(10000)
        self.assertIsNone(game.powerup_type)
        self.assertEqual(0, game.powerup_remaining_ms)

    def test_aoe_bullet_can_destroy_nearby_enemies(self):
        game = AirBattleGame(1)
        game.activate_powerup("aoe")
        game.bullets = [(60, 52)]
        game.enemies = [(60, 47, 1), (70, 47, 1)]
        self.assertEqual("hit", game.step())
        self.assertEqual(2, game.score)
        self.assertEqual([], game.enemies)
