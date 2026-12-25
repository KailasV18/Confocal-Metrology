import numpy as np
import pytest

from confocal_metrology.levelling import level
from confocal_metrology.reader import Scan
from confocal_metrology.structures import measure_structures
from confocal_metrology.synthetic import Block, make_scan

PIXEL = 0.1
BLOCKS = [Block(6, 6, 5, 0.5), Block(15, 6, 6, 1.0), Block(24, 6, 4, 1.5)]


def measure(heights):
    scan = Scan(heights, pixel_x=PIXEL, pixel_y=PIXEL)
    return measure_structures(scan, level(scan))


def scan_of(blocks):
    return make_scan(
        blocks, shape=(150, 300), pixel_size=PIXEL, tilt=(0.03, -0.02), noise=0.01
    )


def check_sizes(found, blocks):
    assert len(found) == len(blocks)
    for structure, block in zip(sorted(found, key=lambda s: s.x), blocks):
        assert structure.x == pytest.approx(block.x, abs=PIXEL)
        assert structure.y == pytest.approx(block.y, abs=PIXEL)
        assert structure.width_x == pytest.approx(block.width, abs=PIXEL)
        assert structure.width_y == pytest.approx(block.width, abs=PIXEL)
        assert structure.height == pytest.approx(block.height, abs=0.01)


def test_known_sizes_come_back():
    check_sizes(measure(scan_of(BLOCKS)), BLOCKS)


def test_uneven_glass_does_not_change_the_height():
    heights = scan_of(BLOCKS)
    x = (np.arange(300) + 0.5) * PIXEL
    heights += 0.1 * np.sin(2 * np.pi * x / 60)

    found = sorted(measure(heights), key=lambda s: s.x)

    assert [s.height for s in found] == pytest.approx([0.5, 1.0, 1.5], abs=0.02)


def test_missing_pixels_inside_a_block_do_not_change_its_size():
    heights = scan_of(BLOCKS)
    heights[55:65, 148:152] = np.nan

    check_sizes(measure(heights), BLOCKS)


def test_dirt_and_cut_off_structures_are_left_out():
    dirt = Block(10, 13, 0.5, 2.0)
    cut_off = Block(29, 13, 4, 1.0)

    check_sizes(measure(scan_of([*BLOCKS, dirt, cut_off])), BLOCKS)


def test_pillar_on_a_base_is_measured_from_the_glass():
    base = Block(15, 7, 6, 2.0)
    pillar = Block(14, 6, 1.5, 8.0)

    found = sorted(measure(scan_of([base, pillar])), key=lambda s: s.height)

    assert [s.height for s in found] == pytest.approx([2.0, 8.0], abs=0.01)
    assert [s.width_x for s in found] == pytest.approx([6.0, 1.5], abs=PIXEL)
    assert found[1].x == pytest.approx(pillar.x, abs=PIXEL)
    assert found[1].y == pytest.approx(pillar.y, abs=PIXEL)
