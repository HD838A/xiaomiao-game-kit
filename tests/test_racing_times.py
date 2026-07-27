import os
import tempfile
import unittest

from device.games.racing import _load_times, _record_time, _record_time_with_rank


class RacingTimesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.NamedTemporaryFile(delete=False)
        self.temp.close()

    def tearDown(self):
        os.unlink(self.temp.name)

    def test_longer_survival_time_ranks_first(self):
        times = _load_times(self.temp.name)
        for elapsed in (12400, 9900, 11000):
            _record_time(times, elapsed, self.temp.name)
        self.assertEqual(_load_times(self.temp.name), [12400, 11000, 9900])

    def test_keeps_only_the_longest_ten_and_ignores_zero(self):
        times = _load_times(self.temp.name)
        for elapsed in range(1000, 13000, 1000):
            _record_time(times, elapsed, self.temp.name)
        _record_time(times, 0, self.temp.name)
        self.assertEqual(times, list(range(12000, 2000, -1000)))
        self.assertEqual(len(times), 10)

    def test_reports_the_rank_of_this_attempt_including_a_tie(self):
        times = _load_times(self.temp.name)
        for elapsed in (12000, 9500, 9500, 3000):
            _record_time(times, elapsed, self.temp.name)

        self.assertEqual(4, _record_time_with_rank(times, 9500, self.temp.name))
        self.assertEqual([12000, 9500, 9500, 9500, 3000], times)


if __name__ == "__main__":
    unittest.main()
