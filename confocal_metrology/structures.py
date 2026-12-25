"""Find the printed structures in a levelled scan and measure them."""

from dataclasses import dataclass

import numpy as np
from scipy import ndimage


@dataclass
class Structure:
    """Position and size of one structure, all in micrometres."""

    x: float
    y: float
    width_x: float
    width_y: float
    height: float


def median_length(mask):
    """Return the median length of the rows in the middle half of a mask.

    The length goes from the first to the last pixel, so that a pixel missing
    in between does not make the structure narrower.
    """
    rows = np.flatnonzero(mask.any(axis=1))
    quarter = len(rows) // 4
    middle = mask[rows[quarter : len(rows) - quarter]]
    first = middle.argmax(axis=1)
    last = middle.shape[1] - middle[:, ::-1].argmax(axis=1)
    return np.median(last - first)


def find_boxes(mask, scan, min_width):
    """Yield the box and the pixels of every connected part of a mask.

    Parts that are too narrow or touch the edge of the scan are left out.
    """
    labels, _ = ndimage.label(mask)
    for number, box in enumerate(ndimage.find_objects(labels), start=1):
        rows, columns = box
        if rows.start == 0 or rows.stop == mask.shape[0]:
            continue
        if columns.start == 0 or columns.stop == mask.shape[1]:
            continue
        if (rows.stop - rows.start) * scan.pixel_y < min_width:
            continue
        if (columns.stop - columns.start) * scan.pixel_x < min_width:
            continue
        yield box, labels[box] == number


def height_of_middle(heights, own):
    """Return the median height in the middle of a structure."""
    rows, columns = own.shape
    middle = (
        slice(rows // 4, rows - rows // 4),
        slice(columns // 4, columns - columns // 4),
    )
    return np.median(heights[middle][own[middle]]) if own[middle].any() else np.nan


def glass_around(heights, box, scan, min_height, ring):
    """Return the median height of the glass around a box."""
    rows, columns = box
    ring_y, ring_x = round(ring / scan.pixel_y), round(ring / scan.pixel_x)
    around = heights[
        max(rows.start - ring_y, 0) : rows.stop + ring_y,
        max(columns.start - ring_x, 0) : columns.stop + ring_x,
    ]
    glass = around[around <= min_height]
    return np.median(glass) if len(glass) else 0.0


def measure_structures(scan, heights, min_height=0.3, min_width=1.0, ring=2.0):
    """Return every structure that stands higher than min_height.

    heights   -- the levelled heights of the scan
    min_width -- anything narrower is taken as dirt or a measurement error
    ring      -- width of the glass around a structure used as its zero

    Every height is measured from the glass, and the widths are measured at
    half of that height. A structure that stands on another one, such as a
    pillar on its base, is returned as a structure of its own.
    """
    structures = []
    zeros = np.zeros(heights.shape)
    on_glass = True
    high = heights > min_height  # missing pixels count as not high

    while high.any():
        higher = np.zeros(heights.shape, dtype=bool)
        for box, own in find_boxes(high, scan, min_width):
            inside = heights[box]
            if on_glass:
                zero = glass_around(heights, box, scan, min_height, ring)
            else:
                zero = zeros[box][own][0]
            top = height_of_middle(inside, own)
            height = top - zero
            if not height > min_height:
                continue

            rows, columns = box
            upper_half = own & (inside > zero + height / 2)
            structures.append(
                Structure(
                    x=(columns.start + columns.stop) / 2 * scan.pixel_x,
                    y=(rows.start + rows.stop) / 2 * scan.pixel_y,
                    width_x=median_length(upper_half) * scan.pixel_x,
                    width_y=median_length(upper_half.T) * scan.pixel_y,
                    height=height,
                )
            )
            higher[box] |= own & (inside > top + min_height)
            zeros[box][own] = zero

        # Look again at what stands on top of the structures just found.
        high = higher
        on_glass = False
    return structures
