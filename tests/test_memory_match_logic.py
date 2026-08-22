import unittest

from device.games.memory_match_logic import MemoryMatchGame


class MemoryMatchGameTests(unittest.TestCase):
    def test_has_six_pairs_and_each_pair_occurs_twice(self):
        game = MemoryMatchGame(1)
        self.assertEqual(12, len(game.deck))
        self.assertEqual([2] * 6, sorted(game.deck.count(value) for value in range(6)))

    def test_matching_cards_stay_revealed_and_count_pair(self):
        game = MemoryMatchGame(2)
        first = 0
        second = game.deck.index(game.deck[first], first + 1)
        game.cursor = first
        self.assertEqual("first", game.flip())
        game.cursor = second
        self.assertEqual("match", game.flip())
        self.assertEqual({first, second}, game.revealed)
        self.assertEqual(1, game.matched_pairs)

    def test_mismatch_is_locked_until_resolved(self):
        game = MemoryMatchGame(3)
        first = 0
        second = next(index for index, value in enumerate(game.deck) if index and value != game.deck[first])
        game.cursor = first
        game.flip()
        game.cursor = second
        self.assertEqual("mismatch", game.flip())
        self.assertTrue(game.locked)
        self.assertIsNone(game.flip())
        self.assertTrue(game.resolve_mismatch())
        self.assertFalse(game.locked)
        self.assertEqual(set(), game.revealed)

    def test_cursor_wraps_in_both_directions(self):
        game = MemoryMatchGame(4)
        game.cursor = 0
        game.move("left")
        self.assertEqual(3, game.cursor)
        game.move("up")
        self.assertEqual(11, game.cursor)

    def test_matching_all_pairs_clears_game(self):
        game = MemoryMatchGame(5)
        for value in range(6):
            positions = [index for index, card in enumerate(game.deck) if card == value]
            game.cursor = positions[0]
            self.assertEqual("first", game.flip())
            game.cursor = positions[1]
            event = game.flip()
            if value < 5:
                self.assertEqual("match", event)
            else:
                self.assertEqual("clear", event)
        self.assertTrue(game.cleared)


if __name__ == "__main__":
    unittest.main()
