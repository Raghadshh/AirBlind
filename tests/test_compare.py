import unittest

from baseline import evaluate
from compare import idw


class DistanceTests(unittest.TestCase):
    def test_weights_and_limit(self):
        self.assertAlmostEqual(idw([(1, 80), (2, 60)]), 76)
        self.assertEqual(idw([(1, 70), (2, 70), (3, 70), (4, 100)]), 70)

    def test_only_one_neighbor(self):
        self.assertAlmostEqual(idw([(7, 83)]), 83)

    def test_excludes_target_and_colocated_site(self):
        days = {("A", "2024-06-01"): {"a": [90], "b": [90], "c": [60]}}
        locations = {"a": (1, 1), "b": (1, 1), "c": (1, 2)}
        row = next(evaluate(days, locations, idw))
        self.assertEqual((row["missed"], row["false_alarms"]), (2, 1))
