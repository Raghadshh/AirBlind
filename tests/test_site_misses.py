import unittest

from site_misses import summarize


class SiteTests(unittest.TestCase):
    def test_multiple_misses_in_one_month(self):
        records = [("A", day, "s", 71, [(1, 70)])
                   for day in ("2024-05-01", "2024-05-03", "2024-07-01")]
        row = next(summarize(records))
        self.assertEqual((row["shared"], row["months"]), (3, 2))

    def test_methods_disagree(self):
        row = next(summarize([("A", "2024-05-01", "s", 80, [(1, 69), (2, 90)])]))
        self.assertEqual((row["nearest"], row["shared"]), (1, 0))

    def test_no_eligible_high(self):
        row = next(summarize([("A", "2024-05-01", "s", 70, [(1, 68)]),
                              ("A", "2024-05-02", "s", 85, [])]))
        self.assertEqual((row["unpaired"], row["high"], row["shared_pct"]), (1, 0, ""))
