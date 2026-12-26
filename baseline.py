"""Measure how well a nearby ozone monitor can stand in for a missing site."""

import csv
import hashlib
import io
import math
import statistics
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

ARCHIVE = Path("data/daily_44201_2024.zip")
URL = "https://aqs.epa.gov/aqsweb/airdata/" + ARCHIVE.name
METROS = {
    "Dallas-Fort Worth-Arlington, TX": "DFW",
    "Houston-The Woodlands-Sugar Land, TX": "Houston",
    "El Paso, TX": "El Paso",
}


def download():
    if not ARCHIVE.exists():
        ARCHIVE.parent.mkdir(exist_ok=True)
        temp = ARCHIVE.with_suffix(".part")
        urllib.request.urlretrieve(URL, temp)
        with zipfile.ZipFile(temp) as archive:
            if archive.testzip():
                raise ValueError("Corrupt EPA archive")
        temp.replace(ARCHIVE)


def read_days(rows):
    days = defaultdict(lambda: defaultdict(list))
    locations = {}
    for row in rows:
        metro = METROS.get(row["CBSA Name"])
        if not metro or row["State Code"] != "48":
            continue
        if row["Pollutant Standard"] != "Ozone 8-hour 2015":
            continue
        if row["Event Type"] not in ("None", "Events Included"):
            continue
        if float(row["Observation Percent"]) < 75:
            continue
        if row["Units of Measure"] != "Parts per million":
            raise ValueError("Expected ozone in ppm")
        site = "-".join(row[k] for k in ("State Code", "County Code", "Site Num"))
        point = (float(row["Latitude"]), float(row["Longitude"]))
        if locations.setdefault(site, point) != point:
            raise ValueError(f"Location changed for {site}")
        key = (metro, row["Date Local"])
        days[key][site].append(round(1000 * float(row["1st Max Value"]), 6))
    return days, locations


def distance(a, b):
    lat, lon, other_lat, other_lon = map(math.radians, (*a, *b))
    h = math.sin((lat - other_lat) / 2)**2
    h += math.cos(lat) * math.cos(other_lat) * math.sin((lon - other_lon) / 2)**2
    return 12742 * math.asin(math.sqrt(h))


def nearest(neighbors):
    return neighbors[0][1]


def hidden_sites(days, locations):
    ordered = {s: sorted((distance(p, q), t) for t, q in locations.items()
                         if s != t and p != q) for s, p in locations.items()}
    for (metro, day), readings in days.items():
        values = {s: statistics.median(v) for s, v in readings.items()}
        for site, actual in values.items():
            neighbors = [(d, values[t]) for d, t in ordered[site] if t in values and d > 0]
            yield metro, day, site, actual, neighbors


def evaluate(days, locations, estimate=nearest):
    metrics = defaultdict(list)
    sites = defaultdict(set)
    for metro, day, site, actual, neighbors in hidden_sites(days, locations):
        sites[metro].add(site)
        prediction = estimate(neighbors) if neighbors else None
        metrics[metro].append((actual, prediction))
    for metro, pairs in sorted(metrics.items()):
        valid = [(a, p) for a, p in pairs if p is not None]
        high = sum(a > 70 for a, p in valid)
        missed = sum(a > 70 >= p for a, p in valid)
        false = sum(p > 70 >= a for a, p in valid)
        errors = [abs(a - p) for a, p in valid]
        yield dict(metro=metro, sites=len(sites[metro]), evaluated=len(valid),
                   unpaired=len(pairs)-len(valid), high=high, missed=missed,
                   false_alarms=false, miss_pct=round(100*missed/high, 1) if high else "",
                   mae_ppb=round(statistics.mean(errors), 2) if errors else "")


def load_data():
    download()
    with zipfile.ZipFile(ARCHIVE) as archive:
        with archive.open(ARCHIVE.with_suffix(".csv").name) as raw:
            return read_days(csv.DictReader(io.TextIOWrapper(raw, encoding="latin1")))


def main():
    results = list(evaluate(*load_data()))
    if len(results) != len(METROS):
        raise ValueError("Check EPA metro names and filters")
    with open("baseline.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=results[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    print(Path("baseline.csv").read_text())
    print("Archive SHA-256", hashlib.sha256(ARCHIVE.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
