import tempfile
import unittest

from device.games.save_state import discard_game, load_game, restore_game, save_game
from device.games.sokoban_logic import SokobanGame


class SaveStateTests(unittest.TestCase):
    def test_saves_and_restores_all_game_fields_including_sets_and_tuples(self):
        with tempfile.NamedTemporaryFile() as save_file:
            game = SokobanGame()
            game.moves = 12
            game.player = (4, 5)
            self.assertTrue(save_game("test", game, {"cursor": [2, 3]}, save_file.name))

            restored = load_game("test", save_file.name)
            new_game = SokobanGame()
            extra = restore_game(new_game, restored)
            self.assertEqual(12, new_game.moves)
            self.assertEqual((4, 5), new_game.player)
            self.assertEqual(game.boxes, new_game.boxes)
            self.assertEqual({"cursor": [2, 3]}, extra)

    def test_discarded_progress_is_not_loaded(self):
        with tempfile.NamedTemporaryFile() as save_file:
            game = SokobanGame()
            save_game("test", game, path=save_file.name)
            discard_game("test", save_file.name)
            self.assertIsNone(load_game("test", save_file.name))


if __name__ == "__main__":
    unittest.main()
