import unittest

from baseline import distance, evaluate, read_days


class BaselineTests(unittest.TestCase):
    def test_exact_threshold_and_colocated_sites(self):
        sites = {"a": (32, -97), "b": (32, -97), "c": (32, -96)}
        days = {("DFW", "2024-05-01"): {"a": [71], "b": [72], "c": [70]}}
        result, = evaluate(days, sites)
        self.assertEqual((result["high"], result["missed"], result["false_alarms"]), (2, 2, 1))

    def test_no_neighbor_from_other_metro_or_date(self):
        days = {("DFW", "1"): {"a": [74]}, ("Houston", "1"): {"b": [68]},
                ("DFW", "2"): {"c": [50]}}
        result = list(evaluate(days, {"a": (32, -97), "b": (30, -95), "c": (32, -96)}))
        self.assertEqual(sum(r["unpaired"] for r in result), 3)
        self.assertEqual(result[0]["miss_pct"], "")

    def test_reporting_filter_and_conversion(self):
        row = {"CBSA Name": "El Paso, TX", "State Code": "48", "County Code": "141",
               "Site Num": "0001", "Pollutant Standard": "Ozone 8-hour 2015",
               "Event Type": "None", "Observation Percent": "75", "Latitude": "31",
               "Longitude": "-106", "Date Local": "2024-04-02",
               "Units of Measure": "Parts per million", "1st Max Value": "0.072"}
        days, _ = read_days([row, {**row, "Observation Percent": "74"}])
        self.assertEqual(days["El Paso", "2024-04-02"]["48-141-0001"], [72])

    def test_nearest_reporting_neighbor(self):
        days = {("DFW", "1"): {"a": [80], "b": [79], "c": [30]}}
        sites = {"a": (32, -97), "b": (32, -96.99), "c": (32, -96)}
        result, = evaluate(days, sites)
        self.assertEqual(result["missed"], 0)
        self.assertAlmostEqual(distance((0, 0), (0, 1)), 111.195, places=2)
