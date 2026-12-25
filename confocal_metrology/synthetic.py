"""Make artificial height maps with known sizes, to test the analysis.

All lengths are in micrometres. A height map is a 2D array: the first index
is the row (y) and the second is the column (x).
"""

from dataclasses import dataclass

import numpy as np


@dataclass
class Block:
    """A square block on the glass, placed by its centre."""

    x: float
    y: float
    width: float
    height: float


def make_scan(blocks, shape, pixel_size, tilt=(0.0, 0.0), noise=0.0, seed=0):
    """Return the height map of blocks standing on a flat glass surface.

    shape      -- number of rows and columns
    pixel_size -- size of one pixel
    tilt       -- slope of the sample in x and y (height per length)
    noise      -- standard deviation of the random height noise
    seed       -- the same seed always gives the same noise
    """
    rows, columns = shape
    x = (np.arange(columns) + 0.5) * pixel_size
    y = (np.arange(rows) + 0.5) * pixel_size
    x, y = np.meshgrid(x, y)

    heights = np.zeros(shape)
    for block in blocks:
        inside_x = np.abs(x - block.x) < block.width / 2
        inside_y = np.abs(y - block.y) < block.width / 2
        heights[inside_x & inside_y] = block.height

    heights += tilt[0] * x + tilt[1] * y
    heights += np.random.default_rng(seed).normal(0.0, noise, shape)
    return heights
