import numpy as np
import pytest

from confocal_metrology.reader import read_plux
from confocal_metrology.synthetic import Block, make_scan, write_plux


def test_reader_returns_what_was_saved(tmp_path):
    heights = make_scan([Block(3, 2, 1, 1.5)], shape=(40, 60), pixel_size=0.1)
    heights[5, 7] = np.nan
    write_plux(tmp_path / "scan.plux", heights, pixel_size=0.1)

    scan = read_plux(tmp_path / "scan.plux")

    assert scan.heights.shape == (40, 60)
    assert scan.heights == pytest.approx(heights, nan_ok=True)
    assert scan.pixel_x == 0.1
    assert scan.pixel_y == 0.1
