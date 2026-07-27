import unittest

from device.games.quiz_time_logic import QuizTimeGame


class QuizTimeGameTests(unittest.TestCase):
    def test_has_five_questions_and_three_correct_answers_pass(self):
        game = QuizTimeGame(1)
        self.assertEqual(5, len(game.questions))
        for index in range(5):
            correct = game.question_data[2]
            game.selection = correct if index < 3 else (correct + 1) % 3
            expected = "correct" if index < 3 else "wrong"
            self.assertEqual(expected, game.submit())
            event = game.next_question()
        self.assertEqual("clear", event)
        self.assertTrue(game.cleared)

    def test_two_or_fewer_correct_answers_do_not_pass(self):
        game = QuizTimeGame(2)
        for _ in range(5):
            game.selection = (game.question_data[2] + 1) % 3
            self.assertEqual("wrong", game.submit())
            event = game.next_question()
        self.assertEqual("over", event)
        self.assertTrue(game.over)

    def test_selection_wraps_and_is_locked_after_submitting(self):
        game = QuizTimeGame(3)
        game.move_selection(-1)
        self.assertEqual(2, game.selection)
        game.submit()
        game.move_selection(1)
        self.assertEqual(2, game.selection)

    def test_cannot_submit_twice_before_advancing(self):
        game = QuizTimeGame(4)
        game.submit()
        self.assertIsNone(game.submit())
        self.assertEqual(1, game.question_number)

    def test_every_question_contains_its_correct_answer(self):
        game = QuizTimeGame(5)
        for _lines, choices, correct in game.questions:
            self.assertIn(choices[correct], choices)
            self.assertEqual(3, len(choices))

    def test_new_entries_generate_a_different_question_set(self):
        first = QuizTimeGame(6)
        second = QuizTimeGame(7)
        self.assertNotEqual(
            [question[0][0] for question in first.questions],
            [question[0][0] for question in second.questions],
        )


if __name__ == "__main__":
    unittest.main()
