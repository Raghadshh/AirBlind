import csv
import unittest
from pathlib import Path

from audit import audit


class AuditTests(unittest.TestCase):
    def test_gaps_exclusions_and_multiple_instruments(self):
        row = {"CBSA Name": "El Paso, TX", "State Code": "48", "County Code": "141",
               "Site Num": "0010", "Pollutant Standard": "Ozone 8-hour 2015",
               "Event Type": "None", "Observation Percent": "75", "Latitude": "31",
               "Longitude": "-106", "Date Local": "2024-02-28",
               "Units of Measure": "Parts per million", "1st Max Value": "0.072"}
        sites, months = audit([row, {**row, "1st Max Value": "0.068"},
                               {**row, "Date Local": "2024-03-01", "Observation Percent": "60"}])
        self.assertEqual(sites[0]["gaps_in_span"], 1)
        self.assertEqual(sites[0]["excluded"], 1)
        self.assertEqual(sites[0]["multiple_readings"], 1)
        self.assertEqual(months[0]["median_ppb"], 70)
        self.assertEqual(months[0]["high"], 0)

    def test_published_counts_match_baseline(self):
        def read(name):
            with (Path(__file__).resolve().parents[1] / name).open(newline="") as file:
                return list(csv.DictReader(file))

        for base in read("baseline.csv"):
            sites = [r for r in read("coverage.csv") if r["metro"] == base["metro"]]
            months = [r for r in read("monthly.csv") if r["metro"] == base["metro"]]
            self.assertEqual(len(months), 12)
            self.assertEqual(len(sites), int(base["sites"]))
            total = int(base["evaluated"]) + int(base["unpaired"])
            self.assertEqual(sum(int(r["usable"]) for r in sites), total)
            self.assertEqual(sum(int(r["site_days"]) for r in months), total)
            self.assertEqual(sum(int(r["high"]) for r in months), int(base["high"]))
