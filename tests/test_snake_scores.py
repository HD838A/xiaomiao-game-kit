import sys
import tempfile
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from games.snake import _load_scores, _record_score, _record_score_with_rank


class SnakeScoreTests(unittest.TestCase):
    def test_every_record_is_persisted_and_sorted_for_ranking(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            score_path = str(Path(temporary_directory) / "scores.dat")
            scores = _load_scores(score_path)
            _record_score(scores, 2, score_path)
            _record_score(scores, 9, score_path)
            _record_score(scores, 0, score_path)
            self.assertEqual([9, 2], _load_scores(score_path))

    def test_zero_score_is_never_saved(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            score_path = str(Path(temporary_directory) / "scores.dat")
            scores = _load_scores(score_path)
            _record_score(scores, 0, score_path)
            self.assertEqual([], _load_scores(score_path))

    def test_only_scores_higher_than_tenth_place_are_recorded(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            score_path = str(Path(temporary_directory) / "scores.dat")
            scores = _load_scores(score_path)
            for score in range(1, 11):
                _record_score(scores, score, score_path)

            _record_score(scores, 0, score_path)
            self.assertEqual(list(range(10, 0, -1)), _load_scores(score_path))

            _record_score(scores, 11, score_path)
            self.assertEqual(list(range(11, 1, -1)), _load_scores(score_path))

    def test_reports_the_rank_of_this_attempt_including_a_tie(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            score_path = str(Path(temporary_directory) / "scores.dat")
            scores = _load_scores(score_path)
            for score in (9, 7, 7, 2):
                _record_score(scores, score, score_path)

            self.assertEqual(4, _record_score_with_rank(scores, 7, score_path))
            self.assertEqual([9, 7, 7, 7, 2], scores)


if __name__ == "__main__":
    unittest.main()
