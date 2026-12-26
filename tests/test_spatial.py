import unittest

from spatial import changes, gaussian, intervals, weekly


class SpatialTests(unittest.TestCase):
    def test_distance_weights(self):
        self.assertEqual(gaussian([(5000, 70)]), 70)
        self.assertEqual(gaussian([(1, 60), (1, 80)]), 70)
        self.assertGreater(gaussian([(1, 80), (30, 60)]), 70)

    def test_paired_rates(self):
        blocks = [[4, 1, 1, -1, -2], [6, 3, 0, 1, -3]]
        self.assertEqual(changes(blocks), (25, 0, -0.5))
        self.assertEqual(list(intervals(blocks)), list(intervals(blocks)))

    def test_same_date_across_metros(self):
        days = {(m, "2024-01-02"): {"a": [80], "b": [60]} for m in ("A", "B")}
        blocks = weekly((days, {"a": (0, 1), "b": (1, 1)}), gaussian)
        self.assertEqual(blocks, [[4, 2, 0, 0, 0]])
