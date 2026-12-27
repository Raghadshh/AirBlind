"""I check where all three estimates missed the same high reading."""

import csv
from collections import Counter, defaultdict

from baseline import hidden_sites, load_data, nearest
from compare import idw
from spatial import gaussian

METHODS = (nearest, idw, gaussian)


def summarize(records):
    counts = defaultdict(Counter)
    months = defaultdict(set)
    for metro, day, site, actual, neighbors in records:
        key = metro, site
        row = counts[key]
        if not neighbors:
            row["unpaired"] += 1
            continue
        row["evaluated"] += 1
        if actual <= 70:
            continue
        row["high"] += 1
        missed = [m.__name__ for m in METHODS if m(neighbors) <= 70]
        row.update(missed)
        if len(missed) == len(METHODS):
            row["shared"] += 1
            months[key].add(day[:7])

    for key, row in sorted(counts.items()):
        metro, site = key
        high = row["high"]
        yield dict(metro=metro, site=site, evaluated=row["evaluated"],
                   unpaired=row["unpaired"], high=high, nearest=row["nearest"],
                   idw=row["idw"], gaussian=row["gaussian"], shared=row["shared"],
                   shared_pct=round(100 * row["shared"] / high, 1) if high else "",
                   months=len(months[key]), month_list=" ".join(sorted(months[key])))


if __name__ == "__main__":
    rows = list(summarize(hidden_sites(*load_data())))
    with open("site_misses.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
