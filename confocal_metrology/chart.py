"""Draw the measured heights against the laser power."""

import csv
from collections import defaultdict
from math import hypot

import matplotlib.pyplot as plt
import numpy as np


def read_labels(path):
    """Read which laser power each structure was printed with.

    The CSV file has the columns scan, x_um, y_um, series and power_mw.
    scan is the name of the scan file, or the beginning of it.
    """
    with open(path, newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def find_structure(measured, label, max_distance=1.0):
    """Return the structure closest to the position in a label."""
    x, y = float(label["x_um"]), float(label["y_um"])
    candidates = [
        (hypot(s.x - x, s.y - y), s)
        for name, structures in measured.items()
        if name.startswith(label["scan"])
        for s in structures
    ]
    distance, structure = min(candidates, key=lambda c: c[0], default=(np.inf, None))
    if distance > max_distance:
        raise ValueError(f"no structure near x={x}, y={y} in scan {label['scan']}")
    return structure


def heights_by_power(measured, labels):
    """Return the height for every power: {series: {power: height}}."""
    heights = defaultdict(dict)
    for label in labels:
        structure = find_structure(measured, label)
        heights[label["series"]][float(label["power_mw"])] = structure.height
    return dict(heights)


def draw_chart(heights, path):
    """Save a line chart of height against power, with one panel per series.

    All panels show the same height range, so their slopes can be compared.
    A line is interrupted where a structure is missing.
    """
    powers = sorted({power for series in heights.values() for power in series})
    span = 1.4 * max(max(s.values()) - min(s.values()) for s in heights.values())
    span = max(span, 0.1)

    figure, axes = plt.subplots(
        len(heights),
        sharex=True,
        squeeze=False,
        figsize=(6, 1 + 1.5 * len(heights)),
        layout="constrained",
    )
    for axis, (name, series) in zip(axes[:, 0], heights.items()):
        values = [series.get(power, np.nan) for power in powers]
        axis.plot(powers, values, color="#257de0", linewidth=2, marker="o")
        middle = (max(series.values()) + min(series.values())) / 2
        axis.set_ylim(middle - span / 2, middle + span / 2)
        axis.set_title(name, loc="left", fontsize=10)
        axis.grid(color="#e1e0d9", linewidth=0.8)
        axis.set_axisbelow(True)
        axis.spines[["top", "right"]].set_visible(False)
    axes[-1, 0].set_xlabel("laser power (mW)")
    figure.supylabel("height above glass (µm)", fontsize=10)
    figure.savefig(path, dpi=200)
    plt.close(figure)
