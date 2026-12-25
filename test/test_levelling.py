import numpy as np
import pytest

from confocal_metrology.levelling import find_glass, level
from confocal_metrology.reader import Scan
from confocal_metrology.synthetic import Block, make_scan

BLOCKS = [Block(6, 6, 7, 0.5), Block(15, 6, 7, 1.0), Block(24, 6, 7, 1.5)]


def tilted_scan():
    heights = make_scan(
        BLOCKS, shape=(150, 300), pixel_size=0.1, tilt=(0.03, -0.02), noise=0.01
    )
    return Scan(heights, pixel_x=0.1, pixel_y=0.1)


def test_glass_is_at_zero_and_blocks_keep_their_height():
    heights = level(tilted_scan())

    assert np.median(heights[120:]) == pytest.approx(0.0, abs=0.002)
    for block in BLOCKS:
        column = round(block.x / 0.1)
        top = heights[40:80, column - 20 : column + 20]
        assert np.median(top) == pytest.approx(block.height, abs=0.002)


def test_glass_mask_leaves_out_the_blocks():
    _, glass = find_glass(tilted_scan())

    no_blocks = make_scan(BLOCKS, shape=(150, 300), pixel_size=0.1) == 0
    assert np.array_equal(glass, no_blocks)


def test_missing_pixels_stay_missing():
    scan = tilted_scan()
    scan.heights[100, 100:200] = np.nan

    heights = level(scan)

    assert np.isnan(heights[100, 100:200]).all()
    assert np.isnan(heights).sum() == 100
    assert np.nanmedian(heights[120:]) == pytest.approx(0.0, abs=0.002)
