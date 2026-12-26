"""Compare two ways to reconstruct a hidden ozone reading."""

import csv

from baseline import evaluate, load_data, nearest


def idw(neighbors):
    """I use inverse squared distance for up to three nearby monitors."""
    nearby = neighbors[:3]
    weights = [1 / d**2 for d, value in nearby]
    # Center at the cutoff so identical 70 ppb readings stay exactly at 70.
    offset = sum(w * (value - 70) for w, (_, value) in zip(weights, nearby))
    return 70 + offset / sum(weights)


def main():
    data = load_data()
    rows = []
    for method in (nearest, idw):
        for result in evaluate(*data, estimate=method):
            rows.append(dict(method=method.__name__, **result))
    with open("comparison.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
