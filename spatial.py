"""I compare estimates on the same dates and keep nearby days together."""

import csv
import math
import random
import statistics
from collections import defaultdict
from datetime import date

from baseline import hidden_sites, load_data, nearest
from compare import idw


def gaussian(neighbors, scale=15):
    # I subtract the closest squared distance so the first weight stays at 1.
    closest = neighbors[0][0]
    weights = [math.exp((closest**2 - d**2) / (2 * scale**2)) for d, _ in neighbors]
    offsets = [w * (value - 70) for w, (_, value) in zip(weights, neighbors)]
    return 70 + math.fsum(offsets) / math.fsum(weights)


def weekly(data, method):
    weeks = defaultdict(lambda: [0, 0, 0, 0, 0.0])
    for metro, day, site, actual, neighbors in hidden_sites(*data):
        if not neighbors:
            continue
        block = weeks[date.fromisoformat(day).toordinal() // 7]
        base = nearest(neighbors)
        pred = method(neighbors)
        block[0] += 1
        block[1] += actual > 70
        block[2] += int(actual > 70 >= pred) - int(actual > 70 >= base)
        block[3] += int(pred > 70 >= actual) - int(base > 70 >= actual)
        block[4] += abs(pred - actual) - abs(base - actual)
    return list(weeks.values())


def changes(blocks):
    n, high, misses, alarms, error = map(sum, zip(*blocks))
    return (100 * misses / high if high else None,
            100 * alarms / (n - high) if n > high else None, error / n)


def intervals(blocks, draws=5000):
    rng = random.Random(2024)
    samples = [changes(rng.choices(blocks, k=len(blocks))) for _ in range(draws)]
    for i, point in enumerate(changes(blocks)):
        values = [row[i] for row in samples if row[i] is not None]
        bounds = statistics.quantiles(values, n=200, method="inclusive")
        yield round(point, 3), round(bounds[4], 3), round(bounds[194], 3), len(values)


if __name__ == "__main__":
    data = load_data()
    with open("uncertainty.csv", "w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["method", "metric", "change", "lower95", "upper95", "draws"])
        for method in (idw, gaussian):
            metrics = ("miss_rate_pp", "false_alarm_rate_pp", "mae_ppb")
            for metric, result in zip(metrics, intervals(weekly(data, method))):
                writer.writerow([method.__name__, metric, *result])
