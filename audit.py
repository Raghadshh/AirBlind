"""Summarize reported dates, usable readings and seasonal variation by site."""

import csv
import io
import statistics
import zipfile
from collections import defaultdict
from datetime import date
from pathlib import Path

from baseline import ARCHIVE, METROS, download, read_days


def audit(rows):
    reported = defaultdict(set)
    eligible = []
    for row in rows:
        metro = METROS.get(row["CBSA Name"])
        if not metro or row["State Code"] != "48":
            continue
        if row["Pollutant Standard"] != "Ozone 8-hour 2015":
            continue
        site = "-".join(row[k] for k in ("State Code", "County Code", "Site Num"))
        reported[metro, site].add(row["Date Local"])
        eligible.append(row)

    days, _ = read_days(eligible)
    sites = defaultdict(dict)
    months = defaultdict(list)
    for (metro, day), values in days.items():
        for site, readings in values.items():
            sites[metro, site][day] = readings
            months[metro, day[:7]].append(statistics.median(readings))

    coverage = []
    for (metro, site), dates in sorted(reported.items()):
        valid = sites[metro, site]
        span = (date.fromisoformat(max(dates)) - date.fromisoformat(min(dates))).days + 1
        coverage.append(dict(metro=metro, site=site, first=min(dates), last=max(dates),
                             reported=len(dates), gaps_in_span=span-len(dates),
                             excluded=len(dates)-len(valid), usable=len(valid),
                             multiple_readings=sum(len(v) > 1 for v in valid.values())))
    monthly = []
    for (metro, month), values in sorted(months.items()):
        high = sum(v > 70 for v in values)
        monthly.append(dict(metro=metro, month=month, site_days=len(values),
                            median_ppb=statistics.median(values), high=high,
                            high_pct=round(100 * high / len(values), 2)))
    return coverage, monthly


def save(path, rows):
    with Path(path).open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    download()
    with zipfile.ZipFile(ARCHIVE) as archive:
        with archive.open(ARCHIVE.with_suffix(".csv").name) as raw:
            coverage, monthly = audit(csv.DictReader(io.TextIOWrapper(raw, encoding="latin1")))
    save("coverage.csv", coverage)
    save("monthly.csv", monthly)
