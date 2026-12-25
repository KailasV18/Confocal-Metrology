import numpy as np
import pytest

from confocal_metrology.synthetic import Block, make_scan

PIXEL = 0.1
BLOCK = Block(x=5.0, y=4.0, width=2.0, height=1.5)


def test_block_has_the_given_height_and_width():
    scan = make_scan([BLOCK], shape=(80, 100), pixel_size=PIXEL)

    assert scan.max() == 1.5
    assert scan.min() == 0.0
    row = scan[40]
    assert np.count_nonzero(row) * PIXEL == pytest.approx(2.0)


def test_block_sits_at_the_given_position():
    scan = make_scan([BLOCK], shape=(80, 100), pixel_size=PIXEL)

    rows, columns = np.nonzero(scan)
    assert (columns.mean() + 0.5) * PIXEL == pytest.approx(5.0)
    assert (rows.mean() + 0.5) * PIXEL == pytest.approx(4.0)


def test_tilt_gives_a_constant_slope():
    scan = make_scan([], shape=(80, 100), pixel_size=PIXEL, tilt=(0.02, -0.01))

    assert np.diff(scan, axis=1) == pytest.approx(0.02 * PIXEL)
    assert np.diff(scan, axis=0) == pytest.approx(-0.01 * PIXEL)


def test_noise_has_the_given_size_and_is_repeatable():
    first = make_scan([], shape=(200, 200), pixel_size=PIXEL, noise=0.01, seed=1)
    second = make_scan([], shape=(200, 200), pixel_size=PIXEL, noise=0.01, seed=1)

    assert first.std() == pytest.approx(0.01, rel=0.05)
    assert np.array_equal(first, second)
