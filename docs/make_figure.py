"""Make the README figure from a synthetic scan: python docs/make_figure.py"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from confocal_metrology.levelling import level
from confocal_metrology.reader import Scan
from confocal_metrology.structures import measure_structures
from confocal_metrology.synthetic import Block, make_scan

BLUE, GREY = "#257de0", "#6b6a64"
PIXEL = 0.1

# Made-up heights for five laser powers, not measured data.
HEIGHTS = {0.2: 0.9, 0.4: 1.3, 0.6: 1.5, 0.8: 1.65, 1.0: 1.75}

blocks = [Block(8 + 11 * i, 6, 6, height) for i, height in enumerate(HEIGHTS.values())]
raw = make_scan(blocks, (120, 600), PIXEL, tilt=(0.02, 0.01), noise=0.015)
scan = Scan(raw, PIXEL, PIXEL)
levelled = level(scan)
found = sorted(measure_structures(scan, levelled), key=lambda s: s.x)

figure, axes = plt.subplots(3, figsize=(7, 7.5), layout="constrained")
x = (np.arange(600) + 0.5) * PIXEL
axes[0].plot(x, raw[60], color=GREY, linewidth=1)
axes[0].set_title("1. Raw profile: the sample is tilted", loc="left")
axes[1].plot(x, levelled[60], color=GREY, linewidth=1)
axes[1].set_title("2. Levelled: height and width of each structure", loc="left")
for s in found:
    sides = [s.x - s.width_x / 2, s.x + s.width_x / 2]
    axes[1].plot(sides, [s.height / 2] * 2, color=BLUE, linewidth=2)
    size = f"{s.height:.2f} µm high\n{s.width_x:.1f} µm wide"
    axes[1].text(s.x, s.height + 0.12, size, ha="center", va="bottom", fontsize=8)
axes[1].set_ylim(-0.2, 2.5)
axes[2].plot(list(HEIGHTS), [s.height for s in found], color=BLUE, linewidth=2, marker="o")
axes[2].set_title("3. Height against laser power", loc="left")
axes[2].set_xlabel("laser power (mW)")
for axis in axes[:2]:
    axis.set_xlabel("x (µm)")
for axis in axes:
    axis.set_ylabel("height (µm)")
    axis.grid(color="#e1e0d9", linewidth=0.8)
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
figure.suptitle("Synthetic scan, made-up heights", fontsize=10, color=GREY)
figure.savefig(Path(__file__).with_name("example.png"), dpi=150)
