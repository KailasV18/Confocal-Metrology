import csv

import pytest

from confocal_metrology.__main__ import main
from confocal_metrology.synthetic import Block, make_scan, write_plux


def save_scan(path, blocks):
    heights = make_scan(blocks, (150, 300), 0.1, tilt=(0.03, -0.02), noise=0.01)
    write_plux(path, heights, pixel_size=0.1)


def test_command_writes_one_row_per_structure(tmp_path):
    save_scan(tmp_path / "first.plux", [Block(6, 6, 5, 0.5), Block(15, 6, 5, 1.0)])
    save_scan(tmp_path / "second.plux", [Block(24, 6, 5, 1.5)])

    main([str(tmp_path), str(tmp_path / "results")])

    with open(tmp_path / "results" / "structures.csv", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    assert [row["scan"] for row in rows] == ["first", "first", "second"]
    heights = [float(row["height_um"]) for row in rows]
    assert heights == pytest.approx([0.5, 1.0, 1.5], abs=0.01)


def test_folder_without_scans_is_an_error(tmp_path):
    with pytest.raises(SystemExit):
        main([str(tmp_path), str(tmp_path / "results")])


def test_missing_label_file_is_noticed_before_measuring(tmp_path):
    save_scan(tmp_path / "scan.plux", [Block(6, 6, 5, 0.5)])

    with pytest.raises(SystemExit):
        main([str(tmp_path), str(tmp_path / "results"), "--labels", "missing.csv"])

    assert not (tmp_path / "results").exists()


def test_missing_label_file_is_noticed_before_measuring(tmp_path):
    save_scan(tmp_path / "scan.plux", [Block(6, 6, 5, 0.5)])

    with pytest.raises(SystemExit):
        main([str(tmp_path), str(tmp_path / "results"), "--labels", "missing.csv"])

    assert not (tmp_path / "results").exists()
