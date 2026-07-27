import unittest

from device.games.quiz_time_logic import QuizTimeGame


class QuizTimeGameTests(unittest.TestCase):
    def test_has_five_questions_and_three_correct_answers_pass(self):
        game = QuizTimeGame()
        self.assertEqual(5, len(game.QUESTIONS))
        for index in range(5):
            correct = game.question_data[2]
            game.selection = correct if index < 3 else (correct + 1) % 3
            expected = "correct" if index < 3 else "wrong"
            self.assertEqual(expected, game.submit())
            event = game.next_question()
        self.assertEqual("clear", event)
        self.assertTrue(game.cleared)

    def test_two_or_fewer_correct_answers_do_not_pass(self):
        game = QuizTimeGame()
        for _ in range(5):
            game.selection = (game.question_data[2] + 1) % 3
            self.assertEqual("wrong", game.submit())
            event = game.next_question()
        self.assertEqual("over", event)
        self.assertTrue(game.over)

    def test_selection_wraps_and_is_locked_after_submitting(self):
        game = QuizTimeGame()
        game.move_selection(-1)
        self.assertEqual(2, game.selection)
        game.submit()
        game.move_selection(1)
        self.assertEqual(2, game.selection)

    def test_cannot_submit_twice_before_advancing(self):
        game = QuizTimeGame()
        game.submit()
        self.assertIsNone(game.submit())
        self.assertEqual(1, game.question_number)


if __name__ == "__main__":
    unittest.main()
