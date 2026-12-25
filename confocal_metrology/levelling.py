"""Remove the tilt of the sample, so that the glass lies at height zero."""

import numpy as np


def find_glass(scan, tolerance=0.05, tries=500, seed=0):
    """Return the plane of the glass and a mask of the pixels on it.

    Three random pixels define a plane. This is tried many times, and the
    plane that most pixels lie on is taken as the glass. A least-squares fit
    to those pixels then makes it exact. The glass must therefore cover more
    of the scan than any other flat surface.

    tolerance -- how far a glass pixel may lie from the plane (micrometres)
    """
    heights = scan.heights
    rows, columns = np.indices(heights.shape)
    x = (columns + 0.5) * scan.pixel_x
    y = (rows + 0.5) * scan.pixel_y

    measured = np.isfinite(heights)
    points = np.column_stack([x[measured], y[measured], np.ones(measured.sum())])
    z = heights[measured]

    rng = np.random.default_rng(seed)
    sample = rng.integers(len(z), size=5000)
    best_count = 0
    for _ in range(tries):
        three = rng.integers(len(z), size=3)
        try:
            plane = np.linalg.solve(points[three], z[three])
        except np.linalg.LinAlgError:
            continue  # the three pixels lie on one line
        distance = np.abs(z[sample] - points[sample] @ plane)
        count = np.count_nonzero(distance < tolerance)
        if count > best_count:
            best_count, best_plane = count, plane

    plane = best_plane
    for _ in range(5):
        on_glass = np.abs(z - points @ plane) < tolerance
        plane = np.linalg.lstsq(points[on_glass], z[on_glass], rcond=None)[0]

    glass = np.zeros(heights.shape, dtype=bool)
    glass[measured] = np.abs(z - points @ plane) < tolerance
    return plane[0] * x + plane[1] * y + plane[2], glass


def level(scan, tolerance=0.05):
    """Return the heights above the glass."""
    plane, _ = find_glass(scan, tolerance)
    return scan.heights - plane
